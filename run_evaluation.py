"""Four real-time board runs, with frozen models/settings and the real A1 hub."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime,timezone
import requests
from serial.tools import list_ports
from score_scene import score
from door_scene import scene_name

ROOT=Path(__file__).resolve().parent
HUB='http://127.0.0.1:8010'

def main():
    frozen=json.loads((ROOT/'results/frozen_configuration.json').read_text())
    for name,digest in frozen['model_hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    differences=[k for k in frozen['baseline_settings'] if frozen['baseline_settings'][k]!=frozen['final_settings'][k]]
    assert differences==list(frozen['single_change']) and len(differences)==1
    ports=[p.device for p in list_ports.comports() if p.vid==0x1A86 and p.pid==0x55D3]
    assert len(ports)==1,ports
    port=ports[0]
    health=requests.get(HUB+'/health',timeout=3).json()
    assert health['a1']=='http://127.0.0.1:8001',health
    assert requests.get('http://127.0.0.1:8001/health',timeout=3).json()['team']==4
    workflow=dict(team=4,started_utc=datetime.now(timezone.utc).isoformat(),port=port,
        hub=HUB,model_hashes=frozen['model_hashes'],runtime=dict(word_place='sram',gesture_place='sram',word_kernel='c',gesture_kernel='c'),
        rationale='C matches the frozen twin arithmetic; SRAM avoids external weight accesses. All four comparisons use identical runtime.',runs=[],complete=False)
    path=ROOT/'results/evaluation_workflow.json'
    def persist(): path.write_text(json.dumps(workflow,indent=2))
    persist()
    for day in [1,2]:
        for mode in ['baseline','final']:
            settings=frozen[mode+'_settings']; tag='frozen_'+mode
            before=set(ROOT.glob('run_*.json'))
            command=[sys.executable,'-u','play_scene.py','--team','4','--port',port,'--day',str(day),
                '--tag',tag,'--hub',HUB,'--speed','1','--word-place','sram','--gesture-place','sram',
                '--word-kernel','c','--gesture-kernel','c','--note',f'Frozen {mode}; only difference is {frozen["single_change"]}',
                '--set',*[f'{k}={v}' for k,v in settings.items()]]
            log=ROOT/f'results/day{day}_board_{mode}.log'
            print('START',day,mode,flush=True)
            with log.open('w',encoding='utf-8') as handle:
                result=subprocess.run(command,cwd=ROOT,stdout=handle,stderr=subprocess.STDOUT)
            made=sorted(set(ROOT.glob('run_*.json'))-before)
            row=dict(day=day,mode=mode,returncode=result.returncode,files=[p.name for p in made])
            workflow['runs'].append(row); persist()
            if result.returncode:
                print(log.read_text(encoding='utf-8')[-2500:],flush=True)
                raise RuntimeError('Board run failed; preserve it and fix infrastructure before continuing')
            assert len(made)==1,made
            run=json.loads(made[0].read_text())
            assert run['valid'] and run['seconds']==300 and run['speed']==1 and not run['hub_problems']
            assert run['laptop']['resyncs']==0
            assert len(run['hub_replies'])==len(run['actions'])
            assert all(r.get('days_left') is not None and 'A1 server' in r.get('battery_source','') for r in run['hub_replies'])
            truth=json.loads((ROOT/f'{scene_name(4,day)}_truth.json').read_text())
            scores=score(run,truth)
            (ROOT/f'{made[0].stem}_score.json').write_text(json.dumps(scores,indent=2))
            row.update(valid=True,score=scores,run=made[0].name); persist()
            print('VALID',day,mode,'actions',scores['actions']['correct'],'/',scores['actions']['true'],flush=True)
    workflow['complete']=True; persist()
    print('ALL FOUR FROZEN BOARD RUNS VALID',flush=True)

if __name__=='__main__': main()
