"""Writes the models from Blender into plain script files: gzipped, then base64 text.
The page can then open from anywhere, even where .glb files are not served."""
import base64, gzip, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = {'city-model.js': {'city': 'CITY', 'insides': 'INSIDES', 'closeups': 'EXHIBITS', 'layers': 'LAYERS_3D'}, 'core-board-model.js': {'core-board': 'CORE_BOARD', 'phone': 'PHONE', 'radio': 'RADIO'}}
for out, models in FILES.items():
    text = '// 3D models made in Blender, gzipped and written as base64 text by tools/pack.py.\n'
    for name, variable in models.items():
        data = gzip.compress((ROOT / 'tools/build' / (name + '.glb')).read_bytes(), 9, mtime=0)
        text += f'window.{variable}="{base64.b64encode(data).decode()}";\n'
    (ROOT / 'site' / out).write_text(text)
    print(out, round(len(text) / 1e6, 2), 'MB')
