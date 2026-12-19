"""Pressed steel shell, modelled directly in bind-space centimetres, -Y front."""
import numpy as np


def temple(c):
    # A single S-shaped rise from the ear to the peak, in side elevation.
    u = np.clip((c - .255) / .34, 0, 1)
    return u*u*(3-2*u)


def edge_height(c):
    return 211.43 + (5.86 + 1.65*c*c)*temple(c) + .92*np.minimum(c,0)


def edge_radii(c):
    # Unbroken oval in plan. The cutaway changes height, not the width
    # of the stamping: pinching both at the temple produces a corner.
    return 18.58-.11*c-2.66*c*c-.41*c**3, 19.38-1.12*c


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
    # Draw the wall almost vertically at the ear, then turn it out.
    # Towards the forehead this becomes a short, near-horizontal peak.
    waist = oval(222.07,14.09,16.23)
    outer = [lip]
    for f in (.16,.36,.59,.8):
        horizontal = f+(.36-.22*transition)*f*(1-f)
        ring = lip+(waist-lip)*horizontal[:,None]
        vertical = f-.03*transition*f*(1-f)
        ring[:,2] = lip[:,2]+vertical*(waist[:,2]-lip[:,2])
        outer.append(ring)
    # Pressed transition at the base of the crown. Two close support rings
    # catch grazing light without a painted-on horizontal stripe.
    outer.extend([oval(221.72,14.23,16.37),waist,oval(222.17,13.95,16.12)])
    # The crown rolls over the shoulder of the pressing, with no seam.
    for z,a,b in [(222.38,13.82,16.02),(224.05,13.62,15.84),
                  (226,13.39,15.58),(228,12.93,15.08),(229.8,11.99,14.14),
                  (231.2,10.55,13.01),(232.22,8.58,10.87),(233,6.65,8.49),
                  (233.53,4.34,5.65),(233.84,2.11,2.8),(233.95,.5,.7)]:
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
    strip(paint,outer[:13],normals[:13],1.95)
    strip(paint,outer[12:],normals[12:],1.95)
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
    for row,index,vent in [(7,23,False),(7,41,False),(7,0,False),(9,16,True),(9,48,True)]:
        p=outer[row+2,index];axis=normals[row+2,index]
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
            # Narrow nickel liner visible down the dark throat.
            collar=np.array([p+axis*h+circle*r for h,r in
                             [(.054,.48),(.13,.49),(.14,.395),(.055,.38)]])
            strip(iron,collar,normal(collar))
        else:
            disc(gasket,-.17,.08,.9,.86)
            disc(iron,.075,.20,.83,.76)
            disc(gasket,.18,.225,.66,.62)
            disc(iron,.22,.36,.59,.51)
            tangent=unit(np.cross(axis,[0.,0.,1.]))
            center=p+.346*axis
            tube(gasket,center-.34*tangent,center+.34*tangent,.083,6)
