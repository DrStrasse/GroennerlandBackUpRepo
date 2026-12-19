"""Optional CPU lookdev render of the rigged mesh. Requires mitsuba 3.9."""
import mitsuba as mi
mi.set_variant('scalar_rgb')
from frame import *
from finish import *
import sys,tempfile
T=mi.ScalarTransform4f
key=sys.argv[1];angle=float(sys.argv[2]);width=int(sys.argv[3]);spp=int(sys.argv[4]);height=int(width*1.5)
portrait='helmet' in sys.argv[6:]
shell_only='shell' in sys.argv[6:]
if shell_only:
    # Render the actual head mesh without the face or supports. Undo the
    # mounting pitch so the camera is level with the helmet's own axes.
    from scipy.spatial.transform import Rotation
    parts={'head':parts['head'][shell_start:]}
    unpitch=Rotation.from_rotvec([-.115,0,0])
    for _,faces in parts['head']:
        for p,n,_ in faces:
            p[:]=unpitch.apply(p-[0,-2.45,213.75])+[0,-1.5,210]
            n[:]=unpitch.apply(n)
detail=next((key for key in ('legs','gauntlet','boot') if key in sys.argv[6:]),None)
if portrait or shell_only or detail or 'shoulders' in sys.argv[6:]:height=width
if portrait and 'tilt' in sys.argv[6:]:
    # Optional pose study: rotate only the head about its actual joint.
    from scipy.spatial.transform import Rotation
    tilt=Rotation.from_euler('y',4.5,degrees=True)
    pivot=bones['head'][1]
    for _,faces in parts['head']:
        for p,n,_ in faces:
            p[:]=tilt.apply(p-pivot)+pivot
            n[:]=tilt.apply(n)
if 'stance' in sys.argv[6:]:
    from stance import transforms
    rotations,offsets,shifts=transforms(bones)
    assert np.ptp(list(shifts.values()))<1e-5
    for name,group in parts.items():
        for _,faces in group:
            for p,n,t in faces:
                p[:]=rotations[name].apply(p)+offsets[name]-[0,0,min(shifts.values())]
                n[:]=rotations[name].apply(n)
folder=tempfile.TemporaryDirectory();dest=Path(folder.name)
scene={'type':'scene','integrator':{'type':'path','max_depth':3,'hide_emitters':False},'env':{'type':'constant','radiance':{'type':'rgb','value':[.125,.12,.12]}}}
for i,name in enumerate(materials):
    faces=[f for group in parts.values() for j,fs in group if i==j for f in fs];p=dest/(name+'.obj')
    if not faces:continue
    with p.open('w') as fh:
        for k,(pos,norm,tx) in enumerate(faces):
            for a,b,c in zip(pos,norm,tx):
                fh.write('v %f %f %f\nvn %f %f %f\nvt %f %f\n'%(*a,*b,c[0],1-c[1]))
            fh.write('f '+' '.join(f'{v}/{v}/{v}' for v in range(3*k+1,3*k+4))+'\n')
    color={'type':'rgb','value':list((np.array(rgb(colors[i]))/255)**2.2)} if i else {'type':'bitmap','filename':str(out/(key+'.png'))}
    if i in textured_metals:color={'type':'bitmap','filename':str(out/(name+'.png'))}
    bs={'type':'principled','base_color':color,'roughness':rough[i],'metallic':metal[i]}
    if not i:bs={'type':'normalmap','normalmap':{'type':'bitmap','raw':True,'filename':str(out/'normal_gl.png')},'bsdf':bs}
    if shell_only:
        shade=.32 if i==paint else .14 if i==iron else .065
        bs={'type':'principled','base_color':{'type':'rgb','value':[shade]*3},'roughness':.44,'metallic':.38}
    scene[name]={'type':'obj','filename':str(p),'bsdf':bs}
    if i==amber:scene[name]['emitter']={'type':'area','sampling_weight':.0002,'radiance':{'type':'rgb','value':[4,.68,.04]}}
