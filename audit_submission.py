from pathlib import Path
import json,hashlib,ast,nbformat,re
root=Path('.'); original=json.loads((root/'reference/original_sha256.json').read_text())
protected=['team_audio.py','team_motion.py','speech_pool.npz','features.py','door_scene.py','export_model.py','score_scene.py','board_check.py','requirements.txt','TEAMS.csv','board_link.py']
checks={name:hashlib.sha256((root/name).read_bytes()).hexdigest()==original[name] for name in protected}
assert all(checks.values()),checks
functions=['quantise_tensor','calibrate','quantise','int_forward','fake_quant']
def defs(path):
 nb=nbformat.read(path,as_version=4); result={}
 for c in nb.cells:
  if c.cell_type!='code': continue
  try: tree=ast.parse(c.source)
  except SyntaxError: continue
  for n in tree.body:
   if isinstance(n,ast.FunctionDef) and n.name in functions: result[n.name]=ast.dump(n,include_attributes=False)
 return result
current=defs(root/'project_models.ipynb')
expected=json.loads((root/'results/quantiser_reuse_manifest.json').read_text())['ast_sha256']
assert all(hashlib.sha256(current[n].encode()).hexdigest()==expected[n] for n in functions),'Quantiser AST mismatch'
workflow=json.loads((root/'results/evaluation_workflow.json').read_text()); assert workflow['complete'] and len(workflow['runs'])==4
for entry in workflow['runs']:
 run=json.loads((root/entry['run']).read_text());assert run['valid'] and run['seconds']==300 and not run['hub_problems']
 assert len(run['actions'])==len(run['hub_replies'])
 assert all(r['battery_source']=='A1 server http://127.0.0.1:8001' for r in run['hub_replies'])
frozen=json.loads((root/'results/frozen_configuration.json').read_text())
for filename,digest in frozen['model_hashes'].items():assert hashlib.sha256((root/filename).read_bytes()).hexdigest()==digest
nb=nbformat.read(root/'project_models.ipynb',as_version=4)
assert not any(o.output_type=='error' for c in nb.cells if c.cell_type=='code' for o in c.outputs)
assert all(c.execution_count is not None for c in nb.cells if c.cell_type=='code')
# Arduino adds source-location directives to its copied headers.
build=root/'build/trained/sketch'
if build.exists():
 for name in ['features.h','door_logic.h','mlp.h','word_model.h','gesture_model.h']:
  compiled=(build/name).read_text()
  compiled=re.sub(r'^#line 1 .*\n','',compiled,count=1)
  assert compiled==(root/'doorbell_system'/name).read_text(),name
firmware={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root/'doorbell_system').glob('*')) if p.is_file()}
assert firmware==json.loads((root/'results/uploaded_firmware_sha256.json').read_text()),'Sketch differs from uploaded source manifest'
result=dict(team=4,team_name='EdgeX',protected_original_files=checks,quantiser_functions_exact_ast_match=functions,full_valid_board_runs=4,notebook_code_cells_executed=True,frozen_models_verified=True,sketch_as_uploaded_sha256=firmware)
(root/'results/submission_audit.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
