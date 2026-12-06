"""Reuse Team 4's existing functions and make the day-1-only freeze explicit."""
import ast
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent
nb=json.loads((ROOT/'reference/project_models.ipynb').read_text())
old=json.loads(Path(r'E:\Edgeainew\Assignment3_4\edge_ai_assignment3_4\doorbell_gesture.ipynb').read_text(encoding='utf-8'))
def setcell(i,text): nb['cells'][i]['source']=text.strip().splitlines(keepends=True)
setcell(1,''.join(nb['cells'][1]['source']).replace('TEAM = None','TEAM = 4'))
functions=[]
for i in [8,11,14,20]:
    source=''.join(old['cells'][i]['source'])
    for node in ast.parse(source).body:
        if isinstance(node,ast.FunctionDef) and node.name!='quantise_input':
            functions.append(ast.get_source_segment(source,node))
setcell(3,'\n\n'.join(functions))
setcell(10,''.join(nb['cells'][10]['source']).replace("GEST_METHOD, GEST_BITS = 'qat', 8","GEST_METHOD, GEST_BITS = 'ptq', 8"))
for index,modality,method,bits in [(8,'word','WORD_METHOD','WORD_BITS'),(10,'gesture','GEST_METHOD','GEST_BITS')]:
    text=''.join(nb['cells'][index]['source'])
    text=text.replace(f"f'{{{method}}}{{{bits}}}' if kind == 'int8' else 'float'",
        f"f'team{{TEAM:02d}}_{modality}_{{{method}}}{{{bits}}}' if kind == 'int8' else f'team{{TEAM:02d}}_{modality}_float'")
    setcell(index,text)
setcell(13, '''
# One-factor-at-a-time detection changes, evaluated on day 1 only.
from pathlib import Path
from datetime import datetime, timezone
import hashlib
from doorbell_twin import DEFAULTS
baseline_score=score(base,truth)
candidates=[{field:value} for field,values in {
    'word_thr':(0.60,0.70,0.90,0.95),
    'gest_thr':(0.60,0.70,0.90,0.95),
    'word_need':(1,3), 'gest_need':(3,4),
    'gest_cool':(3.0,4.0)}.items() for value in values]
rows=[]
for patch in candidates:
    measured=score(run_twin(TEAM,'model_word.npz','model_gesture.npz',patch,sc['audio'],sc['imu']),truth)
    a=measured['actions']
    f1=2*a['recall']*a['precision']/max(a['recall']+a['precision'],1e-9)
    rows.append(dict(change=patch,f1=f1,recall=a['recall'],precision=a['precision'],
                     false_wakes_per_hour=measured['false_wakes_per_hour']))
rows.sort(key=lambda r:(r['f1'],r['precision'],-r['false_wakes_per_hour']),reverse=True)
best=rows[0]['change']
model_hashes={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in ['model_word.npz','model_gesture.npz']}
frozen=dict(team=TEAM,selected_on_day=1,model_hashes=model_hashes,
            baseline_settings=DEFAULTS,final_settings=dict(DEFAULTS,**best),single_change=best,
            objective='day1 action F1, then precision, then fewer false wakes',day1_candidates=rows)
freeze_path=Path('results/frozen_configuration.json'); freeze_path.parent.mkdir(exist_ok=True)
if freeze_path.exists():
    previous=json.loads(freeze_path.read_text())
    assert previous['model_hashes']==model_hashes and previous['single_change']==best, 'Frozen configuration changed: do not retune using day 2'
else:
    frozen['frozen_at_utc']=datetime.now(timezone.utc).isoformat()
    freeze_path.write_text(json.dumps(frozen,indent=2))
Path('results/day1_twin_baseline.json').write_text(json.dumps(dict(run=base,score=baseline_score),indent=2))
print('Frozen before opening day 2:',best)
for row in rows[:5]: print(row)
''')
setcell(15,'''
# Load the configuration chosen on day 1; day 2 never participates in selection.
freeze=json.load(open('results/frozen_configuration.json'))
best=freeze['single_change']
if not os.path.exists(f'scene_{TEAM:02d}_day2.npz'):
    subprocess.run([sys.executable,'door_scene.py','--team',str(TEAM),'--day','2'],check=True)
sc2=np.load(f'scene_{TEAM:02d}_day2.npz'); truth2=json.load(open(f'scene_{TEAM:02d}_day2_truth.json'))
for day,scene,reference in [(1,sc,truth),(2,sc2,truth2)]:
    for label,settings in [('baseline',{}),('final',best)]:
        run=run_twin(TEAM,'model_word.npz','model_gesture.npz',settings,scene['audio'],scene['imu'])
        scores=score(run,reference)
        Path(f'results/day{day}_twin_{label}.json').write_text(json.dumps(dict(run=run,score=scores),indent=2))
        print(f'Day {day}, {label}: {settings}'); show(scores)
''')
nb['cells'].insert(11,dict(cell_type='code',metadata={},execution_count=None,outputs=[],source='''
from pathlib import Path
import hashlib
training=dict(team=TEAM,word_method=WORD_METHOD,word_bits=WORD_BITS,
              gesture_method=GEST_METHOD,gesture_bits=GEST_BITS,
              word_train_shape=list(Xw.shape),word_test_shape=list(Xwt.shape),
              gesture_train_shape=list(Xg.shape),gesture_test_shape=list(Xgt.shape),
              word_sha256=hashlib.sha256(Path('model_word.npz').read_bytes()).hexdigest(),
              gesture_sha256=hashlib.sha256(Path('model_gesture.npz').read_bytes()).hexdigest())
Path('results').mkdir(exist_ok=True)
Path('results/training_setup.json').write_text(json.dumps(training,indent=2))
print(json.dumps(training,indent=2))
'''.strip().splitlines(keepends=True)))
(ROOT/'project_models.ipynb').write_text(json.dumps(nb,indent=1),encoding='utf-8')
print('Prepared Team 4 notebook, exact reused functions, single-setting day-1 search and explicit freeze.')
