"""GR-07. Centimetres; +Z up, -Y forward. Each part belongs to one joint."""
import numpy as np
from math import pi, sin, cos
from collections import defaultdict

bones = {}
parts = defaultdict(list)
hulls = {}
paint, iron, gasket, steel, bronze, glass, amber, ivory, stamp = range(9)

def joint(name, parent, position, hull=None):
    global current
    assert name not in bones and (parent is None or parent in bones)
    current=name
    bones[name]=(parent,np.array(position,float))
    if hull: hulls[name]=hull

def add(mat, rings, smooth=False):
    # Ring seams have separate UVs. Cap fans share the same surface boundary.
    p=np.array(rings); m,n,_=p.shape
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
                normals[t]=v
        faces.append((ps,normals,np.array(coords)))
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
    circle=np.array([u*cos(t)+v*sin(t) for t in np.arange(n)*2*pi/n]);add(mat,[a+r*circle,b+(end or r)*circle],end is None and n>=10)

def box(mat,x,y,z,w,d,h,cut=.16):
    a,b=w/2,d/2;k=min(a,b)*cut
    ring=np.array([[-a+k,-b],[a-k,-b],[a,-b+k],[a,b-k],[a-k,b],[-a+k,b],[-a,b-k],[-a,-b+k]])
    e=min(.45,h*.15,a*.25,b*.25)
    add(mat,[[(x+i*s,y+j*s,z+t) for i,j in ring] for t,s in [(-h/2,.92),(-h/2+e,1),(h/2-e,1),(h/2,.92)]])

def bolt(x,y,z,r=.7):
    for mat,dy,rad in [(iron,0,r),(steel,-.26,.73*r),(gasket,-.42,.37*r)]:tube(mat,(x,y+dy+.1,z),(x,y+dy-.28,z),rad,6)

def hub(x,y,z,r,s):
    for mat,d,k in [(gasket,1,1),(iron,1.08,.87),(steel,1.14,.75),(iron,1.2,.64),(bronze,1.24,.44),(gasket,1.27,.32),(steel,1.3,.18)]:
        tube(mat,(x+s*(d-.16)*r,y,z),(x+s*d*r,y,z),r*k,16 if k>.4 else 8)

def ribs(x,y,z,r,step,count):
    for i in range(count):tube(gasket,(x,y,z+i*step),(x,y,z+i*step+step*.73),r,16)

joint('pelvis',None,(0,0,105),((0,0,108),(33,22,17)))
shell(iron,0,0,[(97,9,9),(103,17,12),(113,18,12),(117,14,10)])
shell(paint,0,-8,[(96,4,4),(98,6,6),(112,14,7),(116,13,6)],8)
shell(paint,0,0,[(111,17,13),(112,20,15),(117,19,15),(118,17,13)],12)
box(iron,0,-14.8,114.5,10,2,5);box(steel,0,-16,114.5,6,1,3)
for s in [-1,1]:
    tube(gasket,(s*9,0,104),(s*20,0,104),9);hub(s*12,0,105,7,s)
    box(paint,s*18,0,109,6,18,13);bolt(s*12,-11.5,114)
joint('lumbar','pelvis',(0,0,116),((0,0,127),(24,18,19)))
tube(gasket,(0,0,115),(0,0,142),12,16)
for i in range(4):
    z=117+i*5.3;a=14+i*1.3
    shell(paint,0,0,[(z,a-1,12+i*.7),(z+1,a,13+i*.7),(z+4.5,a+.6,13+i*.7),(z+5.1,a,12+i*.7)],10)
    box(iron,0,12+i*.6,z+2,9,4,4)
    for s in [-1,1]:bolt(s*(a*.7),-9-i*.55,z+2.6,.52)
for s in [-1,1]:
    for y in [-4,4]:
        tube(steel,(s*14,y,115),(s*19,y,142),1.4);tube(iron,(s*16,y,124),(s*19,y,142),2.3)
    tube(bronze,(s*14,-6,116),(s*19,-7,142),.83)