scene['ground']={'type':'rectangle','to_world':T.scale([5000,5000,1]),'bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[.125,.124,.123]}}}
a=angle*pi/180;eye=[448*sin(a),-448*cos(a),114]
scene['wall']={'type':'rectangle','to_world':T.look_at(origin=[-340*sin(a),340*cos(a),10],target=[0,0,10],up=[0,0,1])@T.scale([1200,1200,1]),'bsdf':{'type':'diffuse','reflectance':{'type':'rgb','value':[.092,.098,.106]}}}
for j,(pos,power,size,clr) in enumerate([((-210,-230,355),10,115,[1,.97,.94]),((240,130,285),25,80,[.94,.96,1]),((175,-145,130),6.4,90,[1,.94,.85]),((-225,80,220),11,85,[1,.97,.94])]):
    x,y,z=pos;pos=(cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z)
    scene['light'+str(j)]={'type':'rectangle','to_world':T.look_at(origin=pos,target=[0,0,120],up=[0,0,1])@T.scale([size*.63,size,1]),'emitter':{'type':'area','radiance':{'type':'rgb','value':list(power*np.array(clr))}}}
scene['camera']={'type':'perspective','fov_axis':'y','fov':31.9,'to_world':T.look_at(origin=eye,target=[0,0,111 if 'stance' in sys.argv[6:] else 113],up=[0,0,1]),'film':{'type':'hdrfilm','width':width,'height':height,'rfilter':{'type':'gaussian'}}}
if "cover" in sys.argv[6:]:
    eye=[465*sin(a),-465*cos(a),53]
    scene["camera"].update(fov=31.7,to_world=T.look_at(origin=eye,target=[0,0,111],up=[0,0,1]))
if portrait:
    eye=[123*sin(a),-4-123*cos(a),195 if 'low' in sys.argv[6:] else 217]
    scene['camera'].update(fov=21.8,to_world=T.look_at(origin=eye,target=[0,-4,221 if 'center' in sys.argv[6:] else 218],up=[0,0,1]))
    scene['env']['radiance']['value']=[.21,.22,.23]
if 'shoulders' in sys.argv[6:]:
    eye=[235*sin(a),-235*cos(a),154]
    scene['camera'].update(fov=37,to_world=T.look_at(origin=eye,target=[0,0,167],up=[0,0,1]))
if detail:
    center,span={'legs':([0,-3,62],168),'gauntlet':([-51,-5,130],112),
                 'boot':([-33,-8,34],106)}[detail]
    eye=np.array(center)+[212*sin(a),-212*cos(a),24]
    scene['camera'].update(fov=2*np.degrees(np.arctan(span/424)),
                           to_world=T.look_at(origin=eye,target=center,up=[0,0,1]))
if 'studio' in sys.argv[6:]:
    # Grazing softboxes separate the dark cheek plates, shoulder bearings and
    # boot edges from the cyclorama. No lights or backdrops enter the asset.
    scene['env']['radiance']['value']=[.055,.06,.072]
    scene['wall']['bsdf']['reflectance']['value']=[.074,.078,.084]
    scene['ground']['bsdf']={'type':'principled','base_color':{'type':'rgb','value':[.082,.084,.09]},'roughness':.57,'metallic':.19}
    for j,(x,y,z,w,h,power,tint) in enumerate([
        (-145,-155,325,80,82,10,[1,.91,.77]),
        (185,125,284,48,134,21,[.89,.93,1]),
        (195,-190,115,74,115,4.6,[1,.93,.83]),
        (-184,93,193,47,125,9,[.90,.93,1])]):
        pos=(cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z)
        panel=scene['light'+str(j)]
        panel['to_world']=T.look_at(origin=pos,target=[0,0,140],up=[0,0,1])@T.scale([w,h,1])
        panel['emitter']['radiance']['value']=list(power*np.array(tint))
if shell_only:
    elevation=float(sys.argv[7])*pi/180
    target=np.array([0.,-3.4,222.7])
    eye=target+160*np.array([sin(a)*cos(elevation),-cos(a)*cos(elevation),sin(elevation)])
    scene['camera'].pop('fov_axis');scene['camera'].pop('fov')
    scene['camera'].update(type='orthographic',to_world=T.look_at(origin=eye,target=target,up=[0,0,1])@T.scale([23,23,1]))
    scene['env']['radiance']['value']=[.22,.23,.24]
    if elevation < -pi/3:
        # Light the inner wall from below without occluding the camera.
        scene['light2']['to_world']=T.look_at(origin=[76,-30,132],target=target,up=[0,0,1])@T.scale([25,45,1])
        scene['light2']['emitter']['radiance']['value']=[24,23,22]
from denoise import filter_image
img=mi.render(mi.load_dict(scene),spp=spp);c=filter_image(np.array(img))*.74
c=np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,1)**(1/2.2)
Image.fromarray(np.uint8(c*255)).save(sys.argv[5],quality=96)
