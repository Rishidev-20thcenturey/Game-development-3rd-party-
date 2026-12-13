#!/usr/bin/env python3
"""Compile and survey S3 road specs with the real pinned world compiler.

Usage: python check_roads.py /path/to/prepared/upstream
No game files are modified and no playable map is generated.
"""
import sys
from pathlib import Path

import numpy as np

project = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(project / 'tools/mapgen'))
from lib import junction  # noqa: E402
from lib.road import build_road  # noqa: E402
from maps import world  # noqa: E402
from snow_roads import roads  # noqa: E402

snow_spec, branch_spec = roads()
snow, branch = build_road(snow_spec), build_road(branch_spec)
loops = {'momiji': world._MR, 'snow': snow}
for name, road in [('snow', snow), ('snow_branch', branch)]:
    grade = np.abs(np.diff(road.pos[:, 1])) / np.maximum(np.diff(road.dist), 1e-6)
    print(f'{name}: {road.length:.1f} m, grade max {grade.max()*100:.1f}%, '
          f'min radius {1/max(np.abs(road.curv).max(), 1e-6):.1f} m')
    assert np.isfinite(road.pos).all() and np.isfinite(road.curv).all()
    assert road.length > 300 and grade.max() < 0.18
    assert 1 / max(np.abs(road.curv).max(), 1e-6) > 20.0
for f in branch_spec['forks']:
    j = junction.find(branch, loops[f['road']], f['cp'], f['end'], f['road'])
    print(f"fork {f['road']}: branch sample {j.fork_i}, loop sample {j.loop_fork}, side {j.side_l}")
    assert 0 <= j.fork_i < len(branch.pos)
# Away from the mouths, a second crossing would cut through an existing road.
for loop, samples in ((world._MR, branch.pos[100:]), (snow, branch.pos[:-120])):
    distance = np.linalg.norm(samples[:, None, [0, 2]] - loop.pos[None, :, [0, 2]], axis=-1)
    clearance = float(distance.min())
    print(f'non-fork centreline clearance: {clearance:.1f} m')
    assert clearance > 20.0
print('Road geometry survey passed. This is not a compiled or driven stage.')
