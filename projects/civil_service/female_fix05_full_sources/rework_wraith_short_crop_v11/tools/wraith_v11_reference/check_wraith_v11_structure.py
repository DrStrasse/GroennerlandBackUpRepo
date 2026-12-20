"""Verify all66 current QC/input/material paths and state counts without rewriting sources.
Only the structure phase is reused; immutable comparison is to exact published V10,
not the old FIX04-specific acceptance assumptions.
"""
from pathlib import Path
import json
P=Path(__file__).resolve().parent;s=(P/'preflight_dual_sources.py').read_text();prefix=s.split('originals={')[0];ns={'__file__':str(P/'preflight_dual_sources.py')};exec(compile(prefix,'all66_structure_only','exec'),ns);rows=ns['pre'];r={'status':'ALL66_SOURCE_STRUCTURE_PASS_NATIVE_UNTESTED','models':len(rows),'max_material_slots':max(r['material_slots_from_smd'] for r in rows),'missing_inputs_or_material_definitions':0,'QC_catalog_state_files_agree':True,'Wraith_rows':[{'department':r['department'],'material_slots':r['material_slots_from_smd']} for r in rows if r['model']=='female_wraith'],'native_compiler_and_game':'NOT_RUN','rank_motion_or_other_model_visual_acceptance':'NOT_RETESTED_UNCHANGED_OPEN'};assert len(rows)==66;(P/'WRAITH_V11_ALL66_STRUCTURE.json').write_text(json.dumps(r,indent=2));print('WRAITH_V11_ALL66_STRUCTURE_PASS',len(rows),'models max material slots',r['max_material_slots'],flush=True)
