#!/usr/bin/env python3
"""Generate an isolated S3 mountain-road blockout (GLB + top-down SVG).

No original map files or game settings are changed. Coordinates are metres, Y is up.
The result is concept geometry, not a production Godot route or collision mesh.
"""
import json, math, struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Open, one-way route: village at south, ascending through forest switchbacks to summit.
POINTS = [(-550, 8, 560),(-320, 18, 535),(-70, 29, 485),(120, 40, 390),
          (260, 52, 250),(210, 65, 120),(30, 76, 75),(-200, 88, 120),
          (-380, 100, 40),(-405, 111, -100),(-230, 122, -160),(5, 134, -125),
          (215, 146, -190),(300, 157, -310),(180, 168, -400),(-40, 180, -395),
          (-245, 192, -470),(-300, 203, -590),(-120, 215, -675),(80, 225, -650)]
WIDTH = 10.0

def catmull(a,b,c,d,t):
    return tuple(0.5*((2*b[i])+(-a[i]+c[i])*t+(2*a[i]-5*b[i]+4*c[i]-d[i])*t*t+(-a[i]+3*b[i]-3*c[i]+d[i])*t*t*t) for i in range(3))

def route():
    result=[]
    for i in range(len(POINTS)-1):
        for j in range(16):
            result.append(catmull(POINTS[max(i-1,0)],POINTS[i],POINTS[i+1],POINTS[min(i+2,len(POINTS)-1)],j/16))
    result.append(POINTS[-1])
    return result

def length(p):
    return sum(math.dist(a,b) for a,b in zip(p,p[1:]))

def main():
    p=route(); vertices=[]; indices=[]
    # Road ribbon with width constant in XZ; winding faces up in Godot.
    for i, (x,y,z) in enumerate(p):
        prev=p[max(0,i-1)]; nxt=p[min(len(p)-1,i+1)]
        dx,dz=nxt[0]-prev[0],nxt[2]-prev[2]; n=math.hypot(dx,dz)
        if n < 1e-6: raise ValueError('zero-length tangent')
        ox,oz=-dz/n*WIDTH/2,dx/n*WIDTH/2
        vertices.extend([(x+ox,y,z+oz),(x-ox,y,z-oz)])
    for i in range(len(p)-1):
        k=2*i; indices.extend([k,k+2,k+1,k+1,k+2,k+3])
    pos=b''.join(struct.pack('<3f',*v) for v in vertices)
    idx=b''.join(struct.pack('<I',v) for v in indices)
    blob=pos+idx
    doc={'asset':{'version':'2.0','generator':'Hanami Drift S3 blockout'},'scene':0,'scenes':[{'nodes':[0]}],
         'nodes':[{'name':'S3_Road_Blockout','mesh':0}],
         'meshes':[{'name':'S3_Road_Blockout','primitives':[{'attributes':{'POSITION':0},'indices':1,'material':0}]}],
         'materials':[{'name':'Blockout_Road','pbrMetallicRoughness':{'baseColorFactor':[0.19,0.25,0.3,1], 'metallicFactor':0,'roughnessFactor':1},'doubleSided':True}],
         'buffers':[{'byteLength':len(blob)}],
         'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(pos),'target':34962},
                        {'buffer':0,'byteOffset':len(pos),'byteLength':len(idx),'target':34963}],
         'accessors':[{'bufferView':0,'componentType':5126,'count':len(vertices),'type':'VEC3',
                       'min':[min(v[i] for v in vertices) for i in range(3)],'max':[max(v[i] for v in vertices) for i in range(3)]},
                      {'bufferView':1,'componentType':5125,'count':len(indices),'type':'SCALAR'}]}
    js=json.dumps(doc,separators=(',',':')).encode(); js+=b' '*((-len(js))%4); blob+=b'\0'*((-len(blob))%4)
    out=struct.pack('<4sII',b'glTF',2,12+8+len(js)+8+len(blob))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    (HERE/'s3_road_blockout.glb').write_bytes(out)
    # North/up is negative Z; landmarks are placeholders, not actual placed assets.
    xy=lambda v: (v[0]+650,v[2]+760)
    path=' '.join(('M' if i==0 else 'L')+f'{xy(v)[0]:.1f},{xy(v)[1]:.1f}' for i,v in enumerate(p))
    sx,sy=xy(p[0]); fx,fy=xy(p[-1]); km=length(p)/1000
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1150 1450"><rect width="1150" height="1450" fill="#e1edf2"/><text x="65" y="65" font-family="sans-serif" font-size="32" fill="#23364c">S3 · SNOW MOUNTAIN — ROUTE BLOCKOUT</text><text x="65" y="108" font-family="sans-serif" font-size="19" fill="#445e72">Open one-way stage · {km:.2f} km · {p[-1][1]-p[0][1]:.0f} m climb · 10 m road</text><path d="{path}" fill="none" stroke="#f9fbfd" stroke-width="33" stroke-linecap="round" stroke-linejoin="round"/><path d="{path}" fill="none" stroke="#40536a" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{sx}" cy="{sy}" r="12" fill="#2b9a7f"/><circle cx="{fx}" cy="{fy}" r="12" fill="#d85b4f"/><text x="{sx+20}" y="{sy+7}" font-family="sans-serif" font-size="20">START · village / possible liaison</text><text x="{fx+20}" y="{fy+7}" font-family="sans-serif" font-size="20">FINISH · summit</text><text x="65" y="1400" font-family="sans-serif" font-size="16" fill="#445e72">Concept geometry only — terrain, props, connection and gameplay not yet built.</text></svg>'''
    (HERE/'s3_route_concept.svg').write_text(svg,encoding='utf-8')
    print(f'{len(p)} samples; {km:.3f} km; {len(vertices)} road vertices; GLB {len(out)} bytes')
if __name__=='__main__': main()
