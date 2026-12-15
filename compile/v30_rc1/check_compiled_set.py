"""Check real Source binary companions; never fabricates or publishes model files."""
from pathlib import Path
import argparse,struct,json,hashlib,sys
p=argparse.ArgumentParser();p.add_argument('mdl',type=Path);p.add_argument('--log',type=Path,required=True);p.add_argument('--out',type=Path);a=p.parse_args();mdl=a.mdl;errors=[];files=[]
def inspect(path,magic,checksum_offset):
 if not path.is_file():errors.append('Missing companion: '+str(path));return None
 b=path.read_bytes()
 if len(b)<checksum_offset+4:errors.append('Truncated file: '+str(path));return None
 if magic and b[:4]!=magic:errors.append('Wrong magic: '+str(path))
 chk=struct.unpack_from('<I',b,checksum_offset)[0];files.append({'file':str(path),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'checksum':chk});return chk
m=inspect(mdl,b'IDST',8);v=inspect(mdl.with_suffix('.vvd'),b'IDSV',8);x=inspect(mdl.with_suffix('.dx90.vtx'),None,16)
if m is not None and (v!=m or x!=m):errors.append('MDL/VVD/VTX build checksums mismatch')
if mdl.with_suffix('.phy').exists():
 ph=inspect(mdl.with_suffix('.phy'),None,12)
 if ph!=m:errors.append('PHY build checksum mismatch')
if mdl.is_file():
 b=mdl.read_bytes()
 if len(b)>=80:
  version=struct.unpack_from('<I',b,4)[0];declared=b[12:76].split(b'\0')[0].decode('ascii',errors='replace');size=struct.unpack_from('<I',b,76)[0]
  if size!=len(b):errors.append('MDL declared length does not match file size')
 else:version=None;declared=None;errors.append('Truncated MDL header')
else:version=None;declared=None
if not a.log.is_file():errors.append('Compiler log absent')
else:
 log=a.log.read_text(errors='replace')
 if not log.strip():errors.append('Compiler log empty')
 if re_error:=__import__('re').search(r'(?im)^\s*(?:ERROR|FATAL)\b',log):errors.append('Compiler log reports an error')
r={'status':'BINARY_COMPANIONS_CONSISTENT_NOT_RUNTIME_ACCEPTED' if not errors else 'BINARY_CHECK_FAILED','errors':errors,'mdl_version':version,'declared_modelname':declared,'files':files,'compiler_log':str(a.log),'runtime_accepted':False,'author_accepted':False,'release_ready':False,'limitations':'Log presence and binary consistency do not prove compiler provenance, material resolution, animation, flex, physics or in-engine behavior.'}
text=json.dumps(r,indent=2);print(text)
if a.out:a.out.write_text(text)
sys.exit(1 if errors else 0)
