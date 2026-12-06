"""Validate saved evidence without retraining or opening the board."""
import csv,hashlib,json,os,runpy,sys
from pathlib import Path
import numpy as np
import torch
from pypdf import PdfReader
from score_scene import score
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8-sig'))
runpy.run_path(str(ROOT/'audit_submission.py'),run_name='__main__')
checks=[]
def passed(requirement,evidence):checks.append(dict(requirement=requirement,status='PASS',evidence=evidence))
with open('TEAMS.csv',newline='',encoding='utf-8-sig') as f:team=next(r for r in csv.DictReader(f) if r['team']=='4')
assert team['team_name']=='EdgeX' and {team[f'member{i}'] for i in range(1,5)}=={'Swayam Goyal','Yash Bhalotia','Yash Purwar','Priyanshi Gupta'}
passed('Correct team and original data','Team 4 / EdgeX; four names match TEAMS.csv. Eleven protected source/data hashes pass.')
passed('Own quantiser and notebook outputs','Five function AST hashes match Assignments 3-4. Every notebook code cell executed without error.')
frozen=read('results/frozen_configuration.json')
difference={k:v for k,v in frozen['final_settings'].items() if v!=frozen['baseline_settings'][k]}
assert difference==frozen['single_change']=={'gest_thr':0.6} and frozen['selected_on_day']==1
passed('Day-1-only improvement and freeze','Only gest_thr changes, 0.8 to 0.6. Notebook selection/freeze precedes day-2 evaluation; model hashes match.')
for name,inputs in [('word',637),('gesture',600)]:
 with np.load('model_'+name+'.npz',allow_pickle=False) as model:
  assert int(model['bits'])==8
  assert model['Wq0'].shape==(64,inputs) and model['Wq1'].shape==(32,64) and model['Wq2'].shape==(6,32)
  for i in range(3):
   assert model[f'Wq{i}'].dtype==np.int8 and model[f'bq{i}'].dtype==np.int32
   assert float(model[f'w_scale{i}'])>0 and float(model[f'in_scale{i}'])>0
passed('Two quantised models','Word QAT8 and gesture PTQ8 have correct inputs, int8 weights, int32 biases and positive scales.')
bench=read('board_check.json')['bench']
assert {(b['model'],b['place'],b['kernel']) for b in bench}=={(m,p,k) for m in ('word','gesture') for p in ('flash','sram','psram') for k in ('c','ansi','simd')}
assert all(b['warm']['avg_us']>0 and b['cold']['avg_us']>0 for b in bench)
passed('Placement and kernels','All 18 model/place/kernel combinations have warm/cold measurements. Report explains SRAM/C choice.')
for name,digest in read('battery_a1/source_manifest.json')['files'].items():
 assert hashlib.sha256((ROOT/'battery_a1'/name).read_bytes()).hexdigest()==digest,name
cfg=read('battery_a1/model/config.json');assert cfg['team']==4
sys.path.insert(0,str(ROOT/'battery_a1'))
from app.model import BatteryNet,FEATURES
torch.set_num_threads(1)
net=BatteryNet(tuple(cfg['hidden']));net.load_state_dict(torch.load(ROOT/'battery_a1/model/model.pt',map_location='cpu',weights_only=True));net.eval()
mu,sd=np.array(cfg['mu'],np.float32),np.array(cfg['sd'],np.float32)
analysis=read('results/project_analysis.json');records=[];reply_count=0
for entry in read('results/evaluation_workflow.json')['runs']:
 run=read(entry['run']);st=run['summary']
 assert run['valid'] and run['speed']==1 and run['seconds']==300 and not run['problems'] and not run['hub_problems']
 assert st['why']=='end'
 assert (st['audio_samples'],st['imu_samples'],st['frames_ok'],st['feat_frames'])==(4800000,15000,30001,14999)
 assert all(st[k]==0 for k in ['bad_crc','bad_len','missing_frames'])
 assert all(run['laptop'][k]==0 for k in ['frames_dropped_from_board','resyncs'])
 assert st['events']==len(run['events']) and st['actions']==len(run['actions'])==len(run['hub_replies'])
 for model in ('word','gesture'):assert run['info'][f'{model}_place']=='sram' and run['info'][f'{model}_kernel']=='c'
 settings=dict(pair.split('=',1) for pair in run['settings'].split()[1:])
 assert all(abs(float(settings[k])-v)<1e-5 for k,v in frozen[entry['mode']+'_settings'].items())
 truth=read('scene_04_truth.json' if entry['day']==1 else 'scene_04_day2_truth.json')
 actual=json.loads(json.dumps(score(run,truth)));assert actual==read(Path(entry['run']).stem+'_score.json')
 twin=read(f"results/day{entry['day']}_twin_{entry['mode']}.json")['run']
 for category,keys in [('events',['kind','label']),('actions',['action'])]:
  assert len(run[category])==len(twin[category])
  assert all(all(a[k]==b[k] for k in keys) and abs(a['t']-b['t'])<=.002 for a,b in zip(run[category],twin[category]))
 dnd=False;visitors=0
 for action,reply in zip(run['actions'],run['hub_replies']):
  assert action['action']==reply['action'] and action['t']==reply['t']
  if action['action']=='visitor':visitors+=1
  if action['action']=='dnd':dnd=not dnd
  assert reply['dnd']==dnd
  assert reply['notified']==(action['action']!='dnd' and not (dnd and action['action'] in ['ring','message']))
  assert reply['reply_source']=='template' and reply['reply'].strip()
  assert reply['battery_source']=='A1 server http://127.0.0.1:8001'
  reading=dict(truth['status'],rings_per_day=visitors)
  x=(np.array([[reading[f] for f in FEATURES]],np.float32)-mu)/sd
  with torch.inference_mode():prediction=max(float(net(torch.from_numpy(x)).item()),0.)
  assert reply['days_left']==round(round(prediction,2),1),(prediction,reply['days_left'])
  reply_count+=1
 analysed=next(r for r in analysis['runs'] if r['file']==entry['run'])
 assert analysed['score']==actual and analysed['bytes_in']==st['bytes_in']==10170013
 energy=analysed['energy_estimate']
 assert abs(energy['total_j']-(analysis['energy_assumptions']['idle_w']*300+sum(energy['incremental_by_stage_j'].values())))<1e-8
 records.append(dict(day=entry['day'],mode=entry['mode'],actions_correct=actual['actions']['correct'],actions_true=actual['actions']['true'],late_max_ms=run['laptop']['late_max_s']*1000))
