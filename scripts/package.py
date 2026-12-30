"""Build the release asset from tracked launcher sources, never local credentials."""
import ast
import json
from pathlib import Path
import runpy

root = Path(__file__).resolve().parents[1] / 'bin'
tree = ast.parse((root / 'whisperctl').read_text())
cli = {node.targets[0].id: ast.literal_eval(node.value) for node in tree.body
       if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
       and node.targets[0].id in ('VERSION', 'ENGINE')}
updater = runpy.run_path(str(root / 'whisper-update'))
manifest = updater['source'](root, cli['VERSION'], cli['ENGINE'])
updater['scripts'](manifest)
print(json.dumps(manifest, sort_keys=True))
