"""Deterministic metric track centre lines/ports and conservative vehicle envelope checks.
No claim of native game physics or working switches. No right-angle guideway forks.
"""
import math,json
from pathlib import Path
Q=Path('/var/tmp/gr_train_v06');Q.mkdir(exist_ok=True)
mods={}
def make(name,L,k0=0,k1=None,p0=0,p1=None,kind='straight',radius=None,turn=None):
 k1=k0 if k1 is None else k1;p1=p0 if p1 is None else p1;n=max(4,math.ceil(L/.5));ds=L/n;x=y=z=yaw=0;pts=[]
 for i in range(n+1):
  t=i/n;s=i*ds;h=t*t*t*(10+t*(-15+6*t));pitch=p0+(p1-p0)*h;k=k0+(k1-k0)*t
  pts.append([x,y,z,yaw,pitch,k])
  if i<n:
   tm=(i+.5)/n;hm=tm**3*(10-15*tm+6*tm*tm);pm=p0+(p1-p0)*hm;km=k0+(k1-k0)*tm;ym=yaw+km*ds/2
   x+=ds*math.cos(pm)*math.cos(ym);y+=ds*math.cos(pm)*math.sin(ym);z+=ds*math.sin(pm);yaw+=km*ds
 row={'name':name,'kind':kind,'length_m':L,'points':pts,'ports':{'in':{'position':pts[0][:3],'yaw':pts[0][3],'pitch':pts[0][4],'curvature':pts[0][5]},'out':{'position':pts[-1][:3],'yaw':pts[-1][3],'pitch':pts[-1][4],'curvature':pts[-1][5]}},'radius_m':radius,'direction':turn};mods[name]=row;return row
for L in [12,24]:make('straight_'+str(L)+'m',L)
make('expansion_0p5m',.5,kind='expansion_joint')
for R in [600,1200]:
 for sign,side in [(1,'L'),(-1,'R')]:
  for angle in [1.5,3]:make('arc_R%d_%s_%sdeg'%(R,side,str(angle).replace('.','p')),R*math.radians(angle),sign/R,kind='circular_arc',radius=R,turn=side)
  make('transition_in_R%d_%s_24m'%(R,side),24,0,sign/R,kind='clothoid_entry',radius=R,turn=side)
  make('transition_out_R%d_%s_24m'%(R,side),24,sign/R,0,kind='clothoid_exit',radius=R,turn=side)
G=math.atan(.02)
for sign,label in [(1,'up'),(-1,'down')]:
 make('grade_entry_2pct_'+label,24,p0=0,p1=sign*G,kind='vertical_transition')
 make('grade_constant_2pct_'+label,24,p0=sign*G,kind='constant_grade')
 make('grade_exit_2pct_'+label,24,p0=sign*G,p1=0,kind='vertical_transition')
make('crest_2pct_48m',48,p0=G,p1=-G,kind='vertical_crest')
make('sag_2pct_48m',48,p0=-G,p1=G,kind='vertical_sag')
# Stateful MONORAIL transfer switch. Only ONE beam route exists in each selectable state.
# Gentle 180m transition is intentionally long for a45m locomotive, not a compactY rail intersection.
sw={}
for sign,label in [(1,'L'),(-1,'R')]:
 name='switch_route_'+label;L=180;n=360;ds=L/n;x=y=yaw=0;pts=[];R=1350
 for i in range(n+1):
  s=i*ds;k=sign/R*min(1,s/24,(L-s)/24);pts.append([x,y,0,yaw,0,k])
  if i<n:
   sm=(i+.5)*ds;km=sign/R*min(1,sm/24,(L-sm)/24);a=yaw+km*ds/2;x+=ds*math.cos(a);y+=ds*math.sin(a);yaw+=km*ds
 sw[label]={'length_m':L,'points':pts,'ports':{'in':{'position':pts[0][:3],'yaw':0,'pitch':0,'curvature':0},'out':{'position':pts[-1][:3],'yaw':pts[-1][3],'pitch':0,'curvature':0}},'minimum_design_radius_m':R}
# Compose paths with exact port transforms, including vertical pitch.
def transform(row,start):
 # horizontal/vertical bank-free frame, generated path has independently specified grade.
 x0,y0,z0,yaw,pitch=start;c=math.cos(yaw);s=math.sin(yaw);cp=math.cos(pitch);sp=math.sin(pitch);out=[]
 for x,y,z,a,p,k in row['points']:
  xx=x*cp-z*sp;zz=x*sp+z*cp;out.append([x0+c*xx-s*y,y0+s*xx+c*y,z0+zz,yaw+a,pitch+p,k])
 return out