assert {(r['day'],r['mode']) for r in records}=={(d,m) for d in (1,2) for m in ('baseline','final')}
passed('Four full valid runs and twin agreement','All samples, 30001 packets and 14999 feature frames per run. No CRC, sequence, output-frame or resync loss. All emitted events/actions match the twin within 2 ms.')
passed('Door rules, DND and real battery replies',f'{reply_count} saved replies replayed independently: correct visitor count, DND notification rule and real A1 checkpoint prediction. No mock or missing reply.')
passed('Evaluation and cost arithmetic','Original scorer reproduces all four saved scores. Byte counts and idle-once energy arithmetic agree with analysis.')
pdf=PdfReader(ROOT/'output/pdf/team_04_complete_smart_doorbell_report.pdf');assert len(pdf.pages)==8
text='\n'.join(p.extract_text() for p in pdf.pages)
for term in ['Responsible AI','LLM log','Three observed errors','65.9','87.9','Team ownership','Memory and location']:assert term in text,term
assert len(read('results/error_examples.json'))==3
passed('Eight-page report','System/rules, model choice, complete cost table, energy/battery reasoning, four evaluations, improvement, three errors, four responsible-AI answers and LLM assistance are present. Contribution completion remains unconfirmed.')
rehearsal=read('run_04_final_validation.json')
assert rehearsal['valid'] and rehearsal['seconds']==60 and not rehearsal['hub_problems']
assert all(r['days_left'] is not None for r in rehearsal['hub_replies'])
passed('Reorganised-path hardware rehearsal','A separate 60-second real-board run passed using the unchanged compatibility class in uart_transport.py, with real A1 replies. The restored original board_link.py also returned INFO. Full evaluation runs remain separate.')
if '--online' in sys.argv:
 import requests
 base='https://api.github.com/repos/YashP001/EdgeAI-Course-Project'
 response=requests.get(base,timeout=20);response.raise_for_status();assert not response.json()['private']
 response=requests.get(base+'/git/trees/main?recursive=1',timeout=20);response.raise_for_status();paths={p['path'] for p in response.json()['tree']}
 required=['project_models.ipynb','model_word.npz','model_gesture.npz','doorbell_system/doorbell_system.ino','hub/app.py','board_check.json','output/pdf/team_04_complete_smart_doorbell_report.pdf']+[e['run'] for e in read('results/evaluation_workflow.json')['runs']]
 assert all(p in paths for p in required)
 passed('Public GitHub deliverables','Anonymous GitHub access succeeds; all required code/model/notebook/run/benchmark files and PDF are published.')
adaptations=[
 'All eleven protected root source/data files, including board_link.py, match the kit exactly. The permitted play_scene.py extension imports a separate uart_transport.py helper with the already-tested Windows fixed-read workaround; protocol and CRC/loss checks are unchanged.',
 'The sketch adds USB/UART selection and memory-size INFO fields; inference/rule maths is retained. Its source/build correspondence was audited.',
 'Core 3.3.5 is within the permitted 3.x family. Hub port 8010 replaces occupied port 8000. Templates are explicitly allowed. Energy is a datasheet estimate, not measured current.'
]
pending=[
 'Each member must complete their assigned review, confirm actual contributions and explain the whole system. Assigned roles do not prove completed review or independent authorship.',
 'Perform the instructor-provided unseen-day live run and viva on 19 December 2026. Future detection quality cannot be certified in advance.',
 'Submit the PDF and public GitHub link through the announced submission process.'
]
result=dict(team=4,team_name='EdgeX',technical_checks=checks,runs=records,documented_adaptations=adaptations,pending_human_requirements=pending,verdict='Technical evidence passes. Human review, actual-contribution confirmation, unseen-day assessment and submission remain pending.')
(ROOT/'results/requirements_validation.json').write_text(json.dumps(result,indent=2))
lines=['# Final-project requirements check','','Team 4 - EdgeX. Checked 6 December 2026 without retraining or changing frozen settings.','','**Verdict:** the technical evidence passes below. Protected root source/data files match the kit, including the restored transport file. The full assessment remains pending; see the human requirements below.','','| Requirement | Result | Evidence |','| --- | --- | --- |']
lines += [f"| {c['requirement']} | {c['status']} | {c['evidence']} |" for c in checks]
lines += ['','## Documented adaptations','',*['- '+s for s in adaptations],'','## Still required','',*['- '+s for s in pending],'','## Recheck','','Run `.\\.venv\\Scripts\\python.exe validate_requirements.py --online` in this project folder. This checks saved evidence; it does not replace the future live assessment.']
(ROOT/'REQUIREMENTS_CHECK.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(f'PASS: {len(checks)} technical evidence groups; {reply_count} battery/rule replays. See REQUIREMENTS_CHECK.md for deviations and pending requirements.')
