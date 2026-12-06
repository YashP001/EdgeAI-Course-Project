"""One-command offline demo with the frozen Team 4 system and real A1 model."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime
import requests
from serial.tools import list_ports
from door_scene import scene_name

ROOT=Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--day',type=int,default=1)
    ap.add_argument('--port')
    ap.add_argument('--hub-port',type=int,default=8010)
    ap.add_argument('--battery-port',type=int,default=8001)
    ap.add_argument('--tag',default='demo')
    ap.add_argument('--seconds',type=float,help='Short rehearsal only; omit for the full assessed day')
    ap.add_argument('--check',action='store_true',help='Check local artifacts; do not open the board or start services')
    a=ap.parse_args()
    if a.day<1: ap.error('day must be positive')
    if a.seconds is not None and not 0<a.seconds<=300: ap.error('seconds must be in (0, 300]')
    frozen=json.loads((ROOT/'results/frozen_configuration.json').read_text())
    for filename,digest in frozen['model_hashes'].items():
        assert hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()==digest,filename
    a1manifest=json.loads((ROOT/'battery_a1/source_manifest.json').read_text())
    for filename,digest in a1manifest['files'].items():
        assert hashlib.sha256((ROOT/'battery_a1'/filename).read_bytes()).hexdigest()==digest,filename
    assert json.loads((ROOT/'battery_a1/model/config.json').read_text())['team']==4
    if a.check:
        print('Local frozen models and real Team 4 battery model verified. No board access.')
        return
    ports=[p.device for p in list_ports.comports() if p.vid==0x1a86 and p.pid==0x55d3]
    port=a.port or (ports[0] if len(ports)==1 else None)
    if port is None: raise RuntimeError(f'Choose --port; connected CH343 ports: {ports}')
    folder=ROOT/'results'/('system_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    folder.mkdir()
    children=[]; logs=[]
    battery=f'http://127.0.0.1:{a.battery_port}'; hub=f'http://127.0.0.1:{a.hub_port}'
    def health(url):
        try:
            r=requests.get(url+'/health',timeout=.5); r.raise_for_status(); return r.json()
        except requests.RequestException: return None
    def service(name,url,args,env):
        existing=health(url)
        if existing: return existing
        handle=(folder/(name+'.log')).open('w',encoding='utf-8'); logs.append(handle)
        child=subprocess.Popen([sys.executable,'-m','uvicorn',*args,'--host','127.0.0.1'],
            cwd=ROOT,env=env,stdout=handle,stderr=subprocess.STDOUT,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        children.append(child)
        for _ in range(120):
            found=health(url)
            if found: return found
            if child.poll() is not None: raise RuntimeError(f'{name} did not start; see {handle.name}')
            time.sleep(.25)
        raise TimeoutError(name+' startup timed out')
    try:
        env=os.environ.copy(); env.pop('A1_DIR',None)
        env.update(A1_URL=battery,A1_MOCK='0',HUB_LM='none')
        bh=service('battery',battery,['app.main:app','--app-dir','battery_a1','--port',str(a.battery_port)],env)
        assert bh.get('team')==4,bh
        hh=service('hub',hub,['hub.app:app','--port',str(a.hub_port)],env)
        assert hh.get('a1')==battery,hh
        name=scene_name(4,a.day)
        if not (ROOT/(name+'.npz')).exists():
            subprocess.run([sys.executable,'door_scene.py','--team','4','--day',str(a.day)],cwd=ROOT,check=True)
        print(f'TEAM 4 | DAY {a.day} | PORT {port} | HUB {hub}',flush=True)
        command=[sys.executable,'-u','play_scene.py','--team','4','--port',port,'--day',str(a.day),
            '--hub',hub,'--tag',a.tag,'--speed','1','--word-place','sram','--gesture-place','sram',
            '--word-kernel','c','--gesture-kernel','c','--note','Frozen final system; no training or retuning',
            '--set',*[f'{k}={v}' for k,v in frozen['final_settings'].items()]]
        if a.seconds is not None: command += ['--seconds',str(a.seconds)]
        code=subprocess.run(command,cwd=ROOT).returncode
        raise SystemExit(code)
    finally:
        for child in children:
            if child.poll() is None: child.terminate()
        for child in children:
            try: child.wait(timeout=5)
            except subprocess.TimeoutExpired: child.kill(); child.wait()
        for handle in logs: handle.close()

if __name__=='__main__': main()
