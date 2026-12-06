"""Analyse completed real runs, without tuning models or settings."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import statistics
import numpy as np
import psutil
from doorbell_twin import Model
from features import features
from team_audio import CLASSES,test_clip_list,get_test_clip
from team_motion import GESTURES,test_list,get_window
from door_scene import scene_name
from score_scene import score

ROOT=Path(__file__).resolve().parent

def main():
    workflow=json.loads((ROOT/'results/evaluation_workflow.json').read_text())
    assert workflow['complete'],'Do not report unfinished evaluations'
    frozen=json.loads((ROOT/'results/frozen_configuration.json').read_text())
    assert len(frozen['single_change'])==1
    analysis=dict(team=4,models={},runs=[],runtime=workflow['runtime'],single_change=frozen['single_change'])
    wm,gm=Model(ROOT/'model_word.npz'),Model(ROOT/'model_gesture.npz')
    wa=[]; wy=[]
    for ident,label in test_clip_list(4):
        raw=features(get_test_clip(4,ident),16000,480,320,512,40,13).astype(np.float32)
        wa.append(int(wm(raw).argmax())); wy.append(CLASSES.index(label))
    ga=[]; gy=[]
    for ident,label in test_list(4):
        ga.append(int(gm(get_window(4,ident,test=True)).argmax())); gy.append(GESTURES.index(label))
    analysis['models']['word']=dict(correct=int(np.sum(np.array(wa)==wy)),total=len(wy),accuracy=float(np.mean(np.array(wa)==wy)),labels=CLASSES)
    analysis['models']['gesture']=dict(correct=int(np.sum(np.array(ga)==gy)),total=len(gy),accuracy=float(np.mean(np.array(ga)==gy)),labels=GESTURES)
    # Datasheet-based proxies, not measured current. Both references keep a CPU active.
    # 240 MHz, radios clock-gated, all peripheral clocks enabled (Table 5-9, Typ2).
    idle_w=3.3*.0659; active_w=3.3*.0879
    analysis['energy_assumptions']=dict(voltage_v=3.3,idle_proxy_ma=65.9,active_proxy_ma=87.9,
        idle_w=idle_w,active_w=active_w,source='https://documentation.espressif.com/esp32-s3_datasheet_en.pdf',
        table='5-9, pages 67-68, 240 MHz Typ2: single-core 32-bit versus 128-bit data access, other core idle',
        interpretation='Polling baseline and heavier-work proxy. No WAITI, light-sleep or deep-sleep state is claimed. Not measured board power; PSRAM, USB bridge, regulator, LEDs and laptop add consumption.')
    stage_keys=[('MFCC','feat_total_us'),('word','word_total_us'),('gesture','gest_total_us'),
                ('rules','detect_total_us'),('sending','send_total_us')]
    for row in workflow['runs']:
        path=ROOT/row['run']; run=json.loads(path.read_text())
        assert run['valid'] and not run['hub_problems'] and run['seconds']==300
        assert run['laptop']['resyncs']==0 and all(r.get('days_left') is not None for r in run['hub_replies'])
        truth=json.loads((ROOT/f'{scene_name(4,row["day"])}_truth.json').read_text())
        measured=score(run,truth)
        twin=json.loads((ROOT/f'results/day{row["day"]}_twin_{row["mode"]}.json').read_text())['run']
        def agreement(kind):
            left=run[kind]; right=twin[kind]
            keys=['kind','label'] if kind=='events' else ['action']
            matches=sum(all(a[k]==b[k] for k in keys) and abs(a['t']-b['t'])<=.002 for a,b in zip(left,right))
            return dict(board=len(left),twin=len(right),matched_in_order_within_2ms=matches)
        st=run['summary']; seconds=run['seconds']
        stages={name:st[key]/1e6 for name,key in stage_keys}
        stages['framing']=max(st['busy_total_us']/1e6-sum(stages.values()),0)
        # Firmware formats bytes_out before sending S; add the validated summary frame.
        summary_payload=' '.join(f'{k}={v}' for k,v in st.items()).encode('ascii')
        outbound=st['bytes_out']+13+len(summary_payload)
        assert st['bytes_out']==27*len(run['events'])+20*len(run['actions'])
        replies=run['hub_replies']
        latency={k:dict(mean=statistics.mean(r['timings_ms'][k] for r in replies),
                       max=max(r['timings_ms'][k] for r in replies)) for k in ['battery','reply','total']}
        latency['decision_to_reply_ms']=dict(mean=statistics.mean(r['from_board_ms'] for r in replies),max=max(r['from_board_ms'] for r in replies))
        energy=dict(idle_j=idle_w*seconds,incremental_by_stage_j={k:v*(active_w-idle_w) for k,v in stages.items()})
        energy['total_j']=energy['idle_j']+sum(energy['incremental_by_stage_j'].values())
        entry=dict(day=row['day'],mode=row['mode'],file=row['run'],score=measured,
            events_agreement=agreement('events'),actions_agreement=agreement('actions'),
            summary=st,stage_seconds=stages,busy_share=st['busy_total_us']/1e6/seconds,
            bytes_in=st['bytes_in'],bytes_out_event_action=st['bytes_out'],bytes_out_including_summary=outbound,
            bytes_out_method='Validated V/C frame counts plus reconstructed S payload length; excludes physical USB packet overhead.',
            latency_ms=latency,energy_estimate=energy,hub_replies=len(replies),
            visitors=sum(a['action']=='visitor' for a in run['actions']),held=sum(not r['notified'] and r['action'] in ['ring','message'] for r in replies),
            battery_first=replies[0]['days_left'],battery_last=replies[-1]['days_left'],
            laptop_wall_s=run['laptop']['wall_s'],late_max_s=run['laptop']['late_max_s'])
        analysis['runs'].append(entry)
    # Report compiler symbol sizes; dynamic pipeline buffers are requested sizes.
    nm=Path.home()/'AppData/Local/Arduino15/packages/esp32/tools/esp-x32/2511/bin/xtensa-esp32s3-elf-nm.exe'
    text=subprocess.check_output([str(nm),'-S','-C','--size-sort',str(ROOT/'build/trained/doorbell_system.ino.elf')],text=True)
    symbols=[]
    for line in text.splitlines():
        m=re.match(r'([0-9a-f]+)\s+([0-9a-f]+)\s+([bBdD])\s+(.*)',line)
        if m and (any(key in m[4] for key in ['::bufA','::bufB','cmdStream(Stream&)::buf']) or m[4] in ['feat','fbuf','wordWin','gestWin','wordRun','gestRun','crcTable','st','S','door','wordDet','gestDet']):
            symbols.append(dict(symbol=m[4],bytes=int(m[2],16),address=m[1],region='internal SRAM'))
    analysis['memory']=dict(compiler_symbols=symbols,feature_heap_requested_bytes=52452,
        feature_heap_location='General malloc heap; 41120-byte mel table is expected in PSRAM from the 4096-byte allocator threshold. Pointer regions were not instrumented.',
        uart_rx_requested_bytes=32768,benchmark_eviction_psram_bytes=262144,
        shared_activation_reserved_bytes=sum(s['bytes'] for s in symbols if '::bufA' in s['symbol'] or '::bufB' in s['symbol']))
    processes=[]
    for p in psutil.process_iter(['pid','cmdline','memory_info']):
        args=p.info['cmdline'] or []
        if 'uvicorn' in args and ('app.main:app' in args or 'hub.app:app' in args):
            processes.append(dict(kind='battery' if 'app.main:app' in args else 'hub',pid=p.pid,rss_bytes=p.info['memory_info'].rss))
    analysis['host_process_rss_snapshot']=processes
    (ROOT/'results/project_analysis.json').write_text(json.dumps(analysis,indent=2))
    print('Analysis saved; board VALID gates, hub battery source, byte accounting and energy assumptions checked.')

if __name__=='__main__': main()
