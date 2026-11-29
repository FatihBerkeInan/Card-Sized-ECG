"""Attach a nominal CR2016 assembly model without changing electrical geometry."""
from pathlib import Path
import math
import os
import re

ROOT = Path(__file__).resolve().parents[1]
MODEL = '${KIPRJMOD}/3dmodels/CR2016_assembly.wrl'
SCALE = 2.54  # KiCad VRML coordinates are in 0.1-inch units.


def mesh(points, faces, color, metallic=False):
    coordinates=',\n'.join(' '.join(f'{v/SCALE:.6f}' for v in p) for p in points)
    indices=',\n'.join(' '.join(map(str, f))+' -1' for f in faces)
    spec='.75 .75 .75' if metallic else '.05 .05 .05'
    return f'''Shape {{ appearance Appearance {{ material Material {{ diffuseColor {color} specularColor {spec} shininess {0.75 if metallic else 0.1} }} }}
geometry IndexedFaceSet {{ solid TRUE convex FALSE coord Coordinate {{ point [{coordinates}] }} coordIndex [{indices}] }} }}\n'''


def disc(radius, bottom, top, color, metallic=False, count=128):
    points=[(radius*math.cos(2*math.pi*i/count),radius*math.sin(2*math.pi*i/count),z) for z in [bottom,top] for i in range(count)]
    faces=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    faces += [tuple(reversed(range(count))),tuple(range(count,2*count))]
    return mesh(points,faces,color,metallic)


def box(x,y,z,width,depth,height,color):
    points=[(x+sx*width/2,y+sy*depth/2,z+sz*height/2) for sx,sy,sz in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    return mesh(points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],color)


def wire(points,color,radius=.12):
    result=''
    for a,b in zip(points[:-1],points[1:]):
        axis=[b[i]-a[i] for i in range(3)];length=math.sqrt(sum(x*x for x in axis));axis=[x/length for x in axis]
        helper=[0,0,1] if abs(axis[2])<.95 else [0,1,0]
        u=[axis[1]*helper[2]-axis[2]*helper[1],axis[2]*helper[0]-axis[0]*helper[2],axis[0]*helper[1]-axis[1]*helper[0]]
        length=math.sqrt(sum(x*x for x in u));u=[x/length for x in u]
        v=[axis[1]*u[2]-axis[2]*u[1],axis[2]*u[0]-axis[0]*u[2],axis[0]*u[1]-axis[1]*u[0]]
        ring=[tuple(center[j]+radius*(math.cos(i*math.pi/6)*u[j]+math.sin(i*math.pi/6)*v[j]) for j in range(3)) for center in [a,b] for i in range(12)]
        faces=[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)]+[tuple(reversed(range(12))),tuple(range(12,24))]
        result+=mesh(ring,faces,color)
    return result


def endpoint(text,start):
    depth=0;quoted=False;escape=False
    for i in range(start,len(text)):
        c=text[i]
        if escape:escape=False;continue
        if c=='\\' and quoted:escape=True;continue
        if c=='"':quoted=not quoted
        if not quoted:
            if c=='(':depth+=1
            elif c==')':
                depth-=1
                if depth==0:return i+1
    raise ValueError('Unbalanced KiCad expression')


def main():
    folder=ROOT/'hardware/3dmodels';folder.mkdir(exist_ok=True)
    # A nominal 20 mm diameter, 1.6 mm thick cell above a thin insulation envelope.
    vrml='#VRML V2.0 utf8\n# Original nominal assembly illustration; not a supplier mechanical model.\n'
    vrml+=disc(10.05,0,.12,'.08 .09 .10')
    vrml+=disc(9.98,.15,1.68,'.64 .67 .70',True)
    vrml+=disc(9.85,1.68,1.75,'.77 .79 .81',True)
    vrml+=disc(9.15,1.751,1.756,'.68 .71 .74',True)
    vrml+=box(0,0,1.768,2.5,.32,.02,'.20 .22 .24')
    vrml+=box(0,0,1.768,.32,2.5,.02,'.20 .22 .24')
    # Illustrative factory-attached lead routing to the two existing battery pads.
    vrml+=wire([(-.5,-8,1.78),(-.5,-10.4,2),(-.5,-11.5,.45),(-.5,-12,.20)],'.55 .035 .025')
    vrml+=wire([(2.5,-9.7,.20),(2.5,-10.8,.45),(2.5,-12,.20)],'.035 .04 .045')
    (folder/'CR2016_assembly.wrl').write_text(vrml,encoding='utf-8')
    board=ROOT/'hardware/ECG_Thumb_Card.kicad_pcb'
    text=board.read_text(encoding='utf-8');original=text
    insertion='\n\t\t(model "'+MODEL+'" (offset (xyz -1 12 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n\t'
    if MODEL not in text:
        for match in re.finditer(r'\(footprint\s+"[^"]+"',text):
            end=endpoint(text,match.start());part=text[match.start():end]
            if '(property "Reference" "J1"' in part:
                text=text[:end-1]+insertion+text[end-1:]
                assert text.replace(insertion,'',1)==original
                board.write_text(text,encoding='utf-8')
                break
        else:raise ValueError('Battery wire-pad footprint J1 was not found')
    models=re.findall(r'\(model "([^"]+)"',text)
    library=Path(os.environ.get('KICAD9_3DMODEL_DIR',r'C:\Program Files\KiCad\9.0\share\kicad\3dmodels'))
    missing=[name for name in models if not Path(name.replace('${KICAD9_3DMODEL_DIR}',str(library)).replace('${KIPRJMOD}',str(board.parent))).exists()]
    assert not missing,missing
    print('All',len(models),'3D model references resolve. Electrical geometry is unchanged.')


if __name__=='__main__':main()
