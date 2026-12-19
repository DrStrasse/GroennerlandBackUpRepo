"""GR-07. Centimetres; +Z up, -Y forward. Each part belongs to one joint."""
import numpy as np
import helmet
from math import pi, sin, cos
from collections import defaultdict

charts = []
bones = {}
parts = defaultdict(list)
hulls = {}
paint, iron, gasket, steel, bronze, glass, amber = range(7)

def joint(name, parent, position, hull=None):
    global current
    assert name not in bones and (parent is None or parent in bones)
    current=name
    bones[name]=(parent,np.array(position,float))
    if hull: hulls[name]=hull

def add(mat, rings, smooth=False):
    # Ring seams have separate UVs. Cap fans share the same surface boundary.
    p=np.array(rings); m,n,_=p.shape
    if mat==paint:
        p=np.roll(p,n//2,axis=1)
    center=p.mean(1)
    length=np.linalg.norm(np.diff(center,axis=0),axis=1).sum()
    circumference=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).sum(1).max()
    u0,v0=np.mod(center.mean(0)[[0,2]]*[.039,.013]+len(parts[current])*.137,1)
    width=min(.96,circumference/110); height=min(.96,length/85)
    def uv(x,y):
        if mat==paint:return (.01+u0*(.96-width)+x*width,.01+v0*(.96-height)+y*height)
        return (.03+.94*x,.04+.92*y)
    faces=[]
    def tri(ids,coords,side=False):
        ps=np.array([p[r,k%n] for r,k in ids]); norm=np.cross(ps[1]-ps[0],ps[2]-ps[0]); mag=np.linalg.norm(norm)
        assert mag>1e-8,(current,ps)
        normals=np.tile(norm/mag,(3,1))
        if smooth and side:
            for t,(r,k) in enumerate(ids):
                v=p[r,k%n]-center[r]; v/=np.linalg.norm(v)
                if smooth=='chamfer':
                    axis=(center[-1]-center[0])/length
                    v+=axis*(-.41 if r==0 else .41 if r==m-1 else 0)
                    v/=np.linalg.norm(v)
                normals[t]=v
        # Coplanar fan triangles share vertices even after a rigid rotation.
        faces.append((ps,np.round(normals,7),np.array(coords)))
    levels=np.r_[0,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]/length
    for r in range(m-1):
        for k in range(n):
            ids=[(r,k),(r,k+1),(r+1,k+1),(r+1,k)]
            tx=[uv(j/n,levels[i]) for i,j in ids]
            tri(ids[:3],tx[:3],True);tri([ids[i] for i in (0,2,3)],[tx[i] for i in (0,2,3)],True)
    for r in (0,m-1):
        for k in range(1,n-1):
            ks=(0,k+1,k) if r==0 else (0,k,k+1)
            tri([(r,j) for j in ks],[uv(.5+.48*cos(2*pi*j/n),.5+.48*sin(2*pi*j/n)) for j in ks])
    if mat==paint:
        # Circumference by mean edge arc; caps projected in the XY plane.
        perimeter=np.r_[0,np.cumsum(np.linalg.norm(p-np.roll(p,-1,axis=1),axis=2).mean(0))]
        side_count=2*n*(m-1)
        for i,(_,_,uvs) in enumerate(faces[:side_count]):
            row,k=divmod(i//2,n)
            corners=[(row,k),(row,k+1),(row+1,k+1),(row+1,k)]
            for j,c in enumerate((0,1,2) if i%2==0 else (0,2,3)):
                r,col=corners[c];uvs[j]=[perimeter[col],levels[r]*length]
        for pos,_,uvs in faces[side_count:]:uvs[:]=pos[:,:2]
        charts.extend([faces[:side_count],faces[side_count:side_count+n-2],faces[side_count+n-2:]])
    parts[current].append((mat,faces))

def shell(mat,x,y,profile,n=10,phase=.5,round=False):
    # rows are z, halfwidth, halfdepth, optional x and y offsets
    angles=(np.arange(n)+phase)*2*pi/n-pi/2
    rings=[]
    for z,a,b,*offset in profile:
        dx,dy=offset or (0,0)
        rings.append([(x+dx+a*sin(t+pi/2),y+dy-b*cos(t+pi/2),z) for t in angles])
    add(mat,rings,round)

def tube(mat,a,b,r,n=12,end=None):
    a,b=map(lambda v:np.asarray(v,float),(a,b));w=b-a;w/=np.linalg.norm(w)
    u=np.cross(w,[0,0,1] if abs(w[2])<.9 else [0,1,0]);u/=np.linalg.norm(u);v=np.cross(w,u)
    circle=np.array([u*cos(t)+v*sin(t) for t in np.arange(n)*2*pi/n]);add(mat,[a+r*circle,b+(end or r)*circle],end is None and n>=6)

def box(mat,x,y,z,w,d,h,cut=.16):
    a,b=w/2,d/2;k=min(a,b)*cut
    ring=np.array([[-a+k,-b],[a-k,-b],[a,-b+k],[a,b-k],[a-k,b],[-a+k,b],[-a,b-k],[-a,-b+k]])
    e=min(.45,h*.15,a*.25,b*.25)
    levels=[(-h/2,.92),(-h/2+e,1),(h/2-e,1),(h/2,.92)]
    if mat!=paint and (h<=4 or d<=8):
        levels=[(-h/2,1),(h/2,1)]
    add(mat,[[(x+i*s,y+j*s,z+t) for i,j in ring] for t,s in levels])

def bolt(x,y,z,r=.7):
    for mat,dy,rad in [(iron,0,r),(steel,-.26,.73*r),(gasket,-.42,.37*r)]:tube(mat,(x,y+dy+(.56 if mat==iron else .1),z),(x,y+dy-.28,z),rad,6)

def hub(x,y,z,r,s):
    for mat,d,k in [(gasket,1,1),(iron,1.08,.87),(steel,1.14,.75),(iron,1.2,.64),(bronze,1.24,.44),(gasket,1.27,.32),(steel,1.3,.18)]:
        tube(mat,(x+s*(d-.16)*r,y,z),(x+s*d*r,y,z),r*k,16 if k>.4 else 8)

def ribs(x,y,z,r,step,count):
    for i in range(count):tube(gasket,(x,y,z+i*step),(x,y,z+i*step+step*.73),r,16)

# R03 hard surface construction. Sections are centred on the actual joint axes.
def form(mat, rows, n=12, power=.77, slope=0):
    rings=[]
    for z,x,y,w,d,*tilt in rows:
        ring=[]
        for i in range(n):
            a=(i+.5)*2*pi/n
            u,v=[np.sign(q)*abs(q)**power for q in (sin(a),-cos(a))]
            ring.append((x+w*u,y+d*v,z+slope*v+(tilt[0] if tilt else 0)*u))
        rings.append(ring)
    add(mat,rings,mat in (iron,gasket))


def shaft(mat,a,b,r,n=10):
    # Two short bevels keep the cylinder end from reading as a flat sticker.
    a,b=np.array(a,float),np.array(b,float);w=b-a;length=np.linalg.norm(w);w/=length
    u=np.cross(w,[0,0,1] if abs(w[2])<.9 else [0,1,0]);u/=np.linalg.norm(u);v=np.cross(w,u)
    circle=np.array([u*cos(t)+v*sin(t) for t in np.arange(n)*2*pi/n]);e=min(length*.26,.32,r*.18)
    add(mat,[a+(r-e)*circle,a+w*e+r*circle,b-w*e+r*circle,b+(r-e)*circle],smooth='chamfer')


def pivot(x,y,z,r,s):
    # Steel axle, two flanges and a dished outer inspection cap.
    def disc(mat,l,h,rad,n):
        tube(mat,(x+s*r*l,y,z),(x+s*r*h,y,z),r*rad,n)
    disc(iron,-.95,.95,.91,16)
    for a in (-.88,.62):
        disc(gasket,a-.09,a+.31,1.04,14);disc(steel,a,a+.21,1.06,16)
    disc(steel,.9,1.02,.85,18);disc(iron,1.02,1.07,.76,18)
    disc(bronze,1.07,1.11,.55,16);disc(gasket,1.11,1.12,.48,14)
    disc(steel,1.12,1.14,.42,12);disc(iron,1.14,1.16,.22,8)
    for t in np.arange(6)*pi/3:
        p=(x+s*r*1.07,y+r*.655*cos(t),z+r*.655*sin(t))
        tube(gasket,p,(p[0]+s*.14,*p[1:]),r*.062,6)


def conduit(points,r=1.15):
    for a,b in zip(points,points[1:]):tube(bronze,a,b,r,8)
    for a,b in [(points[0],points[1]),(points[-1],points[-2])]:
        tube(steel,a,.5*(np.array(a)+b),r*1.48,8)


def stack(a,b,r,count):
    a=np.array(a);step=(np.array(b)-a)/count
    tube(gasket,a,b,r*.84,8)
    for i in range(count):tube(iron if i==0 else gasket,a+step*i,a+step*(i+.68),r,8)


joint('pelvis',None,(0,0,110),((0,0,112),(33,22,16)))
form(iron,[(99,0,0,10,9),(106,0,0,17,12),(116,0,0,17,12),(120,0,0,13,10)])
# Tapered pelvic shield; exposed hips instead of a square belt buckle.
form(paint,[(97,0,-10,4,4),(99,0,-11,5,5),(111,0,-11,11,6),(118,0,-10,13,5),(119,0,-10,12,4)],8,.83)
for s in (-1,1):
    pivot(13*s,0,110,7.5,s)
    form(paint,[(111,s*12,-9,4,4,2*s),(117,s*14,-8,6,5,3*s),(121,s*14,-7,5,4,3*s)],8)
    bolt(s*13,-13,117,.8)
    form(paint,[(102,s*24,1,1.7,8),(106,s*24,1,2,10),(117,s*21,0,2.5,8),(119,s*20,0,2,7)],8)
    tube(steel,(s*15,0,115),(s*22,0,116),2,8)
    box(iron,s*7,10,111,13,5,14,.6)
joint('lumbar','pelvis',(0,0,120),((0,0,132),(23,18,21)))
stack((0,0,119.8),(0,0,149),11.8,10)
for i in range(4):
    z=119+i*5.9;a=9+i*1.1
    form(paint,[(z,0,-6,a-1,7),(z+.55,0,-6,a,7.8),(z+5.15,0,-6,a+1,8.3),(z+5.65,0,-6,a+.6,8)],10,.75,-.85)
    box(iron,0,11,z+2,9,4,4)
    for s in (-1,1):
        bolt(s*(a*.82),-11.9,z+3.4,.55)
        tube(steel,(s*(a-.6),-7,z+3),(s*(a+1.2),-7,z+3),1.46,8)
for s in (-1,1):
    for y in [-1,5]:
        tube(steel,(s*12,y,116),(s*17,y,147),1.45);shaft(iron,(s*13.7,y,126),(s*17,y,147),2.35)
    conduit([(s*13,-4,121.35),(s*17,-5,125),(s*17.4,-5,138),(s*20,-4,146)])
    pivot(s*12,0,126,4.8,s)
joint('thorax','lumbar',(0,0,143),((0,0,163),(46,29,37)))
form(iron,[(141,0,0,15,11),(150,0,0,21,14),(170,0,0,24,15),(181,0,0,17,12)])
# Keel and upper cuirass. A sharp fold below the sternum rather than a barrel.
for sections in [[(141,14,-14,1),(142,15,-15,1),(150,19,-18,1),(151,18,-17.5,1)],
                 [(150.6,18,-17,1),(151.4,20,-18,1),(160,23.5,-22,1),(177,22.8,-18,0),(182,18.5,-15,-1),(183,15,-14,-1)]]:
    rings=[]
    for z,w,y,dip in sections:
        rings.append([(a*w,y+b,z+abs(a)*dip) for a,b in [(0,0),(.7,1.65),(.96,5),(1,11),(.76,16),(-.76,16),(-1,11),(-.96,5),(-.7,1.65)]])
    add(paint,rings)
for s in (-1,1):
    for i in range(3):
        x=s*(18+i*1.9);z=148+6*i
        shaft(iron,(s*11,-4,z+1),(x,-4,z+1),4.4)
        tube(steel,(x,-4,z+1),(x+s*1.2,-4,z+1),3.1,10)
        tube(gasket,(x+s*1.2,-4,z+1),(x+s*1.44,-4,z+1),1.85,8)
    # Raised flank plates frame the two exposed service bearings under the arm.
    form(paint,[(145,16*s,-7,3,4,-s),(151,19*s,-9,4.3,5,-s),
                (159,21*s,-8.5,4.32,6,2*s),(166,21*s,-7.6,3.48,5.6,2*s)],8)
    for x,y,z in [(19.5,-13.34,151),(21.7,-13.97,157.1)]:
        for mat,r,dy in [(gasket,2.72,0),(iron,2.31,.42),(steel,1.84,.7),(iron,1.46,.85),(gasket,.85,1.05)]:
            tube(mat,(s*x,y+1,z),(s*(x+dy*.32),y-dy,z),r,12)
    conduit([(s*18,1,148),(s*25,1,153),(s*26,0,164),(s*23,0,171)],1.4)
    for z,y,x in [(152,-16.7,14),(160,-19.85,16),(177,-16.6,15)]:bolt(s*x,y,z,.69)
    # The chest carries the inner race, the upper arm the outboard half.
    # An exposed steel flange and a short clevis bridge the two plates.
    for mat,a,b,r in [(gasket,18,33,8.85),(bronze,22,23.6,9.85),
                      (steel,23.5,26.8,10.1),(iron,26.8,29.4,9.65),
                      (gasket,25.6,26.2,10.26)]:
        tube(mat,(s*a,0,172),(s*b,0,172),r,16)
    shaft(iron,(s*12,0,182),(s*26,0,179),2.7,10)
    conduit([(s*19,-3,179),(s*22,-2,184),(s*26,0,184),(s*32,1,176)],1.65)
    shaft(iron,(s*21,-4,181),(s*27,-3,187),2.22,10)
    tube(steel,(s*26.7,-3,186.7),(s*28,-3,187.2),1.89,10)
    tube(iron,(s*29.25,-9,187.2),(s*29.25,4,187.2),2.66,12)
    tube(steel,(s*29.25,-8.9,187.2),(s*29.25,-9.5,187.2),1.66,10)
    tube(gasket,(s*29.25,-9.45,187.2),(s*29.25,-9.8,187.2),.87,6)
    box(paint,s*14,2,181,10,12,5,.65)
    # Access port and diagonal brace under each shoulder bearing.
    form(iron,[(148,18*s,1,4,7),(155,21*s,1,5.8,10),(165,21*s,1,5.8,10),
               (172,20*s,1,4,8)],10)
    for z in (155,164):
        for mat,x,r in [(gasket,26,4.48),(steel,26.48,3.84),(iron,26.9,3.41),(bronze,27.16,2.23),(gasket,27.3,1.49)]:
            tube(mat,((x-.8)*s,-3,z),(x*s,-3,z),r,10)
    shaft(iron,(s*18,-8,147),(s*24,-11,165),1.34,8)
    # Dorsal battery pair: taper the lower corner below the arm.
    box(iron,s*10,14,163,19,8,33)
    form(paint,[(147,s*10,16,6,3),(154,s*10,18,8,5.5),
                (176,s*10,18,8,5.5),(178,s*10,17,7,5)],8,.58)
    for z in [154,172,177]:box(iron,s*10,18,z,16.8,12,2)
    for z in range(156,168,2):box(gasket,s*10,23.5,z,10,1,1)
    box(steel,s*10,24,170,6,1,3);box(amber,s*10,24.5,170,4,.5,.6)
    conduit([(s*11,20,177),(s*11,16,183),(s*14,7,182)],2)
    conduit([(s*22,2,176),(s*25,11,165),(s*17,17,154)],1.4)
for z in range(146,180,4):box(steel,0,18,z,4,4,2.5)
for z in [166,169]:
    y=-22+(z-160)*4/17+1.36
    box(iron,12,y,z,2.64,1,3);box(amber,12,y-.6,z,1.14,.64,.91)
joint('neck','thorax',(0,0,176))
# Continuous neck bellows, with tapered steps into the head socket. The
# original buried tubes are replaced by the external drives in final space.
neck_steps=[(174,8.6),(176.9,8.6)]
for j in range(6):
    z=177+1.75*j
    neck_steps.extend([(z,9),(z+1.13,9),(z+1.32,8.52),(z+1.57,8.52)])
neck_steps.extend([(188.1,8.18),(190.6,7.73),(192.7,6.95)])
add(gasket,[[(r*sin(t),-r*cos(t),z) for t in np.arange(16)*pi/8]
            for z,r in neck_steps],True)
joint('head','neck',(0,0,186),((0,-.6,199),(26,32,31)))
for s,side in [(-1,'R'),(1,'L')]:
    arm=side+'_arm';elbow=side+'_elbow';hand=side+'_hand'
    joint(arm,'thorax',(s*33,0,172),((s*36,0,156),(16,17,31)))
    tube(iron,(s*28,0,172),(s*41,0,172),9.65,16)
    stack((s*40,0,143),(s*33,0,170),9.22,8)
    # Asymmetric pauldron, rising inboard to clear the shoulder trunnion.
    def shoulder(profile,mat):
        rings=[]
        for z,x,w,d,rake in profile:
            # Scoop the inboard edge so it clears the rotating race and
            # leaves the cross-pin visible through the saddle.
            rings.append([(s*x+w*sin(t)+s*min(3.05,.36*w)*max(0,-s*sin(t))**2,
                           -d*cos(t),z-rake*s*sin(t)+1.45*cos(2*t))
                          for t in np.arange(20)*pi/10])
        add(mat,rings)
    # Deep skirt over the biceps, with a separate lower band and a rounded
    # upper shell. The cam rises to an inboard knuckle, not a pointed cap.
    shoulder([(157.3,40.6,11.65,14.45,2.9),(158.2,40.6,12.1,14.97,2.9),
              (165.1,40.1,12.73,15.93,3.25)],paint)
    shoulder([(164.75,40.1,12.6,15.79,3.25),(166,40,12.68,15.93,3.25)],iron)
    shoulder([(165.8,40,12.86,16.11,3.25),(172,39.1,12.7,15.83,3.1),
              (177.5,38.1,11.83,14.73,2.65),(182.3,36.6,9.94,12.43,2.1),
              (185,35.6,7.3,9.5,1.2),(186.5,35,4.1,5.96,.65)],paint)
    for x,y,z in [(40,-15.96,169),(42,-15.34,162),(37,-14.71,178)]:bolt(s*x,y,z,.68)
    shoulder([(156.65,40.65,11.49,14.27,2.9),(157.8,40.6,11.82,14.63,2.9)],iron)
    # Upper yoke follows the arm; the pivot pin itself stays on the chest.
    shaft(iron,(s*30,-3,181),(s*34,-6,179),3.41,10)
    shaft(iron,(s*30.8,-4,186.5),(s*34.7,-5,182.1),2.18,10)
    for y in [-4,4]:shaft(bronze,(s*44,y,145),(s*43,y,159),1.15)
    form(paint,[(136,41*s,0,7.66,8.8,-s),(137.4,41*s,0,8.54,9.62,-s),
                (147,39*s,-.4,9.52,10.59,-s),(151,38*s,0,9.12,10.17,-s),
                (152,38*s,0,8.74,9.83,-s)],12,.8)
    shaft(iron,(s*41,0,130),(s*41,0,144),5.8)
    # Outboard split sleeve locks the paired upper-arm piston rods.
    form(iron,[(138.5,s*48.1,0,1.32,4.93),(140,s*48.15,0,1.84,5.35),
               (147.5,s*47.85,0,1.91,5.44),(149.4,s*47.42,0,1.46,5.07)],8,.69)
    for z in (141.2,146.7):
        tube(steel,(s*49.3,-4.36,z),(s*49.3,4.36,z),.51,8)
    for z in (139,147):bolt(s*42,-10.08,z,.58)
    joint(elbow,arm,(s*42,-1,130),((s*44,-3,116),(14,15,29)))
    pivot(s*42,-1,130,7.1,s)
    # Both faces of the elbow are visible in the reference stance.
    for mat,r,a,b in [(iron,5.69,6.51,7.11),(steel,4.18,7.05,7.43),
                      (bronze,3.34,7.4,7.59),(gasket,2.61,7.55,7.72)]:
        tube(mat,(s*(42-a),-1,130),(s*(42-b),-1,130),r,12)
    tube(iron,(s*42,-1,130),(s*46,-6,99),6.2)
    form(paint,[(102,s*46,-7,6.85,7.4),(112,s*45,-6,8.63,8.91),(118,s*44,-5,9.31,9.72),
                (123,s*43,-4,8.42,9.21),(126,s*43,-4,7.64,8.3)],10,.81)
    # Stepped cuff retaining the twin actuators under the elbow.
    form(iron,[(124,s*43,-4,7.96,8.65),(126.7,s*43,-4,7.39,8.09)],10,.81)
    # Staggered vambrace over the extensor rail; leave the inside clear.
    form(paint,[(105,s*51,-7,1.68,4.08),(109,s*52,-6,2.5,5.84),
                (117,s*52,-4,2.54,6.1),(121,s*50,-3,2.02,4.68)],8,.76)
    for y in (-5,3):
        shaft(steel,(s*51,y-2,102),(s*50,y-1,121),1.15)
        shaft(iron,(s*51,y-2,108),(s*50,y-1,118),1.87)
    # Split rim at the wrist. The upper cuff follows the forearm, not the hand.
    form(gasket,[(102,s*46,-6.44,7.03,8.19),(103.16,s*46,-6.44,7.11,8.24)],10)
    for y in (-7,-2):
        tube(steel,(s*53.6,y,114),(s*54.77,y,114),.96,8)
        tube(gasket,(s*54.68,y,114),(s*54.93,y,114),.55,6)
    # Groove and latch on the radial side of the gauntlet.
    shaft(iron,(s*51.8,-10.41,107),(s*52.47,-9.06,118),.89,8)
    tube(steel,(s*51.88,-10.3,108),(s*52.01,-10.18,110),1.09,8)
    for z in [106,120]:bolt(s*46,-14.15,z,.65)
    form(iron,[(98,s*46,-6,6.1,7),(102,s*46,-6,6.7,7.5)])
    form(paint,[(99,s*46,-6,6.8,7.8),(102,s*46,-6,7,8)])
    form(steel,[(98.37,s*46,-6,6.82,7.77),(99.26,s*46,-6,6.89,7.92)],10)
    for r,offset,mat in [(2.42,6.41,iron),(1.49,7.03,steel),(.93,7.3,gasket)]:
        tube(mat,(s*(46+offset-.97),-6,100.6),(s*(46+offset),-6,100.6),r,10)
    joint(hand,elbow,(s*46,-6,98),((s*46,-6,92),(9,13,12)))
    stack((s*46,-6,94),(s*46,-6,99),5.35,3)
    form(iron,[(86,s*46,-6,4,7),(92,s*46,-6,4.2,7.3),(96,s*46,-6,3.6,5.9)],10)
    form(paint,[(86,s*49,-6,2.1,7),(93,s*49,-6,2.4,7),(96,s*49,-6,1.7,5.4)],8)
    for j in (-1,0,1):
        tube(gasket,(s*51.12,-6+j*3.25,87),(s*51.32,-6+j*3.25,92.7),.47,6)
    for j in range(4):
        tube(iron,(s*48.45,-10.8+j*3.25,86.75),(s*50.52,-10.8+j*3.25,86.75),1.39,8)
        tube(steel,(s*50.39,-10.8+j*3.25,86.75),(s*50.76,-10.8+j*3.25,86.75),.78,8)
    for j in range(5):
        parent=hand;start=np.array([s*46,-10.8+j*3.25,87.]) if j<4 else np.array([s*45,-12,94])
        for k in range(3):
            finger=f'{side}_digit{j}_{k}';joint(finger,parent,start);parent=finger
            step=[(-.22,-4.32),(-1.72,-3.26),(-2.66,-1.39)][k]
            end=start+np.array([s*step[0],0,step[1]])*[1,1,1.0-j*.045] if j<4 else start+[-s*2,-2+k,-3.2]
            tube(iron,start+[0,-1.55,0],start+[0,1.55,0],1.5,6)
            # Chamfered digit housings, flexible joints, capped distal phalanges.
            axis=end-start
            shaft(iron,start+.08*axis,end,1.38-.09*k,6)
            tube(gasket,start,start+.29*axis,1.44-.09*k,6)
            tube(steel,start+.3*axis,start+.445*axis,1.445-.09*k,6)
            if k==2:tube(steel,end-.06*axis,end+.18*axis,1.16,8,.78)
            start=end
    hip=side+'_hip';knee=side+'_knee';foot=side+'_foot'
    joint(hip,'pelvis',(s*13,0,108),((s*15,0,85),(19,20,44)))
    stack((s*17,-1,61),(s*13,0,104.85),9.55,11)
    # Shallow oblique rim under the hip casting, with room for the bellows.
    form(iron,[(97,s*14,0,11.48,11.81,3*s),(100,s*14,0,10.72,11.35,3*s)],10,.85)
    # High-cut thighs leave a clear gap around the pelvis and the knee wheel.
    form(paint,[(64.65,s*17,-1,9.8,10.6,-3*s),(68,s*17,-1,11.34,12.25,-2.8*s),
                (85,s*15,0,13.43,13.57),(96,s*14,0,12.2,12.2,3*s),(100,s*14,0,10,10.4,3*s)],12,.86)
    form(iron,[(69,s*26,0,1,5),(75,s*26,0,2.7,8),(98,s*24,0,2.4,8)],8)
    form(paint,[(71,s*27,0,1,4),(78,s*28,0,1.5,6),(96,s*26,0,1.8,7),(98,s*25,0,1,6)],8)
    # Recessed rail along the outside of the thigh and its exposed return.
    tube(steel,(s*28,-6,77),(s*26,-6,97),.84,8)
    tube(iron,(s*27.58,-6,81),(s*26.8,-6,90),1.33,8)
    for z in (72,92):bolt(s*20,-12.39 if z==72 else -11.65,z,.64)
    for z in (63.15,64.35,65.55):
        form(gasket,[(z,s*17,-1,9.75,10.7,-2*s),(z+.68,s*17,-1,9.8,10.9,-2*s)],12,.86)
    joint(knee,hip,(s*17,-1,56),((s*18,1,37),(17,18,40)))
    # Compensate for the shin length change: keep bearing faces round.
    start=len(parts[knee])
    pivot(s*17,-1,56,8.94,s)
    for mat,offset,r in [(steel,8.6,6.8),(iron,9,5.7),(bronze,9.35,4.6),(gasket,9.56,4),(iron,9.85,2.8)]:
        tube(mat,(s*(17-offset+.6),-1,56),(s*(17-offset),-1,56),r,16)
    for _,faces in parts[knee][start:]:
        for vertices,normals,_ in faces:
            vertices[:,2]=56+(vertices[:,2]-56)*1.21*42/61
            normals[:,2]*=61/(42*1.21)

    tube(iron,(s*17,-1,56),(s*19,2,14),6.9,16)
    for j in [-1,1]:
        shaft(steel,(s*18+6*j,7,16),(s*17+7*j,9,44),1.4)
        shaft(iron,(s*18+6*j,7,30),(s*17+7*j,9,44),2.13)
    # Rear calf tapers towards the ankle. Separate folded greave in front;
    # its outer edge sweeps up to the lateral cylinder, not a full cylinder.
    form(paint,[(17,19*s,1,7.22,8.36),(19,19*s,1,7.95,9.16),
                (27,19*s,1,7.79,9.31),(35,18*s,1,10.54,12.27),
                (43,17*s,0,11.24,12.65),(48.2,17*s,0,9.52,11.04)],10,.83)
    def greave(z,x,y,w,tilt):
        return [(s*(x+w*a),y+b,z+a*tilt+rise) for a,b,rise in
                [(-.92,4.1,.4),(-.57,.96,0),(.1,0,0),(.76,1.65,.25),
                 (1,4.96,1.18),(.61,7.19,.5),(-.77,7,.45)][::s]]
    add(paint,[greave(*row) for row in [(17.1,19,-9.69,7.4,1.32),
               (18.35,19,-10.04,7.54,1.28),(29,18.8,-11.3,7.2,.34),
               (39,17.83,-14.42,9.76,-1.18),(47.9,17,-13.49,9.25,-1.74),
               (48.7,17,-13.03,8.72,-1.82)]])
    add(iron,[greave(16.56,19,-9.7,7.4,1.3),greave(17.6,19,-9.8,7.45,1.3)])
    form(iron,[(45,17*s,-1,9.3,11),(50,17*s,-1,8.2,10)])
    shaft(steel,(s*24,0,17),(s*28,0,38),1.36)
    shaft(iron,(s*26,0,27),(s*28,0,38),2.06)
    for z in (20,43):bolt(s*22,-(9.45 if z==20 else 13.04),z,.72)
    # Raised seam and two countersunk inspection plugs on the outer greave.
    tube(iron,(s*24.19,-9.64,29.6),(s*25.26,-12.68,39.1),.35,6)
    tube(iron,(s*25.26,-12.68,39.1),(s*23.55,-11.84,46.15),.35,6)
    for x,y,z in [(23.6,-10.23,31.5),(24.3,-12.84,40.75)]:
        tube(steel,(s*x,y+1.46,z),(s*x,y-.19,z),.77,8)
        tube(gasket,(s*x,y-.17,z),(s*x,y-.33,z),.51,6)
    # Two halves of the calf are joined by an outboard stepped cleat.
    form(iron,[(32,27.53*s,-4.01,1.69,3.75),(34,28.04*s,-3.95,2.12,4.15),
               (41.4,27.81*s,-4.1,2.02,4.56),(43,27.16*s,-4.26,1.53,4.1)],8,.72)
    # Split sleeve and piston along the outside edge of the calf.
    shaft(steel,(s*26.1,-4.85,18),(s*28.12,-6.01,42),.94,8)
    shaft(iron,(s*27.14,-5.62,31),(s*28.22,-6.12,43),1.71,8)
    tube(bronze,(s*27.15,-5.68,32),(s*27.21,-5.74,33),1.82,8)
    form(iron,[(16.3,19*s,1,7.3,8.4),(17.6,19*s,1,7.36,8.6)],10,.82)
    joint(foot,knee,(s*19,2,14),((s*19,-6,8),(19,32,14)))
    pivot(s*19,1,13,7,s)
    form(gasket,[(.9,19*s,-6,9.4,18),(2,19*s,-6,10,18.5),(5,19*s,-6,10,18)],12,.56)
    for y in range(-21,12,5):box(iron,s*19,y,1.6,19.7 if y>-20 else 17,4,3.2,.6)
    form(iron,[(4,s*19,-6,10,18),(7,s*19,-6,9.6,17),(13,s*19,0,8.2,12)],12,.62)
    for y,z,w in [(-17.55,7.15,9.46),(-11.22,10.87,9.76),(-5.25,14.92,9.85)]:
        form(paint,[(z-2,19*s,y,w,7),(z+2,19*s,y,w-.3,6.4),(z+4,19*s,y+1,w-2,5.7)],12,.72,2.1)
        form(iron,[(z-2.45,19*s,y,w+.05,7.15),(z-1.63,19*s,y,w+.08,7.15)],12,.72,2.1)
    for j in [-1,0,1]:box(iron,s*19+j*5.6,-22+abs(j),4.5,5,5,4.8,.66)
    # Guard plates on the forward faces of the knee and elbow. Only the
    # moving half receives the shroud; the axle is not bound across the joint.
    current=knee
    form(iron,[(49,17*s,-6.1,4,2.2),(52,17*s,-7.9,5.4,2.45),
                (59,17*s,-7.9,5.4,2.45),(62,17*s,-6.3,4.6,2)],8,.68)
    # Exposed brushed knee shield over a dark flexible boot.
    form(steel,[(51.65,s*17,-9.3,3.09,1.11),(53,s*17,-9.4,3.8,1.32),
                (59.96,s*17,-9.35,3.84,1.33),(61.1,s*17,-9.09,3.3,1.14)],8,.63)
    for z in (53.4,56.1,58.8):
        tube(gasket,(s*14,-10.61,z),(s*20,-10.61,z),.33,6)
    for j in [-1,1]:
        bolt(s*17+3.6*j,-10.1,58.7,.54)
        tube(iron,(s*17+5.1*j,-8,49),(s*17+5.1*j,-8,61),.51,8)
    for z in (25,38):
        tube(gasket,(s*26.1,2,z),(s*29,2,z),2.45,10)
        tube(steel,(s*28.1,2,z),(s*29.3,2,z),1.38,8)
    # Distinct articulated boot cuffs, with a dark reveal above each plate.
    current=foot
    for y,z,w in [(-17.55,7.15,9.46),(-11.22,10.87,9.76),(-5.25,14.92,9.85)]:
        form(gasket,[(z+2.61,19*s,y+.46,w-1,6.28),(z+3.15,19*s,y+.69,w-1.42,6.15)],12,.72,2.1)
    for j in (-1,1):
        tube(iron,(s*19+6*j,-21,3),(s*19+6*j,-9,13.4),.58,8)
    box(iron,19*s,-20,9.8,5,5.6,2.4,.65)
    box(steel,19*s,-21,10.5,3,2,1.65)
    # Three recessed transverse hinge gaps between the stepped toe plates.
    for y,z in [(-22.2,10.1),(-16.44,12.53),(-10.61,16.48)]:
        for j in (-1,1):
            tube(gasket,(s*19,y,z),(s*19+6*j,y+.72,z-.87),.47,8)
    # Heel bumper and the dark hinge between sole and overlapping instep.
    form(iron,[(5,19*s,9,8.67,3.45),(8.67,19*s,9,8.41,3.17),
               (11.27,19*s,8,7.21,2.43)],8,.59)
    for x in (-5,5):tube(steel,(19*s+x,11,7),(19*s+x,12.5,7),1.03,8)
    # The ankle disc stays visible outside the overlapping instep plates.
    for mat,a,b,r in [(iron,7.8,9.35,5.28),(steel,9.25,9.95,4.13),
                      (gasket,9.86,10.17,3.52),(iron,10.1,10.43,2.94)]:
        tube(mat,(s*(19+a),1,13),(s*(19+b),1,13),r,12)
    for y,z in [(-21,10.34),(-15.44,13.38),(-9.85,17.31)]:
        tube(iron,(s*16.9,y,z),(s*21.1,y,z),.67,8)
    current=elbow
    for j in (-1,1):
        conduit([(42*s+j*3,-4,136),(42*s+j*3,-7.7,132),(42*s+j*3,-7.8,128),(42*s+j*3,-6,123)],.85)
    shaft(iron,(s*50,-7,103),(s*50,-8,116),1.42,8)
    tube(steel,(s*50,-7,103),(s*50,-6,99),.88,8)
    current=arm
    for j in (-1,1):
        shaft(iron,(s*46,j*5,141),(s*46,j*5,157),1.1,8)
        tube(steel,(s*46,j*5,147),(s*46,j*5,153),1.45,8)
    for z in (154,157,160):
        tube(iron,(s*37,0,z),(s*43,0,z),3.45,10)
    current=hand
    for j in range(4):
        tube(steel,(s*49,-10.5+j*3,86.7),(s*49,-10.5+j*3,84.8),1.26,8)
    for j in (-1,1):
        tube(iron,(s*51.2,j*4-6,88),(s*51.2,j*4-6,94),.38,6)

def reprofile(name, origin, target, scale, shear=0, yaw=0, pitch=0):
    """Move meshes, pivots and collision proxies together in cm, before export.

    The scale and shear are baked into geometry, never into animation channels.
    Hulls stay axis aligned; their centres follow the new segment axes.
    """
    matrix = np.diag(np.array(scale, float))
    matrix[0, 2] = shear
    matrix = np.array([[cos(yaw),-sin(yaw),0],[sin(yaw),cos(yaw),0],[0,0,1]]) @ matrix
    matrix = np.array([[1,0,0],[0,cos(pitch),-sin(pitch)],[0,sin(pitch),cos(pitch)]]) @ matrix
    inverse = np.linalg.inv(matrix)
    def transform(v):
        return (v-origin) @ matrix.T + target
    parent, pivot = bones[name]
    bones[name] = parent, transform(pivot)
    if name in hulls:
        center, size = hulls[name]
        hulls[name] = transform(np.array(center)), np.multiply(size, scale)
    for _, faces in parts[name]:
        for vertices, normals, _ in faces:
            vertices[:] = transform(vertices)
            normals[:] = normals @ inverse
            normals /= np.linalg.norm(normals,axis=1,keepdims=True)


reprofile('pelvis',(0,0,110),(0,0,130),(1,1,1))
reprofile('lumbar',(0,0,120),(0,0,140),(1.008,1.07,1))
reprofile('thorax',(0,0,143),(0,0,163),(1.216,1.19,1))
reprofile('neck',(0,0,176),(0,-.3,201),(1,1,.90))
reprofile('head',(0,0,186),(0,-1.5,210),(.91,.97,22.55/26),pitch=.252)
for s,side in [(-1,'R'),(1,'L')]:
    reprofile(side+'_hip',(s*13,0,108),(s*13,0,128),(1.132,1.16,49/52),-s*.142)
    reprofile(side+'_knee',(s*17,-1,56),(s*24.912,-1.16,79),(1.18,1.21,61/42),-s*.16)
    reprofile(side+'_foot',(s*19,2,14),(s*33.992,2.47,18),(1.14,1.15,18/14),yaw=s*.39)
    reprofile(side+'_arm',(s*33,0,172),(s*39.1,0,192),(1.21,1.31,40/42),-s*.019)
    reprofile(side+'_elbow',(s*42,-1,130),(s*50.788,-1.31,152),(1.26,1.24,35/32),s*.05)
    for name in bones:
        if name==side+'_hand' or name.startswith(side+'_digit'):
            reprofile(name,(s*46,-6,98),(s*54.228,-7.51,117),(1.2,1.25,1.245),s*.098)

current='head'
# R09. The optical bench sits behind the rolled upper edge of the mask.
form(gasket,[(205,0,-6,5,6),(209,0,-6,9,9),(215,0,-6,10,10),
             (220,0,-5,9,9),(225,0,-4,7,8)],16)
for mat,low,high,offset in [(gasket,213,218.9,0),(glass,213.15,218.23,-.17)]:
    add(mat,[[(x,y+offset,z+.035*abs(x)) for x,y in
              [(0,-17.38),(4,-17.29),(7.65,-16.89),(9.65,-13.09),(10,-7),
               (-10,-7),(-9.65,-13.09),(-7.65,-16.89),(-4,-17.29)]]
             for z in (low,high)])


def objective(side):
    # Axially recessed emitter inside a turned socket. The two optical axes
    # are parallel in head space; the whole bench moves with the head.
    x=side*6.27
    z=216.22
    def barrel(mat, profile):
        add(mat,[[(x+r*cos(t),y,z+r*sin(t)) for t in np.arange(12)*pi/6]
                 for y,r in profile])
    tube(gasket,(x,-16.25,z),(x,-17.62,z),1.56,12)
    barrel(iron,[(-17.51,1.42),(-18.07,1.32),(-18.18,1.19),(-18.18,1.13),(-17.87,1.04)])
    barrel(bronze,[(-17.8,1.12),(-18.06,1.08),(-18.11,.99),(-17.96,.61)])
    tube(glass,(x,-17.93,z),(x,-17.99,z),.81,12)
    barrel(amber,[(-17.97,.345),(-18.08,.29),(-18.16,.15)])


# R10. A folded lower casting, not a recessed plug. In the local frame
# forward is -Y. The front crease projects forward as it descends, then
# returns underneath the impact pad to the dark lower bevel.
rows=[]
for z,w,y,d in [(203.96,3.36,-17.2,1.95),(205.08,4.86,-19.76,1.61),
                (206.92,5.28,-19.52,1.48),(213.51,8.02,-19.04,1.93),
                (214.08,8.19,-19.08,2.14)]:
    half=[(.27*w,y+.08,z),(.78*w,y+.82,z-.27),(w,y+1.76,z+.48),
          (w+2.3,-11,z+d),(w+1,-6,z+d)]
    rows.append([(0,y,z+.14),*half,*[(-x,b,c) for x,b,c in reversed(half)]])
add(iron,rows)
add(iron,[[(x*w,y+dy,z) for x,dy in
           [(0,-.16),(.84,0),(1,.13),(.95,.78),(-.95,.78),(-1,.13),(-.84,0)]]
          for z,w,y in [(206.59,1.27,-19.71),(206.83,1.41,-19.85),
                        (214.05,2.28,-19.25),(214.32,2.24,-19.16)]])
for s in (-1,1):
    hub(s*6.9,-5,212,4.35,s)
    # Socket-head retainers around the control bearing; these follow head yaw.
    for t in np.arange(5)*2*pi/5:
        y=-5+2.43*cos(t);z=212+2.43*sin(t)
        tube(gasket,(s*11.89,y,z),(s*12.23,y,z),.255,6)
    objective(s)
    # Slim side clamp behind the cheek, set back from the optical face.
    tube(iron,(s*7.96,-16.72,214.82),(s*8.06,-16.56,217.96),.32,8)
    tube(steel,(s*1.4,-19.75,206.83),(s*2.26,-19.15,214.05),.084,6)
    tube(iron,(s*2.24,-19.1,214.03),(s*6.32,-18.27,213.81),.095,8)
    # The cheek returns sweep up to the ear. Small edge bevels catch the key light.
    def cheek(z, outset):
        t=(z-207.02)/7.21
        x=5.47+1.9*t; y=-17.8-.46*t
        profile=[(x,y,z),(x+.35,y+.12,z+.16),
                 (x+1.42,y+1.21,z+.74-.05*t),(10.49,-13.04,z+1.8+.89*t),
                 (10.64,-8.8,z+2.76+.72*t),(9.25,-7.8,z+2.54),(x-2.11,y+2.35,z)]
        return [(s*(a+outset),b-outset,c) for a,b,c in profile[::s]]
    for base,top in [(207.02,210.26),(210.45,214.23)]:
        add(paint,[cheek(base,-.11),cheek(base+.14,0),cheek(top-.14,0),cheek(top,-.11)])
    tube(iron,(s*7.39,-18.24,214.19),(s*8.81,-17.04,214.89),.115,6)
    tube(iron,(s*8.81,-17.04,214.89),(s*10.43,-13.09,216.92),.115,6)
    # The exposed hinge runs diagonally up to the ear rather than across the chin.
    a=np.array([s*5.38,-16.93,206.51]);b=np.array([s*9.8,-10.75,208.76])
    tube(gasket,a,b,.92,10)
    for k in range(6):
        tube(iron,a+(b-a)*k/6,a+(b-a)*(k+.66)/6,1.,10)
    for x,y,z in [(9.28,-15.04,213.15),(9,-14.75,209.59),(3.11,-19.03,212.68),
                  (2.28,-19.38,209.35),(1.25,-19.43,213.06)]:
        tube(gasket,(s*x,y+.65,z),(s*x,y-.16,z),.185,6)
    # Twin sloped shoulders on the bumper continue the jaw folds. A small
    # recessed bolt on each shoulder breaks up the bright bevel.
    add(iron,[[(s*x,y,z) for x,y in row[::s]] for z,row in [
        (204.84,[(2.11,-20.14),(3.61,-19.4),(4.28,-18.62),(3.38,-17.22),(1.96,-17.83)]),
        (205.16,[(2.14,-20.48),(3.69,-19.81),(4.54,-18.82),(3.62,-17.01),(1.89,-17.83)]),
        (206.81,[(1.89,-20.11),(2.53,-19.88),(3.39,-18.77),(2.97,-17.91),(1.59,-18.45)])]])
    tube(steel,(s*2.27,-20.09,206.72),(s*3.87,-19.65,205.11),.145,8)
    tube(gasket,(s*2.77,-19.32,205.63),(s*2.77,-20.34,205.63),.24,8)
# Short bright bumper over a deep chamfered sole. The lower corners turn
# under the mask instead of continuing the side plates to a flat crossbar.
for mat,y,w,z,h in [(gasket,-20.22,2.85,204.96,2.21),(steel,-20.39,2.31,205.23,1.94),
                    (iron,-20.47,2.04,205.35,1.71)]:
    add(mat,[[(x*width,front+dy,z+dz) for x,dy in
              [(-.69,0),(.69,0),(1,.49),(.95,2.85),(-.95,2.85),(-1,.42)]]
             for width,front,dz in [(w*.88,y+.41,0),(w,y,.29),(w,y+.07,h-.22),(w*.92,y+.32,h)]])
add(gasket,[[(x*w,y+dy,z) for x,dy in
             [(-.74,0),(.74,0),(1,1.3),(.9,5),(-.9,5),(-1,1.3)]]
            for z,w,y in [(203.51,2.52,-18.1),(204.12,3.15,-19.36),(205.35,3.19,-20.18)]])
# Hidden padded suspension. Side pads run from the skull into the inner sheet,
# stopping short of the painted surface at the M35 ventilation bosses.
for s in (-1,1):
    tube(gasket,(s*7.7,-4.1,221.5),(s*13.62,-4.1,221.5),2.2,12,1.25)
    tube(iron,(s*8.5,-4.1,221.5),(s*11.9,-4.1,221.5),2.08,12)
# Eyebrow return: a dark steel rim which casts a shadow over the lenses.
add(gasket,[[(x,y+shift,z-.042*abs(x)) for x,y in
             [(0,-20.43),(6.86,-19.53),(9.56,-15.75),(10.27,-10.8),
              (-10.27,-10.8),(-9.56,-15.75),(-6.86,-19.53)]]
             for z,shift in [(217.86,.18),(218.09,0),(218.85,.35)]])
shell_start=len(parts[current])
helmet.build(parts[current],charts,paint,iron,gasket,tube)
# Tip shell, face and head proxy as one rigid unit. The neck remains free to turn.
reprofile('head',(0,-1.5,210),(0,-2.45,213.75),(1,1,1),pitch=.115)
# R07. All cable runs stay rigid on neck, clear of the head pivot. Their
# end ferrules sit inside the neck mounting blocks, not on moving cheek plates.
current='neck'


def harness(side, controls, radius, material):
    """Sweep a jacket along a cubic using a rotation-minimising section frame."""
    a,b,c,d=np.array(controls,float)*[side,1,1]
    rings=[]
    u=np.array([0.,1.,0.])
    for t in np.linspace(0,1,11):
        k=1-t
        center=k**3*a+3*k*k*t*b+3*k*t*t*c+t**3*d
        axis=k*k*(b-a)+2*k*t*(c-b)+t*t*(d-c)
        axis/=np.linalg.norm(axis)
        u-=u.dot(axis)*axis
        u/=np.linalg.norm(u)
        v=np.cross(axis,u)
        rings.append([center+radius*(u*cos(q)+v*sin(q)) for q in np.arange(7)*2*pi/7])
    add(material,rings,True)
    for p,q in ((a,b),(d,c)):
        w=(q-p)/np.linalg.norm(q-p)
        tube(iron,p-.32*w,p+1.22*w,1.53*radius,8)
        tube(steel,p+.83*w,p+1.04*w,1.57*radius,8)


def ram(start,end,radius):
    """Stepped cylinder, gland, wiper, piston rod and clevis sleeve."""
    a=np.array(start);axis=np.array(end)-a
    for mat,r,t0,t1 in [(iron,1.08,0,.54),(bronze,1.12,.38,.44),
                         (steel,1.14,.5,.58),(gasket,.87,.57,.64),
                         (steel,.61,.6,.94),(iron,.93,.86,1.04)]:
        tube(mat,a+t0*axis,a+t1*axis,radius*r,8)


for s in (-1,1):
    # Outboard power cable and a smaller control line, bowed away from the ram.
    harness(s,[(13.2,-3.8,201),(16.1,-4.8,205.8),(15.05,-4.7,209.6),(9.25,-4.5,210.6)],.85,bronze)
    harness(s,[(12.7,-1.5,201),(15.7,-1.7,205),(13.2,-1.3,210),(8.25,-3.6,210.85)],.54,gasket)
    harness(s,[(8.35,-10.9,200),(9.75,-12.3,204),(7.55,-11.4,207),(8.2,-8.8,210)],.54,bronze)
    # Spinal return pair runs inside the guard instead of a bare aft post.
    harness(s,[(5.5,6.5,201),(6.5,11.6,204.8),(6.75,10.3,210.2),(5.4,4.2,214)],.79,iron)
    # Forward and rear drives have different throw and body diameters.
    ram((s*11.8,-8.75,200),(s*9.34,-7.12,210.25),1.24)
    ram((s*9.7,5.7,200),(s*7.1,3.65,211.4),1.03)
    # Flexible-looking boots around the two short throat columns.
    a=np.array([s*5.35,-10.1,199.9]);b=np.array([s*6.35,-11.25,208.34])
    tube(iron,a,b,.92,8)
    for j in range(7):
        tube(gasket,a+(b-a)*j/7,a+(b-a)*(j+.64)/7,1.12,6)
    tube(steel,a,a+.15*(b-a),1.35,10)
    # Saddle castings and terminals, below the rotating side bearing.
    tube(iron,(s*7.1,-5.6,201.3),(s*13.45,-3.2,201.3),2.28,10)
    tube(iron,(s*5.6,-6,201),(s*6.45,-11,201),1.64,10)
    tube(iron,(s*10,-4,200.6),(s*11.72,-9.2,200.6),1.73,10)
    tube(iron,(s*7.5,-5.9,210.44),(s*10.35,-5.9,210.44),1.93,12)
    tube(iron,(s*9.2,-5.3,210.3),(s*8.35,-9.1,209.5),1.4,8)


# Deterministic shelf packing; dimensions in cm until this final step.
def unwrap(groups):
    bounds=[]
    for group in groups:
        coords=np.vstack([t for _,_,t in group]);extent=np.ptp(coords,axis=0)
        bounds.append((coords.min(0),extent))
    order=sorted(range(len(groups)),key=lambda i:-bounds[i][1][1])
    for density in np.arange(12,1,-.1):
        x=y=height=0;tiles={}
        for i in order:
            w,h=np.ceil(bounds[i][1]*density).astype(int)+14
            if x+w>2048:y+=height;x=height=0
            if y+h>2048 or w>2048:break
            tiles[i]=np.array([x+7,y+7]);x+=w;height=max(height,h)
        else:
            for i,fs in enumerate(groups):
                for _,_,uv in fs:uv[:]=((uv-bounds[i][0])*density+tiles[i])/2048
            return density
    raise ValueError('atlas overflow')

texels_per_cm=unwrap(charts)
