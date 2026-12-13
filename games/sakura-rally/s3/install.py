#!/usr/bin/env python3
"""Install S3 ONLY into a disposable, prepared Sakura Rally project."""
from pathlib import Path
import shutil,sys
if len(sys.argv)!=2: raise SystemExit('Usage: python3 install.py <prepared scratch project>')
root=Path(sys.argv[1]).resolve()
if not (root/'mobile/ci').is_dir() or not (root/'scripts/world/map_world.gd').is_file():
    raise SystemExit('Expected a prepared, disposable Sakura Rally project')
target=root/'s3'
if target.exists(): raise SystemExit('S3 already exists: use a fresh scratch project')
target.mkdir()
here=Path(__file__).resolve().parent
for f in ['s3_world.gd','route.json','preview.gd','probe.gd','capture.gd','drive_probe.gd']:
    shutil.copy2(here/f,target/f)
shutil.copytree(here/'assets',target/'assets')
print('Installed separate S3 prototype under',target,'; no live stage or export settings changed.')
