from pathlib import Path
import argparse,json,hashlib,struct
import numpy as np
from PIL import Image
def vtf(im,normal=False):
 levels=[im.convert('RGBA')];coverage=np.mean(np.array(levels[0])[:,:,3]>107)
 while levels[-1].width>1 or levels[-1].height>1:
  down=levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX)
  if not normal and down.width>=8:
   a=np.array(down);al=a[:,:,3].astype(float);lo,hi=.5,2.
   for _ in range(10):
    mid=(lo+hi)/2
    if np.mean(al*mid>107)<coverage:lo=mid
    else:hi=mid
   a[:,:,3]=np.uint8(np.clip(al*(lo+hi)/2,0,255));down=Image.fromarray(a)
  levels.append(down)
 w,h=im.size;hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,w,h,0x80 if normal else 0x2000,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1)
 return bytes(hd)+b''.join(level.tobytes() for level in reversed(levels))

def main():
 ap=argparse.ArgumentParser(description='Offline Wraith V11 PNG-master to VTF export. No game compiler or network access.');ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--verify-only',action='store_true');args=ap.parse_args();root=args.root.resolve();rows=json.loads((Path(__file__).parent/'TEXTURE_MASTER_MAPPING.json').read_text());errors=[]
 for r in rows:
  source=root/r['png'];dest=root/r['vtf'];data=vtf(Image.open(source),r['normal']);digest=hashlib.sha256(data).hexdigest()
  if args.verify_only:
   if digest!=r['original_working_sha256'] or not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:errors.append(r['vtf'])
  else:
   dest.parent.mkdir(parents=True,exist_ok=True)
   if dest.exists():dest.unlink()
   dest.write_bytes(data)
  print(('VERIFY ' if args.verify_only else 'EXPORTED ')+r['vtf']+' '+digest)
 if errors:raise SystemExit('Mismatch: '+', '.join(errors))
 print('PNG/VTF functional export verified. This is not StudioMDL or GMod acceptance.')
if __name__=='__main__':main()
