"""Build the release asset from tracked launcher sources, never local credentials."""
import json
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1] / 'bin'
cli = runpy.run_path(str(root / 'whisperctl'))
updater = runpy.run_path(str(root / 'whisper-update'))
manifest = updater['source'](root, cli['VERSION'], cli['ENGINE'])
updater['scripts'](manifest)
print(json.dumps(manifest, sort_keys=True))
