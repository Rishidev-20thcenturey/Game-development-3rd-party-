"""Experimental S3 world-compiler extension. Only applied in a disposable build."""
import copy
from lib.region import Frame
from maps.snow_roads import roads


def extend(world_module):
    world = world_module.WORLD
    loop, branch = roads()
    spec = copy.deepcopy(world_module.MOMIJI)
    spec['id'] = 'snow'
    spec['seed'] = 83
    spec['terrain'] = {
        'level_sigma': 110.0,
        'relief': {'near': 18.0, 'far': 150.0, 'scale': 210.0, 'amp': 33.0, 'detail': 2.0, 'rise': 42.0},
        'hills': [
            {'pos': (3500, 1280), 'radius': 220, 'height': 65, 'ridged': True},
            {'pos': (4010, 950), 'radius': 220, 'height': 90, 'ridged': True},
            {'pos': (3400, 500), 'radius': 180, 'height': 55, 'ridged': True},
        ],
        'pads': [
            {'road_at': 0, 'offset_m': off, 'lateral': lat, 'radius': 11.0, 'blend': 9.0}
            for off, lat in [(-72, -19), (-50, 20), (-26, -19), (-4, 20), (20, -19), (44, 20), (68, -19), (92, 20)]
        ],
    }
    pal = spec['palette']
    pal.update({
        'grass': ['c7d3db', 'b7c8d3', 'd9e2e7'], 'grass_dry': 'c9d5dd',
        'verge_grass': 'd5dfe4', 'forest_floor': 'a5b9c3', 'field': 'cbd8de',
        'field2': 'c0cfd7', 'bund': 'aabcc6', 'rock': '9faeb9',
        'rock_dark': '778c9a', 'dirt': 'a5b3b9', 'sand': 'c4d1d7',
        'mountain': 'aabdc9', 'rail': 'd8dee3', 'rail_post': '8a9aa3',
        'canopy': ['9baeb6', 'a8bdc6', 'b7c9d1'],
    })
    # Remove autumn leaf/litter painting and seasonal authored objects.
    for k in ('litter', 'petal'):
        pal.pop(k, None)
    spec['backdrop'] = {'color': '879fad', 'color_far': 'aebfcd', 'snow_color': 'd6e0e6',
                        'snow': 250.0, 'height': 620.0, 'base': 150.0, 'inner': 175.0, 'scale': 440.0}
    def feature(prop, cp, offset, lateral, scale=1.0):
        return {'kind': 'single', 'prop': prop, 'road_at': cp, 'offset_m': offset,
                'lateral': lateral, 'face': 'road', 'scale': scale, 'sink': 0.05}
    # Village around the start, a forest shrine, and a ridge stopping place.
    spec['features'] = [
        feature('s3_house', 0, off, lat, 1.8)
        for off, lat in [(-72, -19), (-50, 20), (-26, -19), (-4, 20), (20, -19), (44, 20), (68, -19), (92, 20)]
    ] + [
        feature('s3_lantern', 0, off, lat)
        for off, lat in [(-28, -9), (-7, -9), (14, -9), (35, 9), (56, 9)]
    ] + [feature('s3_sign', 0, -45, 8), feature('s3_snowman', 0, 30, -13, 0.36),
         feature('s3_lantern', 5, 10, 9), feature('s3_sign', 8, 5, -10),
         feature('s3_lantern', 8, -8, -9)]
    # Carefully spaced, road-facing forest edges beyond the village. Keep the
    # carriageway and apex sight lines clear; compiler corridor enforcement
    # is still the final authority on collision placement.
    spec['features'] += [
        feature('s3_pine_tall' if k % 2 else 's3_pine_broad', cp, off, side * lateral, scale)
        for cp in (2, 5, 8, 11, 13)
        for k, (off, side, lateral, scale) in enumerate([
            (-40, -1, 15, 1.5), (-25, 1, 18, 1.8), (-8, -1, 20, 1.8),
            (8, 1, 14, 1.5), (25, -1, 17, 1.7), (44, 1, 20, 1.8)])
    ]
    spec['features'] += [feature('s3_lantern', cp, off, lat)
                         for cp, off, lat in [(3, 8, -10), (5, 30, -10), (8, 12, -10), (11, 10, 10)]]
    spec['signs'] = []
    spec['parked'] = []
    spec['scatter'] = [
        # Denser foreground forest, still excluded from the village and road.
        {'name': 'roadside_pines', 'props': ['s3_pine_broad', 's3_pine_tall'],
         'spacing': 10.0, 'density': 0.76, 'road_min': 8.5, 'road_max': 70.0,
         'slope_max': 38.0, 'scale': (1.5, 2.3), 'sink': 0.12,
         'exclude': [(3180, 720, 95)]},
        {'name': 'snow_pines', 'props': ['s3_pine_broad', 's3_pine_tall'],
         'spacing': 18.0, 'density': 0.48, 'road_min': 70.0, 'road_max': 190.0,
         'slope_max': 38.0, 'scale': (1.2, 2.0), 'sink': 0.12},
        {'name': 'distant_pines', 'props': ['s3_pine_broad', 's3_pine_tall'],
         'spacing': 30.0, 'density': 0.25, 'road_min': 190.0,
         'slope_max': 40.0, 'scale': (1.2, 1.8), 'sink': 0.2},
    ]
    spec['road'] = loop
    world['bounds'] = (-800.0, -800.0, 4500.0, 1650.0)
    world['seasons']['winter_start'] = (2700.0, 3050.0)
    world['regions'].append({'id': 'snow', 'spec': spec, 'frame': Frame(3450, 880),
                             'season': 'winter', 'road': 'snow', 'rim': True})
    world['roads']['snow'] = loop
    world['roads']['snow_branch'] = branch
    world['routes']['snow'] = {'road': 'snow', 'atmosphere': 'winter_twilight', 'season': 'winter'}