joint('thorax','lumbar',(0,0,137),((0,0,157),(48,30,38)))
shell(iron,0,0,[(135,15,12),(145,24,16),(165,29,17),(174,24,14),(178,14,12)],14)
for i in range(3):
    z=138+8*i
    shell(paint,0,0,[(z,20+i*3,14),(z+1,22+i*3,15),(z+7,24+i*3,16),(z+7.6,22+i*3,14)],12)
# Bent breastplate, with a central ridge, angled sides and inset waist.
for mat,dy,k in [(iron,1.4,1.04),(paint,0,1)]:
    rings=[]
    for z,w,y,dip in [(138,13,-16,3),(141,17,-18,2),(150,23,-21,2),(158,25,-22,1),(172,23,-17,0),(175,18,-15,0)]:
        rings.append([(a*w*k,y+b*k+dy,z+abs(a)*dip) for a,b in [(0,0),(.73,2),(1,8),(.9,13),(-.9,13),(-1,8),(-.73,2)]])
    add(mat,rings)
for s in [-1,1]:
    for z,y,x in [(148,-16,18),(166,-15.5,18),(171,-14,18)]:bolt(s*x,y,z,.86)
    tube(iron,(s*10,0,175),(s*28,0,167),6)
    box(paint,s*18,1,174,14,18,5)
    for i in range(3):box(gasket,s*16,1+i*3,176.6,7,1.4,.7)
    # Twin replaceable dorsal cells with rails, caps and lock straps.
    box(iron,s*10,16,156,19,8,39);box(paint,s*10,21,156,16,12,32,.54)
    for z in [142,166,171]:box(iron,s*10,21,z,16.8,13,2)
    for z in range(150,162,2):box(gasket,s*10,27,z,10,1,1)
    box(steel,s*10,27.5,164,6,1,3);box(amber,s*10,28,164,4,.5,.6)
    tube(iron,(s*11,20,171),(s*11,16,177),2);tube(iron,(s*11,16,177),(s*14,7,176),2)
    for j in range(2):
        a=(s*(18+j*3),2,173);b=(s*(22+j*3),10,164);c=(s*(16+j*3),17,148)
        tube(bronze,a,b,1.15);tube(bronze,b,c,1.15)
for z in range(140,174,4):box(steel,0,21,z,4,4,2.5)
for z in (153,156,159):box(amber,10,-21.3,z,1.8,.7,.86)
# White diamond unit marking on the left chest
for s in [-1,1]:
    for j in [-1,1]:tube(ivory,(-10,-18.75+j*.84,165+j*2.3),(-10+s*1.9,-18.75+s*.23,165),.35,6)
joint('neck','thorax',(0,0,176))
tube(iron,(0,0,174),(0,0,190),8);ribs(0,0,177,9,1.7,6)
for s in [-1,1]:
    for y in [-4,3]:tube(steel,(s*10,y,175),(s*6,y,189),1.25)
joint('head','neck',(0,0,186),((0,0,197),(21,22,23)))
shell(iron,0,-1,[(183,5,8),(187,8,11),(194,11,12),(204,10,11),(210,6,7)],14)
shell(paint,0,-8,[(183,4,4),(185,6,6),(193,10,7),(195,10,6)],8)
box(iron,0,-13.8,188,8,3,9)
for i in range(5):box(gasket,0,-15.4,185.5+i*1.3,5+i*.38,.7,.68)
box(gasket,0,-10.6,197,22,9,5.6,.52);box(glass,0,-15.1,197,18,1.1,3.65)
for s in [-1,1]:
    hub(s*7.5,-1,195,4.7,s)
    tube(steel,(s*5,-12,184),(s*10,-7,194),1.15)
    for mat,r,y in [(iron,1.67,-15.6),(bronze,1.31,-16),(glass,1.0,-16.3),(amber,.63,-16.55)]:tube(mat,(s*5,y+.3,197),(s*5,y-.24,197),r,14)
    bolt(s*7,-12.9,192)
# A projecting brow and flared nape guard, not a horizontal cylinder.
helmet=[]
for z,a,b,rise in [(195,15,17,5.8),(196,15.25,17.3,5.8),(200,13.5,15.8,2),(207,12,14,0),(211,8,10,0),(212,5,6,0)]:
    helmet.append([(a*sin(t),-b*cos(t),z+rise*cos(t)) for t in np.arange(24)*pi/12])
