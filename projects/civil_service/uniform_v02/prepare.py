from pathlib import Path
import sys,json,re,zipfile,io,struct,hashlib,shutil,collections,math
from PIL import Image
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd,write_smd,weights
z=zipfile.ZipFile('/home/user/studies/scifi_citizens_v4_female/scifi_citizens_v4_female_study_sources.zip');zn=z.namelist();roster=json.loads((R/'ROSTER.json').read_text());maps={};provenance=[]

def decode(raw):
 w,h=struct.unpack_from('<HH',raw,16);fmt=struct.unpack_from('<I',raw,52)[0]
 if fmt in [13,14,15,20]:
  pixel='DXT1' if fmt in [13,20] else 'DXT3' if fmt==14 else 'DXT5';buf=io.BytesIO();Image.new('RGBA',(w,h)).save(buf,format='DDS',pixel_format=pixel);size=((w+3)//4)*((h+3)//4)*(8 if fmt in [13,20] else 16);return Image.open(io.BytesIO(buf.getvalue()[:128]+raw[-size:])).convert('RGBA')
 modes={0:('RGBA','RGBA',4),1:('RGBA','ABGR',4),2:('RGB','RGB',3),3:('RGB','BGR',3),12:('RGBA','BGRA',4),5:('L','L',1),6:('LA','LA',2)}
 if fmt not in modes:raise RuntimeError(('VTF format',fmt,w,h))
 mode,rawmode,b=modes[fmt];return Image.frombytes(mode,(w,h),raw[-w*h*b:],'raw',rawmode).convert('RGBA')

for row in roster:
 qc=(R/row['qc']).read_text();dirs=[p.replace('\\','/').strip('/')+'/' for p in re.findall(r'\$cdmaterials\s+"([^"]+)"',qc)];d=read_smd(R/row['head']);mm={}
 for mat in sorted({m for m,t in d['triangles']}):
  eye='eyeball' in mat;item={'eye':eye,'image':None,'original_material':mat};raw=None;origin=None
  if not eye:
   matches=[]
   for dr in dirs:matches += [n for n in zn if n.lower().endswith('/materials/'+dr.lower()+mat.lower()+'.vmt')]
   if matches:
    vmt=z.read(matches[0]).decode(errors='replace');base=re.search(r'\$basetexture"?\s+"?([^"\s]+)',vmt,re.I)
    if base:
     path=base[1].replace('\\','/').lower().strip('/')+'.vtf';files=[n for n in zn if n.lower().endswith('/materials/'+path)]
     if files:raw=z.read(files[0]);origin=files[0]
   if raw is None and row['id']=='male_04' and mat=='eric_facemap':item['image']='decoded/810a95d40fef9c16.png';origin='V01 exact approved staged male04 face image'
   if raw is None and mat in ['mike_facemap','erdim_facemap']:
    fname='mike_facemap.vtf' if mat=='mike_facemap' else 'erdim_cylmap.vtf';p=Path('/home/user/forces_source/army/Groennerland Wehrmacht/materials/models/faces')/fname;raw=p.read_bytes();origin=str(p)
   if raw is None and not item['image']:
    # Shared mouth maps already decoded in the previous portable source.
    if 'mouth' in mat:item['image']='decoded/a3160065f1a65df6.png';origin='V01 shared source mouth image'
    else:raise RuntimeError(('Missing head material',row['id'],mat,matches))
   if raw is not None:
    name=hashlib.sha256(raw).hexdigest()[:18]+'.png';p=R/'decoded'/name
    if not p.exists():decode(raw).save(p)
    item['image']='decoded/'+name
  mm[mat]=item;provenance.append({'model':row['id'],'material':mat,'origin':origin,'preview_image':item['image'],'eye_procedural':eye})
 row['eyes']={}
 for name,bone,x,y,zz,mat in re.findall(r'eyeball\s+"([^"]+)"\s+"([^"]+)"\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+"([^"]+)"',qc):row['eyes'][mat]=[float(x),float(y),float(zz)]
 maps[row['id']]=mm
(R/'ROSTER.json').write_text(json.dumps(roster,indent=2));(R/'HEAD_MATERIALS.json').write_text(json.dumps(maps,indent=2));(R/'HEAD_PROVENANCE.json').write_text(json.dumps(provenance,indent=2))

# Replace only the lower 4.4 source units of the female tunic with a continuous
# loft joined to its actual z=37 section: no covering plate over the slit.
d=read_smd(R/'assets/f_tunic.smd');cut=37.;segments=[];new=[]
def interp(a,b,t):
 v=[str(a[0])]+[str(float(a[k])*(1-t)+float(b[k])*t) for k in range(1,9)];w={}
 for i,x in weights(a):w[i]=w.get(i,0)+x*(1-t)
 for i,x in weights(b):w[i]=w.get(i,0)+x*t
 w=sorted(w.items(),key=lambda p:-p[1])[:3];tot=sum(x for i,x in w);v += [str(len(w))]+[s for i,x in w for s in (str(i),str(x/tot))];return v
for m,tri in d['triangles']:
 out=[];cross=[]
 for j,a in enumerate(tri):
  b=tri[(j+1)%3];za=float(a[3]);zb=float(b[3]);ina=za>=cut;inb=zb>=cut
  if ina:out.append(a.copy())
  if ina!=inb:
   p=interp(a,b,(cut-za)/(zb-za));p[3]=str(cut);out.append(p);cross.append(p)
 if len(cross)==2:segments.append(cross)
 for k in range(1,len(out)-1):new.append((m,[out[0],out[k],out[k+1]]))

def key(v):return tuple(round(float(x),4) for x in v[1:4])
pts={};adj={}
for a,b in segments:
 ka,kb=key(a),key(b);pts[ka]=a;pts[kb]=b
 if ka!=kb:adj.setdefault(ka,set()).add(kb);adj.setdefault(kb,set()).add(ka)
seen=set();comps=[]
for a in adj:
 if a in seen:continue
 comp=set();todo=[a]
 while todo:
  b=todo.pop()
  if b in comp:continue
  comp.add(b);seen.add(b);todo+=list(adj[b]-comp)
 comps.append(comp)
main=max(comps,key=len);assert all(len(adj[k])==2 for k in main),[(k,len(adj[k])) for k in main if len(adj[k])!=2]
ring=[min(main)];prev=None
while True:
 nxt=next(k for k in adj[ring[-1]] if k!=prev)
 if nxt==ring[0]:break
 prev=ring[-1];ring.append(nxt)
 assert len(ring)<=len(main)
assert len(ring)==len(main)
# Circular order; correct outside winding established from signed XY area.
area=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(ring,ring[1:]+ring[:1]))
if area<0:ring.reverse()
levels=5;rings=[]
for j in range(levels+1):
 t=j/levels;row=[]
 for k in ring:
  v=pts[k].copy();v[1]=str(float(v[1])*(1+.016*t));v[2]=str(float(v[2])*(1+.014*t));v[3]=str(cut+(32.6-cut)*t);v[8]=str(float(v[8])-.16*t);row.append(v)
 rings.append(row)
for j in range(levels):
 for i in range(len(ring)):
  q=(i+1)%len(ring);a,b,c,e=rings[j][i],rings[j+1][i],rings[j+1][q],rings[j][q]
  new.extend([('female_tunic',[a,b,c]),('female_tunic',[a,c,e])])
d['triangles']=new;write_smd(R/'assets/f_tunic_closed.smd',d)
(R/'HEM_EDIT.json').write_text(json.dumps({'method':'remove original lower section and stitch a continuous loft to actual cross-section; no overlay','cut_z_su':cut,'hem_z_su':32.6,'cross_section_components':list(map(len,comps)),'joined_main_ring_vertices':len(ring),'new_faces':levels*len(ring)*2,'source_untouched':'assets/f_tunic.smd','output':'assets/f_tunic_closed.smd'},indent=2));print('PREPARED',len(roster),'heads; closed female hem',len(ring),'ring vertices')
