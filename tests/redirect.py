"""A loopback redirect must never count as a successful local health response."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.server.paths.append(self.path)
        if self.path == '/health':
            self.send_response(302)
            self.send_header('Location', '/other')
            self.end_headers()
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}')


with tempfile.TemporaryDirectory() as home, HTTPServer(('127.0.0.1', 0), Handler) as server:
    server.paths = []
    Thread(target=server.serve_forever, daemon=True).start()
    env = {k: v for k, v in os.environ.items() if not k.startswith('WHISPER_')}
    env.update(HOME=home, WHISPER_PORT=str(server.server_port))
    result = subprocess.run([sys.executable, 'bin/whisperctl', 'doctor'], env=env,
                            capture_output=True, timeout=10, text=True)
    server.shutdown()
    assert result.returncode == 1 and 'FAIL loopback' in result.stdout, result
    assert server.paths == ['/health'], server.paths
    assert not list(Path(home).iterdir())
