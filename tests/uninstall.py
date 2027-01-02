"""Exercise the clean CLI, model catalog, logs follow and uninstall modes."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

CATALOG = runpy.run_path('bin/whisper-download')['MODELS']


def catalog_checks():
    assert len(CATALOG) == 35
    files = {entry[0] for entry in CATALOG.values()}
    assert len(files) == 33
    assert all(len(entry[1]) == 64 and entry[2] > 0 for entry in CATALOG.values())
    assert CATALOG['small'] == CATALOG['small-q5_1']
    assert CATALOG['turbo'] == CATALOG['large-v3-turbo-q5_0']
    assert CATALOG['small-f16'][0] == 'ggml-small.bin'
    assert CATALOG['tiny.en-q5_1'][3] and not CATALOG['tiny-q5_1'][3]
    assert CATALOG['small'][1] == 'ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb'
    assert CATALOG['turbo'][1] == '394221709cd5ad1f40c46e6031ca61bce88931e6e088c188294c6d5a55ffa7e2'
    print('PASS: all 33 model files and 2 presets are in the catalog')


def make_env(root):
    home, prefix = root / 'home', root / 'prefix'
    home.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith('WHISPER_')}
    env.update(HOME=str(home), PREFIX=str(prefix))
    subprocess.run(['bash', 'install.sh', '--no-build', '--no-packages', '--no-download', '--boot'],
                   env=env, check=True, stdout=subprocess.DEVNULL)
    (prefix / 'bin/sh').symlink_to(shutil.which('sh'))
    return home, prefix, env, prefix / 'bin/whisperctl'


def cli(env, *args, **kwargs):
    return subprocess.run([str(env['_CLI']), *args], env={k: v for k, v in env.items() if k != '_CLI'},
                          text=True, capture_output=True, timeout=10, **kwargs)


def populate(home, prefix):
    config = home / '.config/whisperctl/whisper.conf'
    config.write_text(config.read_text() + '# user setting\n')
    models = home / '.cache/whisper-models'
    models.mkdir(parents=True, exist_ok=True)
    for name in ('ggml-small-q5_1.bin', 'ggml-tiny-q5_1.bin'):
        (models / name).write_bytes(b'weights')
    (models / 'ggml-small-q5_1.bin.lock').write_text('lock')
    (models / 'keep.bin').write_bytes(b'foreign')
    state = home / '.whisper-watchdog'
    state.mkdir(exist_ok=True)
    (state / 'events.log').write_text('event\n')
    (state / 'model').write_text('small')
    (state / 'enabled').write_text('')
    (state / 'paused').write_text('')
    source = home / 'whisper.cpp'
    source.mkdir()
    subprocess.run(['git', 'init', '-q', str(source)], check=True)
    subprocess.run(['git', '-C', str(source), 'remote', 'add', 'origin',
                    'https://github.com/ggml-org/whisper.cpp.git'], check=True)
    (source / 'build/bin').mkdir(parents=True)
    (source / 'build/bin/whisper-server').write_text('engine')
    (home / 'widget.py').write_text('# whisperctl: Termux:Widget helper\nprint(1)\n')
    return config, models, state, source


def raw_uninstall(env, cli_path, *args, **kwargs):
    return subprocess.run([str(cli_path), *args], env=env, text=True, capture_output=True,
                          timeout=10, **kwargs)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    home, prefix, env, cli_path = make_env(root)
    cli_path = str(cli_path)
    env['_CLI'] = cli_path
    model_out = cli(env, 'model')
    assert model_out.returncode == 0
    listed = [line.split()[0] for line in model_out.stdout.splitlines()]
    assert len(listed) == 35 and {'small', 'turbo', 'small-f16', 'tiny.en', 'large-v3'} <= set(listed)
    help_out = subprocess.run([cli_path, '--help'], env=env, text=True, capture_output=True)
    assert help_out.returncode == 0
    import re
    for old in ('rollback', 'health', 'download', 'models', 'auto', 'test'):
        assert not re.search(rf'^    {old}(?:\s|$)', help_out.stdout, re.MULTILINE), old
    for removed in ('test', 'health', 'download', 'models', 'auto', 'rollback'):
        assert subprocess.run([cli_path, removed], env=env, capture_output=True).returncode == 2, removed
    assert subprocess.run([cli_path, '--timeout', '5', 'run'], env=env, capture_output=True).returncode == 2
    assert subprocess.run([cli_path, 'status', '--timeout', '5'], env=env, capture_output=True).returncode == 2
    assert subprocess.run([cli_path, 'update', '--rollback'], env=env, capture_output=True).returncode == 2
    assert subprocess.run([cli_path, 'status', '--check'], env=env, capture_output=True).returncode == 1

    env['_CLI'] = cli_path
    state = home / '.whisper-watchdog'
    state.mkdir(exist_ok=True)
    log = state / 'events.log'
    log.write_text('first\n')
    follow = subprocess.Popen([cli_path, 'logs', '-f'], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    chunks = []
    try:
        def collect(expected, timeout=4):
            deadline = time.monotonic() + timeout
            while expected not in b''.join(chunks) and time.monotonic() < deadline:
                ready, _, _ = select.select([follow.stdout], [], [], 0.2)
                if ready:
                    chunks.append(os.read(follow.stdout.fileno(), 4096))
            assert expected in b''.join(chunks), b''.join(chunks)
        collect(b'first\n')
        with log.open('a') as stream:
            stream.write('second\n')
        collect(b'second\n')
        log.replace(state / 'events.old')
        log.write_text('rotated\n')
        collect(b'rotated\n')
    finally:
        follow.send_signal(signal.SIGINT)
        follow.wait(timeout=4)
    assert follow.returncode == 0
    scratch = root / 'language'
    scratch.mkdir()
    server = scratch / 'whisper-server'
    server.write_bytes(b'#!/bin/sh\n')
    server.chmod(0o700)
    (scratch / 'ggml-small-q5_1.bin').write_bytes(b'x')
    (scratch / 'ggml-small.en-q5_1.bin').write_bytes(b'x')
    language_env = dict(env, WHISPER_SERVER=str(server), WHISPER_MODELS=str(scratch))
    with patch.dict(os.environ, language_env, clear=True):
        module = runpy.run_path(cli_path)
        module['command'].__globals__['verified'] = lambda name: True
        args = module['command']('small')
        assert args[args.index('-l') + 1] == 'ru'
        args = module['command']('small.en-q5_1')
        assert args[args.index('-l') + 1] == 'en'
    print('PASS: clean CLI names, --timeout scope, model list, language and logs -f rotation')

    # Default uninstall removes commands, hook and unchanged shortcuts, keeping user data.
    widget_env = env
    subprocess.run([sys.executable, 'scripts/widget.py', 'install'], env=widget_env, check=True,
                   stdout=subprocess.DEVNULL)
    folder = home / '.shortcuts/whisperctl'
    shortcuts = home / '.shortcuts/personal'
    shortcuts.write_text('keep')
    (folder / 'status').write_bytes((folder / 'status').read_bytes() + b'# user edit\n')
    config, models, state, source = populate(home, prefix)
    result = raw_uninstall(env, cli_path, 'uninstall')
    assert result.returncode == 0, result
    for name in ('whisperctl', 'whisper-watchdog', 'whisper-download', 'whisper-update'):
        assert not (prefix / 'bin' / name).exists()
    assert not (home / '.termux/boot/90-whisperctl').exists()
    assert {p.name for p in folder.iterdir()} == {'status'}
    assert shortcuts.read_text() == 'keep'
    assert config.is_file() and models.is_dir() and source.is_dir() and (home / 'widget.py').is_file()
    assert not (state / 'enabled').exists() and (state / 'paused').exists()
    print('PASS: default uninstall keeps models, config, state, source and edited shortcuts')

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    home, prefix, env, cli_path = make_env(root)
    config, models, state, source = populate(home, prefix)
    backup = state / 'previous-install'
    backup.mkdir()
    backup_data = {'whisperctl': hashlib.sha256(b'old').hexdigest()}
    (backup / 'whisperctl').write_bytes(b'old')
    encoded = json.dumps(backup_data).encode()
    (backup / 'index.json').write_bytes(encoded)
    (backup / '.whisperctl-v1').write_text(hashlib.sha256(encoded).hexdigest())
    symlink_target = root / 'outside-model'
    symlink_target.write_bytes(b'outside')
    (models / 'ggml-small-q8_0.bin').symlink_to(symlink_target)
    before = sorted(str(p.relative_to(root)) for p in root.rglob('*'))
    refused = raw_uninstall(env, cli_path, 'uninstall', '--purge', stdin=subprocess.DEVNULL)
    assert refused.returncode == 1 and '--yes' in refused.stderr
    assert sorted(str(p.relative_to(root)) for p in root.rglob('*')) == before
    result = raw_uninstall(env, cli_path, 'uninstall', '--purge', '--yes')
    assert result.returncode == 0, result
    for name in ('whisperctl', 'whisper-watchdog', 'whisper-download', 'whisper-update'):
        assert not (prefix / 'bin' / name).exists()
    assert not (home / '.termux/boot/90-whisperctl').exists()
    assert not config.exists() and not config.parent.exists()
    assert not state.exists()
    assert not source.exists()
    assert not (home / 'widget.py').exists()
    assert not (models / 'ggml-small-q5_1.bin').exists()
    assert not (models / 'ggml-small-q5_1.bin.lock').exists()
    assert not (models / 'ggml-tiny-q5_1.bin').exists()
    assert (models / 'keep.bin').read_bytes() == b'foreign'
    assert (models / 'ggml-small-q8_0.bin').is_symlink()
    assert symlink_target.read_bytes() == b'outside'
    print('PASS: purge cleans data, requires --yes and preserves unknown files, symlinks and links')

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    home, prefix, env, cli_path = make_env(root)
    custom = root / 'custom-server'
    custom.write_text('#!/bin/sh\nexit 0\n')
    custom.chmod(0o700)
    env['WHISPER_SERVER'] = str(custom)
    source = home / 'whisper.cpp'
    source.mkdir()
    subprocess.run(['git', 'init', '-q', str(source)], check=True)
    subprocess.run(['git', '-C', str(source), 'remote', 'add', 'origin',
                    'https://github.com/ggml-org/whisper.cpp.git'], check=True)
    result = raw_uninstall(env, cli_path, 'uninstall', '--purge', '--yes')
    assert result.returncode == 0, result
    assert custom.exists() and source.is_dir()
    assert 'Kept custom engine and source' in result.stderr
    print('PASS: purge preserves custom engine and source checkout')
