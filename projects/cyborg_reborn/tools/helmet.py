"""Pressed steel shell, modelled directly in bind-space centimetres, -Y front."""
import numpy as np


def temple(c):
    # Ease from the open ear guard into the original peak over the temple.
    u = np.clip((c - .275) / .31, 0, 1)
    return u*u*(3-2*u)


def edge_height(c):
    # R07: lift the ear by 2.55 cm and the rear tip by 1.45 cm, leaving
    # the front seat untouched. The neck guard retains its downward rake.
    return (213.45 + 5.28*temple(c) - .58*c
            - 4.43*np.maximum(-c,0)**1.24 + .28*np.maximum(c,0)**5)


def edge_radii(c):
    t = temple(c)
    return 18.15-2.93*t, 19.6+1.65*np.maximum(-c,0)-1.01*t


def build(group, charts, paint, iron, gasket, tube):
    count = 64
    theta = np.linspace(-np.pi, np.pi, count, endpoint=False)
    s, c = np.sin(theta), np.cos(theta)
    # Separate curves for the peak and neck guard. The temple cutout must
    # climb sharply, not interpolate a constant-width bell around the skull.
    transition = temple(c)
    rx, ry = edge_radii(c)
    lip = np.stack((rx*s, -4.1-ry*c, edge_height(c)), axis=1)
    def oval(z, a, b, cy=-4.1, rake=.06):
        return np.stack((a*s, cy-b*c, z-rake*b*c), axis=1)
    waist = oval(222.54,13.41,16.36)
    # Short projecting front peak; longer, steeper side and neck walls.
    outer = [lip]
    for f in (.22,.5,.74,.9):
        # Sweep the last centimetres of the skirt outward, not straight
        # down the side of the head. Preserve the original peak curvature.
        horizontal = f+(.24+.31*(1-transition))*f*(1-f)
        ring = lip+(waist-lip)*horizontal[:,None]
        ring[:,2] = lip[:,2]+f*(waist[:,2]-lip[:,2])
        outer.append(ring)
    outer.append(waist)
    for z,a,b in [(222.85,13.21,16.13),(224.05,13.06,15.91),
                  (226,12.76,15.52),(228,12.28,14.99),(229.8,11.62,14.43),
                  (231.2,10.51,13.2),(232.16,8.41,10.9),(232.95,6.36,8.5),
                  (233.49,4.2,5.76),(233.83,2.04,2.85),(233.95,.5,.7)]:
        outer.append(oval(z,a,b))
    outer = np.array(outer)
    def unit(v):
        return v/np.linalg.norm(v,axis=-1,keepdims=True)
    def normal(p):
        return unit(np.cross(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1),np.gradient(p,axis=0)))
    normals = normal(outer)
    normals[-1] = unit(np.array([0,-.06,1]))
    inner = outer-.32*normals
    # A continuous return around the cut edge, with a bead visible in silhouette.
    along = unit(outer[1]-lip)
    mid = (lip+inner[0])*.5
    bead = [lip]
    for angle in np.linspace(0,np.pi,7):
        bead.append(mid+.235*np.cos(angle)*normals[0]-(.08+.215*np.sin(angle))*along)
    bead.append(inner[0])
    bead = np.array(bead[::-1])
    # Strip normals are shared, including across the rear UV seam. Paint is
    # unwrapped in arc length and the dome top is a separate planar chart.
    def strip(mat, p, n, scale=1.):
        faces=[]
        count=p.shape[1]
        height=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=2).mean(axis=1))]
        perimeter=np.r_[0,np.cumsum(np.linalg.norm(p[0]-np.roll(p[0],-1,axis=0),axis=1))]
        if mat!=paint:
            height/=height[-1];perimeter/=perimeter[-1]
        for j in range(len(p)-1):
            for i in range(count):
                for ids in (((j,i),(j,i+1),(j+1,i+1)),((j,i),(j+1,i+1),(j+1,i))):
                    r,k=np.array(ids).T
                    xy=np.column_stack((perimeter[k],height[r]))*scale
                    faces.append((p[r,k%count],n[r,k%count],xy))
        group.append((mat,faces))
        if mat==paint:charts.append(faces)
    strip(paint,outer[:11],normals[:11],1.95)
    strip(paint,outer[10:],normals[10:],1.95)
    strip(iron,bead,normal(bead))
    strip(gasket,inner[::-1],-normals[::-1])
    for mat,ring,direction in [(paint,outer[-1],1),(gasket,inner[-1],-1)]:
        faces=[]
        for i in range(1,count-1):
            tri=ring[[0,i,i+1][::direction]]
            faces.append((tri,normals[-1,:3].copy()*direction,tri[:,:2]*2))
        group.append((mat,faces))
        if mat==paint:charts.append(faces)
    # Liner split pins and two pressed ventilation bosses sit on actual
    # surface samples; no free-floating decals or extruded slots.
    for row,index,vent in [(7,22,False),(7,42,False),(7,0,False),(9,16,True),(9,48,True)]:
        p=outer[row,index];axis=normals[row,index]
        def disc(mat,start,end,radius,tip):
            tube(mat,p+start*axis,p+end*axis,radius,16,tip)
        if vent:
            # Annular wall, rolled mouth and dark well, rather than a stud.
            tangent=unit(np.cross(axis,[0.,0.,1.]))
            circle=np.array([tangent*np.cos(t)+np.cross(axis,tangent)*np.sin(t)
                             for t in theta[::4]])
            wall=np.array([p+axis*h+circle*r for h,r in
                           [(-.14,1.06),(.14,.86),(.32,.74),(.37,.63),(.33,.51),(.03,.47)]])
            strip(iron,wall,normal(wall))
            disc(gasket,-.09,.06,.58,.55)
        else:
            disc(gasket,-.17,.08,.9,.86)
            disc(iron,.075,.28,.83,.69)
            disc(iron,.28,.39,.69,.38)
