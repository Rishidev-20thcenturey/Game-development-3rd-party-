#!/usr/bin/env python3
"""Configure an already-prepared scratch copy as a separate S3-only Android test."""
from pathlib import Path
import shutil,sys
if len(sys.argv)!=2: raise SystemExit('Usage: install_mobile.py <scratch project with S3>')
root=Path(sys.argv[1]).resolve(); here=Path(__file__).resolve().parent
if not (root/'s3/s3_world.gd').is_file(): raise SystemExit('Install the S3 prototype first')
for f in ('mobile_main.gd','mobile_main.tscn','mobile_probe.gd'): shutil.copy2(here/f,root/'s3'/f)
p=root/'project.godot';s=p.read_text()
import re
s,n=re.subn(r'^run/main_scene=.*$', 'run/main_scene="res://s3/mobile_main.tscn"',s,flags=re.M)
if n!=1: raise SystemExit('Expected one main scene')
s=s.replace('config/name="Hanami Drift"','config/name="Hanami S3 Test"')
p.write_text(s)
p=root/'export_presets.cfg';s=p.read_text()
if s.count('package/unique_name="com.rishidev.hanamidrift"')!=2: raise SystemExit('Unexpected Android presets')
s=s.replace('package/unique_name="com.rishidev.hanamidrift"','package/unique_name="com.rishidev.hanamidrifts3test"').replace('package/name="Hanami Drift"','package/name="Hanami S3 Test"')
p.write_text(s)
print('Configured S3-only test package com.rishidev.hanamidrifts3test')
