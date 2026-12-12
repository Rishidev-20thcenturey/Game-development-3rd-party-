import json
import math
import struct
import unittest
import blockout

class BlockoutTests(unittest.TestCase):
    def test_route(self):
        p = blockout.route()
        self.assertEqual(p[0], blockout.POINTS[0])
        self.assertEqual(p[-1], blockout.POINTS[-1])
        self.assertTrue(3000 < blockout.length(p) < 5000)
        self.assertTrue(all(math.hypot(b[0]-a[0], b[2]-a[2]) > 0.01 for a,b in zip(p,p[1:])))
        self.assertLess(max(abs(b[1]-a[1])/math.hypot(b[0]-a[0],b[2]-a[2]) for a,b in zip(p,p[1:])), 0.12)
        def cross(a,b,c):
            return (b[0]-a[0])*(c[2]-a[2])-(b[2]-a[2])*(c[0]-a[0])
        for i, (a,b) in enumerate(zip(p,p[1:])):
            for j in range(i+2,len(p)-1):
                c,d=p[j:j+2]
                self.assertFalse(cross(a,b,c)*cross(a,b,d)<0 and cross(c,d,a)*cross(c,d,b)<0, (i,j))

    def test_runtime_route_matches_generator(self):
        data=json.loads((blockout.HERE/'route.json').read_text())
        self.assertEqual([tuple(p) for p in data['points']], blockout.route())
        self.assertEqual(data['width'], blockout.WIDTH)

    def test_owner_assets(self):
        for name in ('mountain_house','pine_broad','pine_tall','snowman','stone_lantern','wooden_signboard'):
            data=(blockout.HERE/'assets'/f'{name}.glb').read_bytes()
            magic,version,size=struct.unpack_from('<4sII',data)
            self.assertEqual((magic,version,size),(b'glTF',2,len(data)), name)
        data=(blockout.HERE/'assets'/'stone_lantern.glb').read_bytes()
        n=struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:20+n])
        self.assertIn('Lantern | warm light opening',[m.get('name') for m in doc['materials']])

    def test_glb(self):
        data=(blockout.HERE/'s3_road_blockout.glb').read_bytes()
        magic,version,size=struct.unpack_from('<4sII',data)
        self.assertEqual((magic,version,size),(b'glTF',2,len(data)))
        n,kind=struct.unpack_from('<I4s',data,12)
        self.assertEqual(kind,b'JSON')
        doc=json.loads(data[20:20+n])
        self.assertEqual(doc['accessors'][0]['count'],len(blockout.route())*2)
        self.assertEqual(doc['accessors'][1]['count'],(len(blockout.route())-1)*6)
        bn,bkind=struct.unpack_from('<I4s',data,20+n)
        self.assertEqual(bkind,b'BIN\0')
        self.assertEqual(28+n+bn,len(data))

if __name__=='__main__': unittest.main()