add(paint,helmet);add(iron,[[(x,y,z-.55) for x,y,z in helmet[0]],helmet[0]])
for s,side in [(-1,'R'),(1,'L')]:
    arm=side+'_arm';elbow=side+'_elbow';hand=side+'_hand'
    joint(arm,'thorax',(s*32,0,165),((s*36,0,149),(16,17,30)))
    tube(gasket,(s*25,0,165),(s*38,0,165),11,18)
    tube(iron,(s*32,0,165),(s*41,-1,130),8,14)
    for i in range(4):ribs(s*(36-i*.5),0,146+i*2.4,9.5,1,1)
    shell(paint,s*32,0,[(151,12,13,s*5,0),(153,13,14,s*5,0),(161,14,15,s*4,0),(167,13,14,s*3,0),(173,11,12),(176,7,9),(177,4,6)],12)
    shell(iron,s*32,0,[(151,12.4,13.6,s*5,0),(152,12.7,13.9,s*5,0)],12)
    shell(paint,s*39,-1,[(132,7,8,s*2,0),(135,9,10,s*1,0),(146,10,11,-s*2,0),(147,9,10,-s*2,0)],10)
    for z in (158,163):bolt(s*39,-13,z,.77)
    for z in [136,139,142]:box(gasket,s*39,-11,z,8,1,.87)
    joint(elbow,arm,(s*41,-1,130),((s*44,-4,116),(14,15,28)))
    hub(s*41,-1,130,7.5,s);tube(iron,(s*41,-1,130),(s*47,-7,100),6.8)
    shell(paint,s*44,-4,[(101,6,7,s*3,-3),(104,7,8,s*3,-3),(118,10,11),(124,9,10,-s*2,2),(126,7,8,-s*2,2)],10)
    tube(steel,(s*49,-5,104),(s*51,-3,121),2.4)
    box(iron,s*45,-14,115,6,2,10);bolt(s*45,-15,117);bolt(s*45,-15,112)
    ribs(s*47,-7,98,6.8,1.6,3)
    joint(hand,elbow,(s*47,-7,99),((s*47,-7,92),(8,12,12)))
    box(iron,s*47,-7,93,8,13,11,.55);box(paint,s*50,-7,94,4,13,10,.65)
    for j in range(5):
        parent=hand;start=np.array([s*47,-11.5+j*3,88.6]) if j<4 else np.array([s*46,-12,95])
        for k in range(3):
            finger=f'{side}_digit{j}_{k}';joint(finger,parent,start);parent=finger
            end=start+np.array([-s*(.4+.88*k),0,-(3.9-k*.75)*[1,1.06,1,.82][j]]) if j<4 else start+[-s*1.9,-2+k,-2.7]
            tube(gasket,start+[0,-1.35,0],start+[0,1.35,0],1.4,8);tube(steel,start,end,1.24,8);start=end
    hip=side+'_hip';knee=side+'_knee';foot=side+'_foot'
    joint(hip,'pelvis',(s*13,0,103),((s*15,0,82),(19,20,40)))
    tube(gasket,(s*13,0,104),(s*17,-1,57),10,14)
    shell(paint,s*15,0,[(62,9,11,s*2,-1),(65,11,12,s*2,-1),(86,13,14),(96,11,12,-s*2,0),(99,8,10,-s*2,0)],10)
    box(iron,s*25,0,80,5,14,26);box(paint,s*28,0,80,4,12,22)
    for z in (70,86):bolt(s*20,-11.5,z,.8)
    ribs(s*17,-1,58,10,1.5,4)
    joint(knee,hip,(s*17,-1,56),((s*18,1,37),(17,18,40)))
    hub(s*17,-1,56,9,s);tube(iron,(s*17,-1,56),(s*19,2,14),7.9,14)
    box(iron,s*17,-9,56,13,7,13,.6)
    shell(paint,s*18,0,[(16,7,8,s,2),(19,8,10,s,2),(35,11,12),(46,12,13,-s,-1),(50,10,12,-s,-2)],10)
    shell(iron,s*18,0,[(17,8.1,10.3,s,2),(19,8.5,10.6,s,2)],10)
    for j in [-1,1]:tube(steel,(s*18+6*j,7,16),(s*17+7*j,9,44),1.6)
    for z in (27,43):bolt(s*18,-(z*.17+5.8),z)
    joint(foot,knee,(s*19,2,14),((s*19,-6,8),(19,32,14)))
    hub(s*19,1,13,7.6,s)
    box(gasket,s*19,-6,3,20,36,5,.5);box(iron,s*19,-6,6,20,36,4,.6)
    for y in range(-21,12,5):box(gasket,s*19,y,1,20.5,3.8,2)
    box(paint,s*19,-3,10,19,24,9,.55);box(paint,s*19,-19,8,20,11,6,.55)
    for y in [-13,-9]:box(steel,s*19,y,13,18,2,3)
