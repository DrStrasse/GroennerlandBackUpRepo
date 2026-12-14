"""Download selected real backup payloads and compare SHA256, without logging auth URLs/headers."""
import json,subprocess,urllib.request,hashlib,time
from pathlib import Path
from run_github_backup import SSH,ENV,REPO,ROOT
m=json.loads((ROOT/'backup/FULL_BACKUP_MANIFEST.json').read_text());records={r['path']:r for r in m['files']}
paths=['design/v06/human_office.blend','design/v06/human_parade.blend','design/v05/cyborg_parade.blend','forces_output/cwtc/cwtc_workbench.blend']
p=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=ENV,capture_output=True,text=True,check=True);a=json.loads(p.stdout);href=a['href'].rstrip('/')
assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'}
headers=dict(a.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'})
body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':records[x]['sha256'],'size':records[x]['bytes']} for x in paths]}).encode()
req=urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST');response=json.load(urllib.request.urlopen(req,timeout=60));objects={r['oid']:r for r in response['objects']};out=[]
for path in paths:
 r=records[path];o=objects[r['sha256']];assert not o.get('error');action=o['actions']['download'];assert action['href'].startswith('https://')
 req=urllib.request.Request(action['href'],headers=action.get('header',{}));h=hashlib.sha256();size=0
 with urllib.request.urlopen(req,timeout=120) as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b''):size+=len(chunk);h.update(chunk)
 assert h.hexdigest()==r['sha256'] and size==r['bytes'],path+' restoration checksum mismatch'
 out.append({'path':path,'bytes':size,'sha256':h.hexdigest(),'verified_remote_payload':True});print('REMOTE_PAYLOAD_SHA256_OK',path,size,flush=True)
(ROOT/'backup/RESTORE_SAMPLE_VERIFICATION.json').write_text(json.dumps({'repository':REPO,'verified_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'samples':out},indent=2));print('RESTORE_SAMPLES_VERIFIED',len(out),flush=True)
