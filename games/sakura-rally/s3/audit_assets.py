#!/usr/bin/env python3
"""Report scene-space dimensions and geometry cost of the owner's S3 GLBs.

Install numpy and trimesh, then run: python games/sakura-rally/s3/audit_assets.py
This is an offline planning aid, not a substitute for Godot import or visual review.
"""
from pathlib import Path
import json
import trimesh

ASSETS = Path(__file__).resolve().parent / 'assets'
NAMES = ('mountain_house', 'pine_broad', 'pine_tall', 'stone_lantern',
         'wooden_signboard', 'snowman')


def inspect(path):
    scene = trimesh.load(path, force='scene', process=False)
    bounds = scene.bounds
    if bounds is None:
        raise ValueError(f'{path}: no mesh bounds')
    instances = list(scene.graph.nodes_geometry)
    # Count drawn triangles per instance, rather than just unique geometry.
    triangles = sum(len(scene.geometry[scene.graph[node][1]].faces) for node in instances)
    return {
        'name': path.stem,
        'bounds_m': bounds.round(3).tolist(),
        'size_m': (bounds[1] - bounds[0]).round(3).tolist(),
        'mesh_instances': len(instances),
        'triangles_per_model_instance': triangles,
    }


if __name__ == '__main__':
    print(json.dumps([inspect(ASSETS / (name + '.glb')) for name in NAMES], indent=2))
