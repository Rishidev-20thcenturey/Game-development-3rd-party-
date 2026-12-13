"""Make a temporary stage-selection map from the compiler's top-down output."""
import json
import os
from PIL import Image
from lib.road import SURFACES, phys_surface


def write_card(repo, world, road, route):
    # Same metre-to-pixel transform as mapgen.preview, including terrain origin.
    x0, z0, x1, z1 = (2930.0, 555.0, 4016.0, 1180.0)
    scale = 0.64
    bx, bz = world['bounds'][:2]
    image = Image.open(os.path.join(repo, 'docs/renders/map_world.png'))
    box = tuple(int(v) for v in ((x0 - bx)*scale, (z0 - bz)*scale,
                                  (x1 - bx)*scale, (z1 - bz)*scale))
    image = image.crop(box).resize((904, 520), Image.Resampling.LANCZOS)
    out = os.path.join(repo, 'assets/ui/maps')
    os.makedirs(out, exist_ok=True)
    image.save(os.path.join(out, 'snow_top.png'))

    def uv(pos):
        return [round((float(pos[0]) - x0)/(x1-x0), 5),
                round((float(pos[2]) - z0)/(z1-z0), 5)]
    indices = list(range(0, len(road.pos), 8))
    start = uv(route['road']['start']['pos'])
    data = {'world_rect': [x0, z0, x1-x0, z1-z0], 'image_size': [904, 520],
            'closed': True, 'points': [uv(road.pos[i]) for i in indices],
            'surface': [phys_surface(int(road.surface[i])) for i in indices],
            'start': start, 'finish': start,
            'checkpoints': [uv(cp['pos']) for cp in route['checkpoints']]}
    with open(os.path.join(out, 'snow_route.json'), 'w') as f:
        json.dump(data, f, separators=(',', ':'))