# Service seams, blanking plates, conduits, visor cage and wear strips.
current='head'
box(iron,0,-16.2,199.3,20,2.6,1.18);box(iron,0,-16,194.9,19,1.9,.94)
for s in [-1,1]:
    box(iron,s*10,-12,197,3,7,6)
    tube(iron,(s*9,-11,193),(s*4,-14,184),1.32,8)
    tube(steel,(s*9.4,-11.7,193),(s*4.5,-14.6,184),.45,8)
    bolt(s*8,-13.8,192,.68)
    for i in range(3):box(iron,s*12.5,0,201+i*1.5,1.8,5,.84)
current='thorax'
for s in [-1,1]:
    tube(iron,(s*18,-20.25,158),(s*16.8,-15.2,172),.51,8)
    tube(iron,(s*18,-20.25,158),(s*16.6,-19.1,150),.51,8)
    tube(steel,(s*16.6,-19.1,150),(s*12.4,-16.15,141),.34,8)
    for x,y,z in [(16,-20,157),(14,-16.9,169),(12,-16.8,144)]:bolt(s*x,y,z,1.01)
    for j in range(3):
        tube(gasket,(s*20,-9,143+j*4),(s*24,-3,145+j*4),1.68)
        tube(steel,(s*22,-6,144+j*4),(s*23,-4.5,144.5+j*4),1.93)
    tube(iron,(s*12,-6,174),(s*17,-4,179),2)
    tube(iron,(s*17,-4,179),(s*22,7,175),2)
box(iron,10,-20.9,156,4,1.4,10);box(gasket,10,-21.6,156,3,1,8)
for z in (153.5,156,158.5):box(amber,10,-22.2,z,1.7,.6,.8)
# Raised stencil strokes on the angled chest plane.
for col,letter in enumerate(['111/100/101/101/111','110/101/110/101/101','111/101/101/101/111','111/001/010/010/010']):
    for row,line in enumerate(letter.split('/')):
        for j,b in enumerate(line):
            if b=='1':
                x=4+col*2.25+j*.51+(col>=2)*.9;z=169-row*.72
                y=-22+(z-158)*5/14+x*.117-.25
                tube(ivory,(x,y-.14,z-.37),(x,y+.14,z+.37),.29,4)
for s,side in [(-1,'R'),(1,'L')]:
    current=side+'_arm'
    shell(iron,s*36,0,[(160,14,15),(161,14.1,15.1)],12)
    for z in [154,165]:bolt(s*38,-14,z,.88)
    for y in [-5,5]:tube(steel,(s*45,y,131),(s*45,y,150),1.6)
    current=side+'_elbow'
    tube(gasket,(s*43,-10,130),(s*43,-9,127),3.5)
    for z in [106,120]:bolt(s*46,-13.8,z,.85)
    current=side+'_hip'
    tube(iron,(s*23,-8,68),(s*23,-8,94),1.04)
    for z in [71,75,79]:box(iron,s*15,-12.8,z,10,1,1.22)
    current=side+'_knee'
    shell(iron,s*17,-10,[(50,6,3),(56,9,5),(62,6,3)],8)
    shell(paint,s*17,-12,[(51,5,2),(55,7,4),(59,7,4),(61,5,3)],8)
    for z in [40,43,46]:box(iron,s*18,-13,z,9,1,1.25)
    tube(iron,(s*25,0,23),(s*29,0,41),2.2)
    current=side+'_foot'
    for j in [-1,0,1]:box(iron,s*19+j*5.6,-22,8,5,7,6,.62)
