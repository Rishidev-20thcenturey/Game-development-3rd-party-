"""Cook the owner's pinned Ghost mesh into CarVisuals' coordinate system, offline.

This is deliberately *not* a general glTF loader. In this particular export all
meshes share one Blender bind space (even the wheels: their node translations
cancel at rest), with their vertices ~300 units from the local origin. Rebase
on the actual tyre centres rather than rotating those offsets on the phone.
Keep the split, normals, UV seams, material slots, images and source credits.
"""
import hashlib
import json
import math
import struct
from collections import defaultdict

SOURCE_HASH = 'd3b5e32aee87494b18032e30c4b43c33ca1a88bcc98a42c5d87f94ca1fa5e5b1'
CORNERS = ('FL', 'FR', 'RL', 'RR')
# Pinned scripts/vehicle/car.gd: axle Z, half track, wheel height/radius and width (m).
FRONT, REAR, HALF_TRACK, RADIUS, WIDTH = -1.27, 1.28, 0.78, 0.33, 0.24


def fit(source):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_HASH:
        raise ValueError('Expected the original Ghost GLB from a30e73b; recheck the mesh layout before adapting another export')
    n = struct.unpack_from('<I', data, 12)[0]
    src = json.loads(data[20:20+n])
    binary = memoryview(data)[28+n:]
    nodes = {node['name']: node for node in src['nodes']}

    def view(i):
        v = src['bufferViews'][i]
        start = v.get('byteOffset', 0)
        return binary[start:start+v['byteLength']]

    def read(i, fmt):
        # All input accessors in this file are tightly packed, with u16 indices.
        return struct.iter_unpack(fmt, view(src['accessors'][i]['bufferView']))

    def primitives(node):
        return src['meshes'][node['mesh']]['primitives']

    def tyre_bounds(corner):
        attrs = primitives(nodes[corner+' tyre'])[0]['attributes']
        a = src['accessors'][attrs['POSITION']]
        return [(lo+hi)/2 for lo, hi in zip(a['min'], a['max'])], [hi-lo for lo, hi in zip(a['min'], a['max'])]

    bounds = {c: tyre_bounds(c) for c in CORNERS}
    front_y = bounds['FL'][0][1]
    rear_y = bounds['RL'][0][1]
    # In this raw vertex space the nose is +Y, up is -Z and left is +X.
    # Use the midline of the two rear tyres; scale the arches to the stock
    # track and set wheelbase independently. Leave bump clearance at rest.
    mid = (bounds['RL'][0][0] + bounds['RR'][0][0]) / 2
    length_scale = (REAR - FRONT) / (front_y - rear_y)
    body_scale = (HALF_TRACK / (bounds['RL'][0][0] - mid), length_scale, 0.22)
    scene = src['scenes'][0]
    doc = {k: src[k] for k in ('asset', 'extensionsUsed', 'materials', 'samplers', 'textures')}
    root = {'name': 'GhostFit', 'children': [], 'extras': src['nodes'][scene['nodes'][0]]['extras']}
    doc.update(scene=0, scenes=[dict(scene, nodes=[0])], nodes=[root], meshes=[],
               accessors=[], bufferViews=[], images=[])
    blob = bytearray()

    def append_view(payload):
        i = len(doc['bufferViews'])
        doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(payload)})
        blob.extend(payload)
        blob.extend(b'\0' * (-len(blob) % 4))
        return i

    # Three image records are the exact same atlas. Reuse one image on import.
    images = {}
    for texture in doc['textures']:
        image = src['images'][texture['source']]
        payload = view(image['bufferView'])
        if payload not in images:
            images[payload] = len(images)
            doc['images'].append(dict(image, bufferView=append_view(payload)))
        texture['source'] = images[payload]

    def add_node(parent, name, **attributes):
        item = dict(name=name, **attributes)
        parent.setdefault('children', []).append(len(doc['nodes']))
        doc['nodes'].append(item)
        return item

    def accessor(values, fmt, kind, component=5126, **limits):
        pack = struct.Struct(fmt).pack
        payload = b''.join(pack(*row) for row in values)
        buffer_view = append_view(payload)
        # ELEMENT_ARRAY_BUFFER for indices, ARRAY_BUFFER for vertex data.
        doc['bufferViews'][buffer_view]['target'] = 34963 if kind == 'SCALAR' else 34962
        doc['accessors'].append(dict(bufferView=buffer_view, componentType=component,
                                     count=len(values), type=kind, **limits))
        return len(doc['accessors']) - 1

    def add_mesh(parent, name, parts, origin, scale, z_offset=0.0):
        material = parts[0]['material']
        textured = 'baseColorTexture' in doc['materials'][material].get('pbrMetallicRoughness', {})
        vertices, indices = {}, []
        # Weld exact duplicates only: no decimation, no smoothing across panel seams.
        for part in parts:
            attrs = part['attributes']
            rows = zip(read(attrs['POSITION'], '<3f'), read(attrs['NORMAL'], '<3f'), read(attrs['TEXCOORD_0'], '<2f'))
            mapping = [vertices.setdefault((p, n, uv if textured else None), len(vertices)) for p, n, uv in rows]
            indices.extend((mapping[i],) for i, in read(part['indices'], '<H'))
        sx, sy, sz = scale
        ox, oy, oz = origin
        points, normals, uvs = [], [], []
        for (x, y, z), (nx, ny, nz), uv in vertices:
            points.append(((ox-x)*sx, (oz-z)*sz, (oy-y)*sy+z_offset))
            # Inverse transpose for the slightly different axis scales.
            normal = (-nx/sx, -nz/sz, -ny/sy)
            d = math.hypot(*normal)
            normals.append(tuple(v/d for v in normal))
            if textured:
                uvs.append(uv)
        attrs = {'POSITION': accessor(points, '<3f', 'VEC3', min=list(map(min, zip(*points))),
                                      max=list(map(max, zip(*points)))),
                 'NORMAL': accessor(normals, '<3f', 'VEC3')}
        if textured:
            attrs['TEXCOORD_0'] = accessor(uvs, '<2f', 'VEC2')
        index = accessor(indices, '<H', 'SCALAR', 5123) if len(vertices) < 65536 else accessor(indices, '<I', 'SCALAR', 5125)
        add_node(parent, name, mesh=len(doc['meshes']))
        doc['meshes'].append({'name': name, 'primitives': [dict(attributes=attrs, indices=index, material=material)]})

    body = add_node(root, 'Body')
    # One draw surface per stationary material, not one per Blender object.
    groups = defaultdict(list)
    for i in nodes['BodyParts_1']['children']:
        for part in primitives(src['nodes'][i]):
            groups[part['material']].append(part)
    for material, parts in groups.items():
        add_mesh(body, 'Panel_' + doc['materials'][material]['name'], parts,
                 (mid, front_y, 0.0), body_scale, FRONT)
    for corner in CORNERS:
        centre, size = bounds[corner]
        scale = (WIDTH/size[0], 2*RADIUS/size[1], 2*RADIUS/size[2])
        axle = FRONT if corner[0] == 'F' else REAR
        pivot = [-HALF_TRACK if corner[1] == 'L' else HALF_TRACK, RADIUS, axle]
        wheel = add_node(root, 'Wheel_'+corner, translation=pivot)
        for part in ('rim', 'tyre'):
            add_mesh(wheel, part.title()+'_'+corner, primitives(nodes[corner+' '+part]), centre, scale)
        # CarVisuals steers and suspends these separately; the caliper must not spin.
        brake = add_node(root, 'Caliper_'+corner, translation=pivot)
        add_mesh(brake, 'Brake_'+corner, primitives(nodes[corner+' caliper']), centre, scale)

    doc['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
    js += b' ' * (-len(js) % 4)
    header = struct.pack('<4sIII4s', b'glTF', 2, 28+len(js)+len(blob), len(js), b'JSON')
    return header + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob
