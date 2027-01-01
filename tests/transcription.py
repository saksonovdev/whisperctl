"""Exercise the installed diagnostic using synthetic PCM and loopback only."""
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import os
from pathlib import Path
import subprocess
import tempfile
from threading import Thread
import time
import wave


def sample(rate=16000, frames=160):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wav:
        wav.setparams((1, 2, rate, 0, 'NONE', ''))
        wav.writeframes(b'\x01\x00' * frames)
    return buf.getvalue()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.server.requests.append(self.path)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')

    def do_POST(self):
        body = self.rfile.read(int(self.headers['Content-Length']))
        self.server.requests.append((self.path, self.headers, body))
        code, reply = self.server.reply
        self.send_response(code, 'PRIVATE')
        if 300 <= code < 400:
            self.send_header('Location', self.server.redirect)
        self.send_header('Content-Length', str(len(reply) + self.server.missing))
        self.end_headers()
        if self.server.slow:
            # Individual reads keep succeeding. The overall deadline must fire.
            for byte in reply:
                try:
                    self.wfile.write(bytes([byte]))
                except OSError:
                    return
                time.sleep(0.1)
        else:
            self.wfile.write(reply)


def start_server(server):
    server.requests = []
    server.reply = (200, b'{"text":"  recognized\\ntext  "}')
    server.slow = False
    server.missing = 0
    Thread(target=server.serve_forever, daemon=True).start()


def check_request(language):
    (path, headers, body), = server.requests
    server.requests.clear()
    assert path == '/v1/audio/transcriptions'
    assert headers['Host'] == f'127.0.0.1:{server.server_port}'
    msg = BytesParser(policy=policy.default).parsebytes(
        b'Content-Type: ' + headers['Content-Type'].encode() + b'\r\n\r\n' + body)
    assert msg.get_content_type() == 'multipart/form-data'
    fields = {p.get_param('name', header='Content-Disposition'): p for p in msg.iter_parts()}
    assert fields['model'].get_content() == 'whisper-1'
    assert fields['language'].get_content() == language
    assert fields['file'].get_filename() == 'sample.wav'
    assert fields['file'].get_content_type() == 'audio/wav'
    assert fields['file'].get_payload(decode=True) == sample()


def snapshot():
    return {p: p.lstat().st_mtime_ns for p in root.rglob('*')}


def run(*args, expected=0, **extra):
    before = snapshot()
    proc = subprocess.run([cli, 'test', *args], env=dict(env, **extra), capture_output=True,
                          text=True, timeout=6)
    assert proc.returncode == expected, (args, proc)
    assert 'Traceback' not in proc.stderr and 'PRIVATE' not in proc.stderr, proc
    if expected:
        assert not proc.stdout and proc.stderr, proc
    else:
        assert proc.stdout == 'recognized text\n' and not proc.stderr, proc
    assert not trap.requests, 'Followed a redirect, used a proxy or ignored the selected port'
    assert snapshot() == before, 'Diagnostic changed installation or state'
    return proc.stderr


with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server, \
        ThreadingHTTPServer(('127.0.0.1', 0), Handler) as trap:
    start_server(server)
    start_server(trap)
    proxy = f'http://127.0.0.1:{trap.server_port}'
    server.redirect = proxy + '/redirect'
    root = Path(tmp)
    home, prefix = root / 'home', root / 'prefix'
    cli = prefix / 'bin/whisperctl'
    env = {k: v for k, v in os.environ.items() if not k.startswith('WHISPER_')}
    env.update(HOME=str(home), PREFIX=str(prefix), WHISPER_STATE=str(root / 'state'),
               http_proxy=proxy, HTTP_PROXY=proxy, no_proxy='', NO_PROXY='')
    subprocess.run(['bash', 'install.sh', '--no-packages', '--no-build', '--no-download'],
                   env=env, check=True)
    config = home / '.config/whisperctl/whisper.conf'
    config.write_text(f'WHISPER_PORT={server.server_port}\nWHISPER_LANG=ru\n')
    assert 'whisperctl test /path' in run(expected=1)
    wav = home / 'whisper.cpp/samples/jfk.wav'
    wav.parent.mkdir(parents=True)
    wav.write_bytes(sample())
    before = snapshot()
    doctor = subprocess.run([cli, 'doctor'], env=env, capture_output=True, text=True, timeout=6)
    assert doctor.returncode == 1 and 'OK  loopback /health' in doctor.stdout
    assert server.requests == ['/health'] and snapshot() == before
    server.requests.clear()
    run()
    check_request('en')
    wav.unlink()
    custom = home / 'private "name".wav'
    custom.write_bytes(sample())
    config.write_text(f'WHISPER_PORT={trap.server_port}\nWHISPER_SERVER=~/custom/bin/server\n')
    run(custom, '--timeout', '5', WHISPER_PORT=str(server.server_port))
    check_request('auto')
    config.write_text(f'WHISPER_PORT={server.server_port}\n')
    for data in (b'', b'not audio', sample(8000), sample(frames=0), sample()[:-1]):
        wav.write_bytes(data)
        assert 'WAV' in run(expected=1)
    with wav.open('wb') as f:
        f.truncate(8 * 1024 * 1024 + 1)
    assert '8 MiB' in run(expected=1)
    wav.unlink()
    wav.symlink_to(custom)
    run(expected=1)
    wav.unlink()
    os.mkfifo(wav)
    run(expected=1)
    wav.unlink()
    wav.write_bytes(sample())
    for args in (('--timeout', '0'), ('--timeout', '601'), ('--json',), ('one', 'two')):
        run(*args, expected=2)
    assert not server.requests
    for code in (201, 301, 302, 303, 307, 308, 400, 500):
        server.reply = (code, b'{"text":"PRIVATE"}')
        assert f'HTTP {code}' in run(expected=1)
        check_request('en')
    for reply in (b'', b'PRIVATE', b'\xff', b'[]', b'null', b'{}', b'{"text":42}',
                  b'{"text":"  \\n"}', b'{"text":"\\u001b"}', b'{"error":1,"text":"PRIVATE"}',
                  b'{"text":"PRIVATE"}' + b' ' * 65536, b'[' * 2000):
        server.reply = (200, reply)
        run(expected=1)
        check_request('en')
    server.reply = (200, b'{"text":"PRIVATE"}')
    server.missing = 1
    assert 'incomplete' in run(expected=1)
    check_request('en')
    server.missing = 0
    server.slow = True
    assert 'timed out' in run('--timeout', '1', expected=1)
    check_request('en')
    server.shutdown()
    server.server_close()
    assert 'doctor' in run(expected=1)
    trap.shutdown()
    print('PASS: installed WAV test, direct multipart, deadlines, safe failures and unchanged state')
