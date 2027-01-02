"""Exercise the installed downloader logic with local fixtures, never a network request."""
import hashlib
import os
from pathlib import Path
import runpy
import sys
import tempfile
from unittest.mock import patch

source = Path('bin/whisper-download').read_text()
fixture = b'fixture weights'
digest = hashlib.sha256(fixture).hexdigest()
name = 'ggml-small-q5_1.bin'


def download(args, **kwargs):
    Path(args[args.index('-o') + 1]).write_bytes(fixture)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    script = root / 'download'
    script.write_text(source.replace('ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb', digest))
    with patch.dict(os.environ, WHISPER_MODELS=tmp), patch.object(sys, 'argv', [str(script), 'small']), \
            patch('subprocess.run', side_effect=download):
        api = runpy.run_path(str(script), run_name='__main__')
        target = root / name
        assert target.read_bytes() == fixture
        stage = root / 'part'
        stage.write_bytes(b'other')
        for existing in (target, root / 'dangling'):
            if existing != target:
                existing.symlink_to(root / 'missing')
            try:
                api['publish'](stage, existing)
            except FileExistsError:
                pass
            else:
                raise AssertionError('publication replaced a concurrent writer')
            assert stage.read_bytes() == b'other'
        assert target.read_bytes() == fixture and (root / 'dangling').is_symlink()
        print('PASS: publish, file collision and dangling symlink')

# Simulate a non-cooperating publisher while curl is running. No real network.
with tempfile.TemporaryDirectory() as tmp:
    import contextlib
    import io
    root = Path(tmp)
    script = root / 'download'
    script.write_text(source.replace('ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb', digest))
    target = root / name
    winner = root / 'winner'
    winner.write_bytes(b'other writer')
    inode = winner.stat().st_ino

    def collision(args, **kwargs):
        download(args, **kwargs)
        winner.rename(target)

    output = io.StringIO()
    with patch.dict(os.environ, WHISPER_MODELS=tmp), patch.object(sys, 'argv', [str(script), 'small']), \
            patch('fcntl.flock'), patch('subprocess.run', side_effect=collision), contextlib.redirect_stdout(output):
        try:
            runpy.run_path(str(script), run_name='__main__')
        except SystemExit as exc:
            assert exc.code and 'Target appeared' in str(exc)
        else:
            raise AssertionError('concurrent publication reported success')
    assert target.stat().st_ino == inode and target.read_bytes() == b'other writer'
    assert 'SHA-256 OK' not in output.getvalue()
    print('PASS: conflicting download preserves inode and bytes without flock')

# Simulate older platforms without the libc wrapper, including Android without link().
from types import SimpleNamespace
import errno

with tempfile.TemporaryDirectory() as tmp, patch('ctypes.CDLL', return_value=object()):
    stage = Path(tmp) / 'verified'
    stage.write_bytes(fixture)
    target = stage.with_name('published')
    publish = api['publish']
    with patch.dict(publish.__globals__, os=SimpleNamespace()):
        try:
            publish(stage, target)
        except OSError as exc:
            assert exc.errno == errno.ENOTSUP
        else:
            raise AssertionError('unsafe publication without kernel support')
        assert not target.exists() and stage.read_bytes() == fixture
    if hasattr(os, 'link'):
        publish(stage, target)
        assert target.read_bytes() == fixture
        try:
            publish(stage, target)
        except FileExistsError:
            pass
        else:
            raise AssertionError('hard-link fallback replaced an existing file')
    print('PASS: unsupported publication fails closed; hard-link path tested where available')

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    script = root / 'download'
    script.write_text(source.replace('ae85e4a935d7a567bd102fe55afc16bb595bdb618e11b2fc7591bc08120411bb', digest))
    with patch.dict(os.environ, WHISPER_MODELS=tmp), patch.object(sys, 'argv', [str(script), 'small']), \
            patch('shutil.disk_usage', return_value=SimpleNamespace(free=0)), \
            patch('subprocess.run') as curl:
        try:
            runpy.run_path(str(script), run_name='__main__')
        except SystemExit as exc:
            assert 'Not enough free space' in str(exc)
        else:
            raise AssertionError('download ignored free space')
        curl.assert_not_called()
    print('PASS: download refuses when free space is insufficient')