# Assembly uses incremental yaw but not additive pitch: use incoming grade row already in world horizontal frame.
def assemble(names):
 allpts=[];ports=[];x=y=z=yaw=0
 for name in names:
  row=mods[name];c=math.cos(yaw);s=math.sin(yaw);pts=[[x+c*a-s*b,y+s*a+c*b,z+zz,yaw+aa,pp,kk] for a,b,zz,aa,pp,kk in row['points']]
  if allpts:
   a=allpts[-1];b=pts[0];ports.append({'position_error_m':math.dist(a[:3],b[:3]),'yaw_error_rad':abs(a[3]-b[3]),'pitch_error_rad':abs(a[4]-b[4]),'curvature_error_per_m':abs(a[5]-b[5])})
  allpts.extend(pts if not allpts else pts[1:]);x,y,z,yaw=pts[-1][:4]
 return {'modules':names,'points':allpts,'join_checks':ports}
routes={
 'gentle_left':assemble(['straight_24m','transition_in_R600_L_24m']+['arc_R600_L_3deg']*5+['transition_out_R600_L_24m','straight_24m']),
 'gentle_S':assemble(['straight_12m','transition_in_R1200_L_24m','arc_R1200_L_1p5deg','transition_out_R1200_L_24m','straight_24m','transition_in_R1200_R_24m','arc_R1200_R_1p5deg','transition_out_R1200_R_24m','straight_12m']),
 'up_and_level':assemble(['straight_12m','grade_entry_2pct_up','grade_constant_2pct_up','grade_constant_2pct_up','grade_exit_2pct_up','straight_12m']),
 'crest_demo':assemble(['grade_entry_2pct_up','crest_2pct_48m','grade_exit_2pct_down'])}
for name,r in routes.items():
 for j in r['join_checks']:assert max(j.values())<1e-8,(name,j)
# Four locomotive cassettes require BOTH yaw pivots AND transverse secondary travel.
xs=[-13.534,-4.556,4.556,13.534];R=600;ys=[R-math.sqrt(R*R-x*x) for x in xs];offset=(max(ys)+min(ys))/2;motions=[{'cassette_x_m':x,'yaw_deg':math.degrees(math.asin(x/R)),'required_transverse_m':y-offset} for x,y in zip(xs,ys)]
# New rolling stock uses two pivot bogies; symmetric chord geometry and body overhangs measured analytically.
def envelope(length,halfwidth,pivot_spacing,radius):
 b=pivot_spacing/2;centre=radius-math.sqrt(radius*radius-b*b);end=radius-math.sqrt(radius*radius-(length/2)**2)
 return {'radius_m':radius,'body_center_inward_offset_m':centre,'end_relative_to_center_m':end-centre,'conservative_lateral_half_envelope_m':halfwidth+max(centre,abs(end-centre)),'bogie_yaw_deg':math.degrees(math.asin(b/radius))}
qa={'metric_units':True,'guideway_top_z':0,'beam_running_width_m':2,'beam_max_flange_width_m':2.4,'beam_depth_m':1.8,'horizontal_standard_radius_m':600,'horizontal_gentle_radius_m':1200,'horizontal_transition_length_m':24,'grade_max_percent':2,'vertical_transition_length_m':24,'vertical_crest_sag_length_m':48,'vertical_minimum_equivalent_radius_m_approx':24/(1.875*G),'normal_track_centers_m':12,'switch_span_m':180,'switch_diverge_port':sw['L']['ports']['out'],'switch_span_reason':'No compact Y intersection: full-span segmented selectable guideway, one active route only. Large switch must be placed as an assembly.','switch_has_working_game_logic':False,'switch_states_mutually_exclusive':True,'all_example_joins_match_position_yaw_pitch_curvature':True,'module_count_excluding_switches_and_piers':len(mods),'loco_existing_rigid_prop_curve_compatible':False,'loco_articulation_required':{'body_datum_lateral_offset_at_R600_m':offset,'cassette_adjustments':motions,'design_transverse_secondary_travel_each_side_m':.12,'yaw_pivot_design_deg':3,'pitch_pivot_design_deg':3,'design_vertical_suspension_travel_each_side_m':.15,'implemented_in_original_v05':False,'note':'R600 routes require a yaw/pitch pivot and transverse secondary compliance on the four drive cassettes; existing static V05 is NOT certified for curved paths. Articulated preview only, not Lua/physics.'},'envelopes':{'loco':envelope(45.02,3.80,27.068,600),'wagon':envelope(32.30,3.35,21.2,600),'platform':envelope(29.80,3.45,19.2,600)},'source_compiled':False,'game_collision_tested':False}
maxenv=max(x['conservative_lateral_half_envelope_m'] for x in qa['envelopes'].values());qa['two_track_conservative_clear_gap_at_12m_m']=12-2*maxenv;assert qa['two_track_conservative_clear_gap_at_12m_m']>3
for k in ['L','R']:
 assert abs(sw[k]['ports']['out']['position'][1])>10
(Q/'TRACK_MODULES.json').write_text(json.dumps(mods,separators=(',',':')));(Q/'EXAMPLE_ROUTES.json').write_text(json.dumps(routes,separators=(',',':')));(Q/'SWITCH_ROUTES.json').write_text(json.dumps(sw,separators=(',',':')));(Q/'NETWORK_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print(json.dumps(qa,indent=2))
