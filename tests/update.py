import hashlib
import json
from pathlib import Path
import os
import runpy
import socket
import subprocess
import sys
import tempfile
from unittest.mock import patch

with tempfile.TemporaryDirectory() as d, socket.socket() as reserved:
    reserved.bind(('127.0.0.1', 0))
    os.environ.update(HOME=d, PREFIX=d + '/prefix', WHISPER_PORT=str(reserved.getsockname()[1]))
    for key in list(os.environ):
        if key.startswith('WHISPER_') and key != 'WHISPER_PORT':
            del os.environ[key]
    subprocess.run(['bash','install.sh','--no-download','--no-packages','--no-build'],check=True)
    root = Path(d) / 'prefix/bin'
    cli = runpy.run_path(str(root / 'whisperctl'))
    mod = runpy.run_path(str(root / 'whisper-update'))
    apply = mod['upgrade']
    base_version, patch_version = cli['VERSION'].rsplit('.', 1)
    v = f'{base_version}.{int(patch_version) + 1}'
    payload = mod['source'](Path('bin'), v, cli['ENGINE'])
    payload['files']['whisperctl'] = payload['files']['whisperctl'].replace(cli['VERSION'], v, 1)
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
        try:
            apply(cli,['update'])
        except ValueError as exc:
            assert 'Concurrent' in str(exc)
        else:
            raise AssertionError('stale manager accepted')
        actual = runpy.run_path(str(root / 'whisperctl'))
        apply(actual,['rollback'])
        assert all(p.read_bytes()==b for p,b in before.items())
        print('PASS: offline release preview, corrupt asset, update and rollback')

        from unittest.mock import Mock
        simulated = dict(cli, running=lambda:True, healthy=lambda:True, stop=Mock())
        try:
            apply(simulated,['update'])
        except SystemExit:
            pass
        else:
            raise AssertionError('missing engine was accepted')
        simulated['stop'].assert_not_called()
        engine = cli['server']
        engine.parent.mkdir(parents=True, exist_ok=True)
        engine.write_text('fixture')
        engine.chmod(0o700)
        weights = cli['model_dir'] / cli['models']['small']
        weights.parent.mkdir(parents=True, exist_ok=True)
        weights.write_bytes(b'broken')
        try:
            apply(simulated,['update'])
        except SystemExit as exc:
            assert 'verification failed' in str(exc)
        else:
            raise AssertionError('corrupt model accepted')
        simulated['stop'].assert_not_called()
        with cli['acquire']('control.lock'):
            try:
                apply(cli,['update'])
            except ValueError as exc:
                assert 'in progress' in str(exc)
            else:
                raise AssertionError('overlapping update admitted')
        simulated['command'] = lambda name: None
        with patch.dict(apply.__globals__, stage=Mock(side_effect=OSError(28,'No space'))):
            try:
                apply(simulated,['update'])
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('expected failed staging')
        simulated['stop'].assert_not_called()
        real_replace = os.replace
        def fail_second(src, dst):
            if dst.name == 'whisper-watchdog':
                raise OSError(28,'No space')
            real_replace(src, dst)
        with patch('os.replace', side_effect=fail_second):
            try:
                apply(cli,['update'])
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('expected replacement failure')
        assert all(p.read_bytes()==b for p,b in before.items())
        failed = Mock(); failed.poll.return_value=1
        ready = Mock(); ready.poll.return_value=None
        with patch('subprocess.Popen',side_effect=[failed,ready]) as launched:
            try:
                apply(simulated,['update'])
            except ValueError as exc:
                assert 'Startup failed' in str(exc)
            else:
                raise AssertionError('expected startup failure')
            assert launched.call_count==2
        assert all(p.read_bytes()==b for p,b in before.items())
        print('PASS: stale version, preflight, disk errors, failed activation and automatic rollback')
        backup = cli['state'] / 'previous-install'
        def saved():
            return {p.name:p.read_bytes() for p in backup.iterdir()}
        prior = saved()
        simulated['stop'].reset_mock()
        with patch('os.fsync',side_effect=OSError(28,'Delayed write failure')):
            try:
                apply(simulated,['update'])
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('ignored snapshot fsync failure')
        simulated['stop'].assert_not_called()
        original = Path.rename
        def fail_publish(src, dst):
            if src.name == 'snapshot' and dst == backup:
                raise OSError(28, 'backup publication failure')
            return original(src, dst)
        with patch.object(Path,'rename',fail_publish):
            try:
                apply(cli,['update'])
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('ignored backup publication failure')
        assert saved()==prior and all(p.read_bytes()==b for p,b in before.items())
        print('PASS: sync and publication failures preserve prior backup')
        sync = mod['sync_dir']
        def late_sync(path):
            if path == cli['state'] and saved() != prior:
                raise OSError(28, 'late directory flush failure')
            sync(path)
        with patch.dict(apply.__globals__,sync_dir=late_sync):
            try:
                apply(cli,['update'])
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('ignored late sync failure')
        assert saved()==prior and all(p.read_bytes()==b for p,b in before.items())
        child = Mock(); child.poll.return_value=None
        with patch.dict(cli['supervise'].__globals__, command=lambda n:['stub'],
                        note=Mock(side_effect=[OSError(28,'logging failed'),None])), \
                patch('signal.signal'), patch('subprocess.Popen',return_value=child):
            try:
                cli['supervise']()
            except OSError as exc:
                assert exc.errno==28
            else:
                raise AssertionError('expected failed log')
        child.terminate.assert_called_once()
        child.wait.assert_called_once_with(timeout=8)
        print('PASS: late fsync recovery and child cleanup on startup log failure')
        # A near-match in an otherwise valid script is not an ownership marker.
        for location, op in ((root, 'update'), (backup, 'rollback')):
            name = 'whisper-download'
            path = location / name
            original_bytes = path.read_bytes()
            fake = original_bytes.replace(mod['MARK'], b'#' + mod['MARK'], 1)
            path.write_bytes(fake)
            if location == backup:
                manifest = json.loads(prior['index.json'])
                manifest[name] = hashlib.sha256(fake).hexdigest()
                encoded = json.dumps(manifest).encode()
                (backup/'index.json').write_bytes(encoded)
                (backup/'.whisperctl-v1').write_text(hashlib.sha256(encoded).hexdigest())
            unchanged = snapshot()
            try:
                apply(cli, [op])
            except ValueError as exc:
                assert 'Unmanaged' in str(exc), exc
            else:
                raise AssertionError(f'partial marker accepted during {op}')
            assert snapshot() == unchanged
            path.write_bytes(original_bytes)
            for filename in ('index.json', '.whisperctl-v1'):
                (backup/filename).write_bytes(prior[filename])
        print('PASS: exact marker required in installed and backup commands')
        foreign = backup / 'unrelated.txt'
        foreign.write_text('keep')
        for action in ('update', 'rollback'):
            unchanged = snapshot()
            try:
                apply(cli,[action])
            except ValueError:
                pass
            else:
                raise AssertionError('foreign data accepted')
            assert snapshot() == unchanged
        foreign.unlink()
        part = json.dumps({'whisperctl':json.loads(prior['index.json'])['whisperctl']}).encode()
        (backup/'index.json').write_bytes(part)
        (backup/'.whisperctl-v1').write_text(hashlib.sha256(part).hexdigest())
        unchanged = snapshot()
        try:
            apply(cli,['rollback'])
        except ValueError as exc:
            assert 'Incomplete' in str(exc)
        else:
            raise AssertionError('partial backup accepted')
        assert snapshot()==unchanged
        backup.rename(backup.with_name('invalid-fixture'))
        backup.mkdir()
        foreign.write_text('keep')
        unchanged = snapshot()
        try:
            apply(cli,['update'])
        except ValueError:
            pass
        else:
            raise AssertionError('unmanaged backup accepted')
        assert unchanged == snapshot()
        print('PASS: partial index, unrelated files and unmanaged backup retained')
    helper = root / 'whisper-update'
    original_helper = helper.read_bytes()
    for wrong in ('## installed by whisperctl', '# other\n# installed by whisperctl', '# installed by whis\x00perctl'):
        foreign = ('#!/usr/bin/env python3\n' + wrong + '\nraise SystemExit(73)\n').encode()
        helper.write_bytes(foreign)
        result = subprocess.run([sys.executable, str(root/'whisperctl'), 'update', '--check'],capture_output=True)
        assert result.returncode == 1 and b'Unmanaged update helper' in result.stderr
        result = subprocess.run(['bash','install.sh','--no-packages','--no-build','--no-download'],capture_output=True)
        assert result.returncode != 0 and helper.read_bytes() == foreign
    subprocess.run(['bash','uninstall.sh'],check=True)
    assert helper.read_bytes() == foreign
    print('PASS: never execute, overwrite or uninstall a foreign update helper')

# A bounded read must never manufacture a newline at its size limit.
for operation in ('install', 'uninstall'):
    with tempfile.TemporaryDirectory() as tmp:
        prefix = Path(tmp) / 'prefix'
        foreign = prefix / 'bin/whisper-update'
        foreign.parent.mkdir(parents=True)
        content = b'#!' + b'x' * 4094 + b'# installed by whisperctl\n'
        foreign.write_bytes(content)
        env = dict(os.environ, HOME=tmp, PREFIX=str(prefix))
        cmd = ['bash', operation + '.sh']
        if operation == 'install':
            cmd += ['--no-packages', '--no-build', '--no-download']
        result = subprocess.run(cmd, env=env, capture_output=True)
        assert foreign.exists() and foreign.read_bytes() == content, operation
        assert result.returncode == (1 if operation == 'install' else 0), result
        print('PASS: no false newline at 4096 bytes:', operation)
