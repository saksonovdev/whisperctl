import hashlib
import json
from pathlib import Path
import os
import runpy
import subprocess
import sys
import tempfile
from unittest.mock import patch

with tempfile.TemporaryDirectory() as d:
    os.environ.update(HOME=d, PREFIX=d + '/prefix', WHISPER_PORT='48732')
    for key in list(os.environ):
        if key.startswith('WHISPER_') and key != 'WHISPER_PORT':
            del os.environ[key]
    subprocess.run(['bash','install.sh','--no-download','--no-packages','--no-build'],check=True)
    root = Path(d) / 'prefix/bin'
    cli = runpy.run_path(str(root / 'whisperctl'))
    mod = runpy.run_path(str(root / 'whisper-update'))
    apply = mod['upgrade']
    v = 'v0.2.2'
    payload = mod['source'](Path('bin'), v, cli['ENGINE'])
    payload['files']['whisperctl'] = payload['files']['whisperctl'].replace('v0.2.1', v)
    body = json.dumps(payload).encode()
    meta = dict(tag_name=v, draft=False, prerelease=False, assets=[dict(name='whisperctl.json',digest='sha256:'+hashlib.sha256(body).hexdigest())])
    def snapshot():
        return {p:p.read_bytes() for p in Path(d).rglob('*') if p.is_file()}
    before = snapshot()
    with patch.dict(apply.__globals__,fetch=lambda url:json.dumps(meta).encode() if 'api.github.com' in url else body):
        apply(cli,['update','--dry-run'])
        apply(cli,['update','--check'])
        assert before == snapshot()
        with patch.dict(apply.__globals__,fetch=lambda url:json.dumps(meta).encode() if 'api.github.com' in url else b'corrupt'):
            try:
                apply(cli,['update'])
            except ValueError as exc:
                assert 'SHA-256' in str(exc)
            else:
                raise AssertionError('bad digest accepted')
        assert before == snapshot()
        apply(cli,['update','--version',v])
        assert runpy.run_path(str(root/'whisperctl'))['VERSION'] == v
        apply(cli,['rollback'])
        assert all(p.read_bytes()==b for p,b in before.items())
        print('PASS: offline release preview, corrupt asset, update and rollback')
