exec(open('/home/user/projects/civil_service/female_fix05/audit_headwear_clearance.py').read().split('mods=[m')[0])
for ident in ['female_01','female_04','female_rochelle']:
 head=read_smd(B/'modelsrc'/ident/'common/head.smd');ht=tree(head)
 for fn in ['hat_peaked.smd','hat_cap.smd','hat_beret.smd']:
  hat=read_smd(H/'modelsrc'/ident/'fg'/fn);ov=ht.overlap(tree(hat));pp=[tuple(map(float,v[1:4])) for a,b in ov for v in hat['triangles'][b][1]]
  if pp:print(ident,fn,len(ov),'HATOVERLAPBOUNDS',[(min(p[k] for p in pp),max(p[k] for p in pp)) for k in range(3)],'MATS',sorted(set(hat['triangles'][b][0] for a,b in ov)),flush=True)
