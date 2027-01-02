"""Verify optional Termux:Widget controls in a private installation, without Android."""
import fcntl
import io
import os
import pty
import resource
import runpy
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from unittest.mock import patch


def run(*args, ok=True, **kwargs):
    p = subprocess.run(args, env=env, check=False, text=True, capture_output=True, timeout=10, **kwargs)
    assert (p.returncode == 0) == ok and 'Traceback' not in p.stderr, p
    return p


def widget(action, **kwargs):
    return run(sys.executable, 'scripts/widget.py', action, **kwargs)


def limit_file_size():
    resource.setrlimit(resource.RLIMIT_FSIZE, (1, 1))


with tempfile.TemporaryDirectory() as tmp, socket.socket() as reserved:
    reserved.bind(('127.0.0.1', 0))
    port = reserved.getsockname()[1]
    root = Path(tmp)
    home, prefix = root / 'private home', root / 'prefix'
    home.mkdir()
    shortcuts = home / '.shortcuts'
    folder = shortcuts / 'whisperctl'
    status = folder / 'status'
    ctl = prefix / 'bin/whisperctl'
    env = {k: v for k, v in os.environ.items() if not k.startswith('WHISPER_')}
    env.update(HOME=str(home), PREFIX=str(prefix))
    widget('remove')
    widget('install', ok=False)
    assert not shortcuts.exists()
    run('bash', 'install.sh', '--no-build', '--no-packages', '--no-download', '--boot')
    assert not shortcuts.exists()
    (prefix / 'bin/sh').symlink_to(shutil.which('sh'))
    config = home / '.config/whisperctl/whisper.conf'
    config.write_text(f'WHISPER_PORT={port}\n')
    hook = home / '.termux/boot/90-whisperctl'
    before = (config.read_bytes(), hook.read_bytes(), ctl.read_bytes())

    original = ctl.rename(ctl.with_suffix('.orig'))
    ctl.symlink_to(original)
    widget('install', ok=False)
    ctl.unlink()
    ctl.write_text('#!/bin/sh\n## installed by whisperctl\nexit 42\n')
    ctl.chmod(0o700)
    widget('install', ok=False)
    original.replace(ctl)
    assert not shortcuts.exists()

    widget('install')
    assert shortcuts.stat().st_mode & 0o777 == 0o700
    assert folder.stat().st_mode & 0o777 == 0o700
    assert {f.name for f in folder.iterdir()} == {'start', 'stop', 'restart', 'status'}
    assert before == (config.read_bytes(), hook.read_bytes(), ctl.read_bytes())
    assert not (home / '.whisper-watchdog').exists()
    widget('remove')
    assert shortcuts.is_dir() and folder.is_dir() and not list(folder.iterdir())
    shutil.rmtree(shortcuts)

    outside = root / 'outside'
    outside.mkdir()
    for parent in (shortcuts, folder):
        parent.symlink_to(outside, target_is_directory=True)
        widget('install', ok=False)
        widget('remove', ok=False)
        assert parent.is_symlink() and not list(outside.iterdir())
        parent.unlink()
        parent.mkdir(mode=0o700)
    collision = folder / 'stop'
    collision.symlink_to(outside / 'missing')
    widget('install', ok=False)
    assert list(folder.iterdir()) == [collision] and collision.is_symlink()
    collision.unlink()
    os.mkfifo(collision)
    widget('install', ok=False)
    assert list(folder.iterdir()) == [collision] and collision.is_fifo()
    collision.unlink()
    collision.write_text('personal shortcut')
    widget('install', ok=False)
    assert list(folder.iterdir()) == [collision] and collision.read_text() == 'personal shortcut'
    collision.unlink()
    print('PASS: opt-in, managed command required, conflicts and symlinks preserved')

    # A short write or a late conflict must not block a clean retry.
    widget('install', ok=False, preexec_fn=limit_file_size)
    assert not list(folder.iterdir())
    apply = runpy.run_path('scripts/widget.py')['apply']
    real_open = os.open

    def race(name, flags, *args, **kwargs):
        if name == 'stop' and flags & os.O_CREAT:
            status.unlink()
            status.symlink_to(outside / 'missing')
            collision.write_text('other writer')
        return real_open(name, flags, *args, **kwargs)

    directory = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with patch('os.open', side_effect=race):
            apply(directory, prefix, True)
    except FileExistsError:
        pass
    else:
        raise AssertionError('late collision accepted')
    finally:
        os.close(directory)
    assert set(folder.iterdir()) == {status, collision}
    assert status.is_symlink() and collision.read_text() == 'other writer'
    status.unlink()
    collision.unlink()
    print('PASS: failed writes roll back only new shortcuts, concurrent entries preserved')

    other = shortcuts / 'personal'
    other.write_text('keep')
    widget('install')
    files = {f.name: f.stat().st_ino for f in folder.iterdir()}
    assert files.keys() == {'start', 'stop', 'restart', 'status'}
    assert all(f.is_file() and not f.is_symlink() and f.stat().st_mode & 0o777 == 0o700
               for f in folder.iterdir())
    widget('install')
    assert {f.name: f.stat().st_ino for f in folder.iterdir()} == files
    assert before == (config.read_bytes(), hook.read_bytes(), ctl.read_bytes())
    state = home / '.whisper-watchdog'
    assert not state.exists()

    # A tap must never run a PATH namesake, read a profile, or forward extra arguments.
    env['PATH'] = str(outside) + os.pathsep + env['PATH']
    decoy = outside / 'whisperctl'
    decoy.write_text('#!/bin/sh\nexit 42\n')
    decoy.chmod(0o700)
    result = run(status, 'stop', stdin=subprocess.DEVNULL, cwd=outside)
    assert result.stdout == 'whisperctl status\n' + run(ctl, 'status').stdout
    assert str(port) in result.stdout
    assert not state.exists()
    master, slave = pty.openpty()
    try:
        os.write(master, b'\n')
        assert '[Enter]' in run(status, stdin=slave).stdout
    finally:
        os.close(slave)
        os.close(master)
    state.mkdir()
    with (state / 'control.lock').open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        busy = run(folder / 'stop', ok=False, stdin=subprocess.DEVNULL)
        assert busy.returncode == 1 and 'Another command is in progress' in busy.stderr
        assert not (state / 'paused').exists()
    print('PASS: repeat install, configured port, terminal output, lock and error propagation')

    modified = status.read_bytes() + b'# user edit\n'
    status.write_bytes(modified)
    collision.unlink()
    collision.symlink_to(status)
    widget('install', ok=False)
    ctl.rename(original)
    widget('remove')
    widget('remove')
    original.rename(ctl)
    assert set(folder.iterdir()) == {status, collision}
    assert collision.is_symlink() and status.read_bytes() == modified
    assert other.read_text() == 'keep'
    assert before == (config.read_bytes(), hook.read_bytes(), ctl.read_bytes())
    print('PASS: selective removal preserves edited files, links and unrelated shortcuts')

    # Resolve the uninstaller itself, even when called via a link in another project.
    status.unlink()
    collision.unlink()
    widget('install')
    edited = folder / 'restart'
    edited_bytes = edited.read_bytes() + b'# user edit survives uninstall\n'
    edited.write_bytes(edited_bytes)
    (home / 'scripts').mkdir()
    decoy = home / 'scripts/widget.py'
    decoy.write_text('from pathlib import Path\nPath.home().joinpath("unexpected-helper").touch()\n')
    alias = home / 'uninstall.sh'
    alias.symlink_to(Path('uninstall.sh').resolve())
    run('bash', alias, cwd=home)
    assert not (home / 'unexpected-helper').exists(), 'ran helper next to symlink'
    assert set(folder.iterdir()) == {edited} and edited.read_bytes() == edited_bytes
    assert other.read_text() == 'keep'
    edited.unlink()
    print('PASS: uninstall resolves its own checkout and preserves edited shortcuts')

    # A standalone copy must skip unrelated or marked helpers without a complete checkout.
    alias.unlink()
    shutil.copyfile('uninstall.sh', alias)
    run('bash', alias, cwd=home)
    assert not (home / 'unexpected-helper').exists(), 'ran unrelated helper'
    decoy.write_bytes(Path('scripts/widget.py').read_bytes().splitlines(keepends=True)[0]
                      + b'from pathlib import Path\nPath.home().joinpath("unexpected-helper").touch()\n')
    run('bash', alias, cwd=home)
    assert not (home / 'unexpected-helper').exists(), 'ran marked helper from standalone copy'

    # Even a marked helper must not be followed outside the checkout.
    (home / 'install.sh').write_text('')
    (home / 'scripts/package.py').write_text('')
    linked = decoy.rename(outside / 'widget.py')
    decoy.symlink_to(linked)
    run('bash', alias, cwd=home)
    assert not (home / 'unexpected-helper').exists(), 'followed helper symlink'
    decoy.unlink()
    (home / 'scripts/package.py').unlink()
    decoy.parent.rmdir()
    decoy.parent.symlink_to(outside, target_is_directory=True)
    run('bash', alias, cwd=home)
    assert not (home / 'unexpected-helper').exists(), 'followed scripts directory symlink'
    print('PASS: uninstall resolves its own helper and skips unrelated programs')

    # The documented v0.2.3 path accepts the helper against the actual release manager.
    source = root / 'legacy-source'
    source.mkdir()
    archive = subprocess.check_output(('git', 'archive', 'refs/tags/v0.2.3', 'bin', 'install.sh',
                                       'whisper.conf.example'))
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(source, **({'filter': 'data'} if hasattr(tarfile, 'data_filter') else {}))
    legacy_home, legacy_prefix = root / 'legacy-home', root / 'legacy-prefix'
    legacy_home.mkdir()
    old_home, old_prefix = env['HOME'], env['PREFIX']
    env['HOME'], env['PREFIX'] = str(legacy_home), str(legacy_prefix)
    try:
        run('bash', 'install.sh', '--no-build', '--no-packages', '--no-download', cwd=source)
        (legacy_prefix / 'bin/sh').symlink_to(shutil.which('sh'))
        (legacy_home / '.config/whisperctl/whisper.conf').write_text(f'WHISPER_PORT={port}\n')
        widget('install')
        legacy_shortcuts = legacy_home / '.shortcuts/whisperctl'
        assert {f.name for f in legacy_shortcuts.iterdir()} == {'start', 'stop', 'restart', 'status'}
        result = run(legacy_shortcuts / 'status', stdin=subprocess.DEVNULL)
        assert 'whisperctl v0.2.3' in result.stdout and str(port) in result.stdout
        assert not (legacy_home / '.whisper-watchdog').exists()
        widget('remove')
        assert not list(legacy_shortcuts.iterdir())
    finally:
        env['HOME'], env['PREFIX'] = old_home, old_prefix
    print('PASS: helper installs shortcuts for an installed v0.2.3 manager')
