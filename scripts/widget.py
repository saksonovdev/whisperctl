# whisperctl: Termux:Widget helper
"""Install or remove foreground Termux:Widget shortcuts for an existing whisperctl."""
import argparse
import fcntl
import os
import shlex
import stat
import sys
from contextlib import ExitStack
from pathlib import Path

ACTIONS = ('start', 'status', 'restart', 'stop')


def shortcut(prefix, action):
    # Termux auto-closes successful sessions; failed sessions already wait for Enter.
    return f'''#!{prefix}/bin/sh
# installed by whisperctl
printf '%s\\n' 'whisperctl {action}'
{shlex.quote(str(prefix / 'bin/whisperctl'))} {action} || exit "$?"
if [ -t 0 ]; then
    printf '\\n[Enter] '
    IFS= read -r _ || :
fi
'''.encode()


def open_nofollow(path, directory=None):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    return os.fdopen(fd, 'rb')


def check_manager(prefix):
    shell, ctl = prefix / 'bin/sh', prefix / 'bin/whisperctl'
    if not shell.is_file() or not os.access(shell, os.X_OK):
        sys.exit(f'Missing Termux shell: {shell}')
    if not ctl.is_symlink() and ctl.is_file() and os.access(ctl, os.X_OK):
        with open_nofollow(ctl) as f:
            first = f.readline(4096)
            if (first.startswith(b'#!') and first.endswith(b'\n')
                    and f.readline(4096) == b'# installed by whisperctl\n'):
                return
    sys.exit(f'Expected an installed whisperctl at {ctl}')


def unlink_if_same(directory, name, fd):
    # Leave a replacement alone if another writer changed the directory entry.
    try:
        if not os.path.samestat(os.fstat(fd), os.stat(name, dir_fd=directory, follow_symlinks=False)):
            return False
        os.unlink(name, dir_fd=directory)
    except FileNotFoundError:
        pass
    return True


def handle_existing(directory, name, data, *, remove):
    info = os.stat(name, dir_fd=directory, follow_symlinks=False)
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o700:
        return False
    with open_nofollow(name, directory) as f:
        if not os.path.samestat(info, os.fstat(f.fileno())) or f.read(len(data) + 1) != data:
            return False
        return not remove or unlink_if_same(directory, name, f.fileno())


def apply(directory, prefix, install):
    fcntl.flock(directory, fcntl.LOCK_EX | fcntl.LOCK_NB)
    missing = {}
    for name in ACTIONS:
        data = shortcut(prefix, name)
        try:
            owned = handle_existing(directory, name, data, remove=not install)
        except FileNotFoundError:
            missing[name] = data
            continue
        if not owned:
            if install:
                sys.exit(f'Refusing to overwrite ~/.shortcuts/whisperctl/{name}')
            print(f'Kept modified or unrelated shortcut: {name}', file=sys.stderr)

    if not install:
        return
    # Check all names before creating any. O_EXCL also protects late arrivals.
    # Keep the new files open until rollback finishes so their inodes cannot be reused.
    with ExitStack() as opened, ExitStack() as rollback:
        for name, data in missing.items():
            fd = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600, dir_fd=directory)
            opened.callback(os.close, fd)
            rollback.callback(unlink_if_same, directory, name, fd)
            if os.write(fd, data) != len(data):
                raise OSError(f'Incomplete write: {name}')
            os.fsync(fd)
            os.fchmod(fd, 0o700)
        rollback.pop_all()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('install', 'remove'))
    install = parser.parse_args().action == 'install'
    prefix = Path(os.getenv('PREFIX', ''))
    home = Path(os.getenv('HOME', ''))
    if not home.is_absolute() or not prefix.is_absolute() or any(c.isspace() for c in str(prefix)):
        parser.error('Run in Termux with absolute HOME and PREFIX (no whitespace in PREFIX)')
    if install:
        check_manager(prefix)

    # Pin both directory components so neither can redirect writes through a symlink.
    with ExitStack() as stack:
        parent = None
        for part in (home, '.shortcuts', 'whisperctl'):
            if install and parent is not None:
                try:
                    os.mkdir(part, 0o700, dir_fd=parent)
                except FileExistsError:
                    pass
            try:
                parent = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            except FileNotFoundError:
                if not install:
                    return
                raise
            stack.callback(os.close, parent)
        apply(parent, prefix, install)
    if install:
        print('Shortcuts ready in ~/.shortcuts/whisperctl/. Add or refresh Termux:Widget.')
    else:
        print('Refresh Termux:Widget to update the shortcut list.')


if __name__ == '__main__':
    try:
        main()
    except OSError as err:
        sys.exit(f'Termux:Widget setup failed: {err}')
