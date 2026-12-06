"""Eight-page report using completed, valid board runs only."""
from pathlib import Path
from html import escape
import json
import re
import statistics
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image
from reportlab.graphics.shapes import Drawing,Rect,String,Line
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf'; OUT.mkdir(parents=True,exist_ok=True)

def main():
    A=json.loads((ROOT/'results/project_analysis.json').read_text())
    B=json.loads((ROOT/'board_check.json').read_text())
    F=json.loads((ROOT/'results/frozen_configuration.json').read_text())
    rows=A['runs']; final=next(r for r in rows if r['day']==1 and r['mode']=='final')
    final2=next(r for r in rows if r['day']==2 and r['mode']=='final')
    allruns={r['file']:json.loads((ROOT/r['file']).read_text()) for r in rows}
    width=499
    for name,file in [('Body','arial.ttf'),('Bold','arialbd.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold')
    blue=colors.HexColor('#173f57')
    body=ParagraphStyle('body',fontName='Body',fontSize=9.2,leading=12.5,spaceAfter=7)
    h1=ParagraphStyle('h1',parent=body,fontName='Bold',fontSize=19,leading=23,textColor=blue,spaceAfter=12,keepWithNext=True)
    h2=ParagraphStyle('h2',parent=body,fontName='Bold',fontSize=11,leading=14,textColor=blue,spaceBefore=8,spaceAfter=5,keepWithNext=True)
    cell=ParagraphStyle('cell',parent=body,fontSize=7.7,leading=10,spaceAfter=0)
    story=[]
    def p(text,style=body):
        text=escape(str(text)); text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
        return Paragraph(text,style)
    def para(text): story.append(p(text))
    def title(text): story.append(p(text,h1))
    def heading(text): story.append(p(text,h2))
    def page(): story.append(PageBreak())
    def table(data,widths=None):
        t=Table([[p(v,cell) for v in row] for row in data],colWidths=widths or [width/len(data[0])]*len(data[0]),repeatRows=1,hAlign='LEFT')
        t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e1ecf2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f8fa')]),('GRID',(0,0),(-1,-1),.25,colors.HexColor('#cad6df')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        story.extend([t,Spacer(1,7)])
    def figure(path,w=499):
        from PIL import Image as PILImage
        with PILImage.open(path) as im: x,y=im.size
        story.extend([Image(str(path),width=w,height=w*y/x),Spacer(1,6)])
    def timing(model,kernel,place='sram'):
        return next(r['warm']['avg_us'] for r in B['bench'] if r['model']==model and r['kernel']==kernel and r['place']==place)

    plt.rcParams.update({'font.size':10})
    fig,axes=plt.subplots(1,2,figsize=(9,2.7))
    labels=[f"D{r['day']} {r['mode']}" for r in rows]; x=np.arange(4)
    axes[0].bar(x-.16,[r['score']['actions']['recall'] for r in rows],.32,label='recall')
    axes[0].bar(x+.16,[r['score']['actions']['precision'] for r in rows],.32,label='precision')
    axes[0].set_ylim(0,1.05); axes[0].set_xticks(x,labels,rotation=15); axes[0].legend(fontsize=8)
    axes[0].set_ylabel('Action score'); axes[0].grid(axis='y',alpha=.2)
    axes[1].bar(x,[r['score']['false_wakes_per_hour'] for r in rows],color=['#7697b0','#3c8c72']*2)
    axes[1].set_xticks(x,labels,rotation=15); axes[1].set_ylabel('False wakes / streamed hour'); axes[1].grid(axis='y',alpha=.2)
    fig.tight_layout(); fig.savefig(OUT/'evaluation.png',dpi=170); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,2.5))
    keys=list(final['stage_seconds']); values=[100*final['stage_seconds'][k]/300 for k in keys]
    ax.bar(keys,values,color='#477e9e'); ax.set_ylabel('Share of streamed time (%)'); ax.grid(axis='y',alpha=.2)
    fig.tight_layout(); fig.savefig(OUT/'cost.png',dpi=170); plt.close(fig)

    # PAGE 1
    title('The Complete Smart Doorbell')
    para('AI255TBD Edge AI | Course project | Team 4 - EdgeX | Prepared 6 December 2026')
    para('Priyanshi Gupta | Swayam Goyal | Yash Bhalotia | Yash Purwar')
    para('Final submission: 19 December 2026 - live unseen-day demo, viva, report and GitHub link.')
    heading('One visitor, one complete system')
    drawing=Drawing(499,95)
    for left,head,lines in [(0,'Laptop: outside world',['16 kHz sound + 50 Hz IMU','Team 4 five-minute scene']),
                            (172,'ESP32-S3: doorbell',['MFCC -> two quantised models','Detection -> door rules']),
                            (344,'Laptop: home hub',['Real A1 battery model','DND-aware template reply'])]:
        drawing.add(Rect(left,12,155,76,fillColor=colors.HexColor('#eef4f7'),strokeColor=blue))
        drawing.add(String(left+7,70,head,fontName='Bold',fontSize=9,fillColor=blue))
        for i,line in enumerate(lines): drawing.add(String(left+7,50-i*14,line,fontName='Body',fontSize=7.8))
    drawing.add(Line(155,48,172,48,strokeColor=blue)); drawing.add(Line(327,48,344,48,strokeColor=blue))
    story.append(drawing)
    para('The laptop supplies synthetic inputs; no microphone or motion sensor is attached. Both models, MFCC extraction and the door rules run on one ESP32-S3. Only detections and actions return over USB/UART. The hub calls our real Team 4 Assignment 1 server locally; no mock battery formula or cloud inference is used.')
    table([['Model','Representation / input','Held-out classification','Parameters'],
        ['Words','Our quantiser: QAT8; 49 x 13 MFCCs',f"{A['models']['word']['correct']}/{A['models']['word']['total']} ({100*A['models']['word']['accuracy']:.1f}%)",'43,416 bytes'],
        ['Gestures','Our quantiser: PTQ8; 100 x 6 IMU',f"{A['models']['gesture']['correct']}/{A['models']['gesture']['total']} ({100*A['models']['gesture']['accuracy']:.1f}%)",'41,048 bytes']],[67,175,155,102])
    heading('Decisions and owner notifications')
    para('Wave/knock wakes the door for six seconds. While awake, go rings, on/circle requests a message, stop/off cancels, and shake requests urgent attention. One command closes the wake window. Tilt toggles DND. The hub logs ring/message while DND is on but holds their notifications; urgent always passes through. Words heard while asleep, unknown words and silence do nothing.')
    heading('Chosen operating point')
    para('We train with the five quantiser functions reused from Assignments 3-4. Both models live in internal SRAM and use kernel C. This matches the twin arithmetic and is fast enough; we did not assume ESP-NN confidence scores would be identical. All four board comparisons use this same runtime. Only the gesture confidence threshold changes, from 0.8 to 0.6, selected on day 1 and frozen before evaluating day 2.')
    para('Earlier gesture results supported 8-bit PTQ: 111/120 correct versus 46/120 for PTQ2 and 75/120 for QAT2; two-bit exports still used one byte per weight. We therefore keep 8-bit precision. The new word QAT8 model passed held-out checks; we do not claim it beats an unmeasured word PTQ8 alternative.')
    para('All data is retained: 720 augmented word training clips / 72 held-out clips and 600 gesture training windows / 120 held-out windows. Normalisation and calibration use training data only. This report is assistant-prepared for team review; roles on page 8 are review ownership, not fabricated claims of independent student coding.')

    # PAGE 2
    page(); title('Evaluation: two days, before and after')
    para('Day 1 selected one factor at a time using action F1, then precision and fewer false wakes as tie-breaks. The selected setting and model hashes were written to results/frozen_configuration.json before day 2 opened. Nothing was retuned using day 2. Every row below is a VALID 300-second board run at speed=1 with the real battery hub.')
    data=[['Day / version','Kind','Correct / true','Recall','Precision','Avg delay, s']]
    for r in rows:
        for kind in ['word','gesture','actions']:
            s=r['score'][kind]
            data.append([f"{r['day']} / {r['mode']}",kind,f"{s['correct']}/{s['true']}",f"{s['recall']:.3f}",f"{s['precision']:.3f}",s['latency_avg_s']])
    table(data,[91,65,96,76,82,89]); figure(OUT/'evaluation.png',480)
    para('Lowering the gesture threshold catches more real visitors and downstream commands, but accepts more false wakes. Per-hour figures use streamed time: one false wake in 300 seconds is 12/hour. These are not forecasts of daily real-house rates. With only 35-36 reference actions, one additional match moves recall by about three percentage points.')
    agreements=[f"D{r['day']} {r['mode']}: {r['events_agreement']['matched_in_order_within_2ms']}/{r['events_agreement']['board']} detections, {r['actions_agreement']['matched_in_order_within_2ms']}/{r['actions_agreement']['board']} actions" for r in rows]
    para('Twin/board comparisons (same labels in order, within 2 ms): '+'; '.join(agreements)+'. Classification accuracy on isolated held-out examples is different from stream precision/recall: sliding windows include transitions, wake gating, agreement requirements and cooldowns.')
    para('Laptop wall time / maximum send lateness: '+ '; '.join(f"D{r['day']} {r['mode']}: {r['laptop_wall_s']:.1f} s / {1000*r['late_max_s']:.0f} ms" for r in rows)+'. Small scheduling delays did not accumulate into a slower-than-real-time day. This is separate from event-detection delay.')

    # PAGE 3
    page(); title('Measured cost and memory')
    para('ESP32-S3 at 240 MHz, 8 MB OPI PSRAM, 16 MB flash, Arduino ESP32 3.3.5. Final day 1 is the cost reference. Nominal rates are 50 MFCC frames/s and 50/hop=5 model calls/s; window warm-up slightly lowers observed whole-run model rates.')
    stages=final['stage_seconds']; st=final['summary']
    memory={'MFCC':'52,452 requested heap + 68-byte object + 1,920-byte audio window',
      'word':'43,416 SRAM parameters + 2,548-byte input window',
      'gesture':'41,048 SRAM parameters + 2,400-byte input window',
      'rules':'80 bytes settings/detector/door state (source-derived)',
      'sending':'Small stack packet buffers; serial-driver buffers shared',
      'framing':'2,061-byte frame buffer + 1,024-byte CRC table + 32,768-byte requested UART RX'}
    calls={'MFCC':st['feat_frames']/300,'word':st['word_runs']/300,'gesture':st['gest_runs']/300}
    data=[['Stage','Memory and location','Time / 300 s','Calls/s','CPU share']]
    for k,v in stages.items():
        data.append([k,memory[k],f'{v:.3f} s',f'{calls[k]:.3f}' if k in calls else '-',f'{100*v/300:.2f}%'])
    data.append(['TOTAL busy','Components overlap shared storage; do not sum rows blindly',f"{st['busy_total_us']/1e6:.3f} s",'-',f"{100*final['busy_share']:.2f}%"])
    data.append(['USB -> hub','Laptop serial/HTTP path; byte counts on page 4',f"{final['latency_ms']['decision_to_reply_ms']['mean']:.3f} ms/decision",f"{final['hub_replies']/300:.3f}",'host'])
    host_memory={k:max((r['rss_bytes'] for r in A['host_process_rss_snapshot'] if r['kind']==k),default=0) for k in ['battery','hub']}
    data.append(['A1, laptop',f"21,181-byte checkpoint; whole server RSS {host_memory['battery']:,} bytes",f"{final['latency_ms']['battery']['mean']:.3f} ms/call",f"{final['hub_replies']/300:.3f}",'host'])
    data.append(['Reply, laptop',f"Templates; shared whole hub RSS {host_memory['hub']:,} bytes",f"{final['latency_ms']['reply']['mean']:.3f} ms/call",f"{final['hub_replies']/300:.3f}",'host'])
    table(data,[52,245,76,57,69])
    para('Host times are wall-clock timings, not board CPU shares. RSS is a whole-process snapshot, including Python and shared libraries, not model-only allocation. Template time rounded to 0.000 ms is below the logger resolution, not zero computation.')
    para('Compiler symbols confirm 10,240 bytes of shared activation buffers: 2,048 for int8 plus 8,192 reserved for the unused float branch. Count this once, not once per model. Both MlpRun objects add 272 bytes. Flash originals remain resident when weights are copied to SRAM. The benchmark eviction buffer reserves 262,144 PSRAM bytes. At rest, INFO reports '+str(B['info']['sram_free'])+' free internal bytes with both weight copies present.')
    para('MFCC heap size is calculated from the actual buffer dimensions; it excludes allocator overhead and a temporary 336-byte filter-edge array. The 41,120-byte mel table is expected in PSRAM under this core\'s 4,096-byte malloc threshold, with smaller buffers internal. Pointer regions were not instrumented, so that split is policy-inferred, not directly measured. ELF addresses confirm the listed static buffers are internal. Background OS/driver allocations and stack peaks are additional costs.')
    table([['Model, SRAM','C warm / cold, us','ANSI warm / cold, us','SIMD warm / cold, us'],*[[m,*[f"{next(r['warm']['avg_us'] for r in B['bench'] if r['model']==m and r['place']=='sram' and r['kernel']==k):.1f} / {next(r['cold']['avg_us'] for r in B['bench'] if r['model']==m and r['place']=='sram' and r['kernel']==k):.1f}" for k in ['c','ansi','simd']]] for m in ['word','gesture']]],[79,140,140,140])
    para('All flash/SRAM/PSRAM and kernel combinations were measured in board_check.json. SIMD is faster, but C was retained for frozen twin equivalence; no untested end-to-end accuracy claim is made for SIMD. The busy counter excludes waiting for incoming bytes. The device still polls while waiting; this is not a measured sleep duty cycle.')

    # PAGE 4
    page(); title('Bytes, energy estimate and battery')
    data=[['Run','Serial bytes in','Binary bytes out incl. S','Estimated board-proxy J']]
    for r in rows: data.append([f"D{r['day']} {r['mode']}",f"{r['bytes_in']:,}",f"{r['bytes_out_including_summary']:,}",f"{r['energy_estimate']['total_j']:.3f}"])
    table(data,[125,125,125,124])
    para('A full day contains 9,600,000 raw sound bytes and 180,000 motion bytes. Two frames per 20 ms plus END add 390,013 framing bytes: 10,170,013 serial bytes in total. Outbound counts use validated V/C counts and add the final S frame length; the firmware\'s bytes_out field is formatted before S is sent. Configuration text and physical USB packet overhead are excluded. In a real deployment, sending raw sound would expose about 9.6 MB per compressed day, instead of a few KB of events and decisions.')
    heading('Explicit datasheet-based estimate, not a current measurement')
    para('Source: Espressif ESP32-S3 datasheet v2.2, Table 5-9, pp. 67-68 (https://documentation.espressif.com/esp32-s3_datasheet_en.pdf). At 240 MHz with radio clocks gated and peripheral clocks enabled, use 65.9 mA as a polling-baseline proxy and 87.9 mA as a heavier-work proxy, both with one active core and an idle peer. The references exercise 32-bit and 128-bit data access respectively; they are not measurements of this firmware\'s instruction mix.')
    para('At 3.3 V, Pidle=0.21747 W and Pactive=0.29007 W. Extra stage energy is busy_seconds x 0.07260 W. Day energy is 300 x Pidle plus all incremental stages, so idle is counted once. No WAITI, light-sleep or deep-sleep state is claimed. Embedded PSRAM, the USB bridge, regulator, LEDs and laptop add unmeasured consumption; this is a chip-level proxy, not measured USB energy or a guaranteed bound.')
    energies=final['energy_estimate']
    table([['Final day 1 component','Estimated joules'],['Polling baseline',f"{energies['idle_j']:.4f}"],*[[k,f'{v:.4f}'] for k,v in energies['incremental_by_stage_j'].items()],['Total',f"{energies['total_j']:.4f}"]],[310,189])
    heading('What the Assignment 1 estimate does and does not see')
    para('The hub uses today\'s detected visitor count directly as rings_per_day, not multiplied by twelve. A1 sees battery voltage, temperature, this count, RSSI and age; it has no compute-time input. A faster kernel would not change its answer at identical inputs, even though a real battery might last longer. Missed/false visitors also bias its count. Final day 1 logged '+str(final['visitors'])+' visitor actions and ended at '+str(final['battery_last'])+' predicted days left; final day 2 logged '+str(final2['visitors'])+' and ended at '+str(final2['battery_last'])+'. These are model predictions, not measured remaining lifetime.')

    # PAGE 5
    page(); title('Latency, end-to-end trace and three errors')
    lat=final['latency_ms']
    table([['Final day 1, per decision','Mean ms','Maximum ms'],*[[k,f"{lat[k]['mean']:.3f}",f"{lat[k]['max']:.3f}"] for k in ['battery','reply','total','decision_to_reply_ms']]],[279,110,110])
    para('Battery timing includes the local HTTP call; reply timing is template generation. Decision-to-reply includes hub queueing and transport. The scorer\'s true-event-to-decision delay is separate (page 2). Its matching window permits up to 0.5 s early and 2.5 s late; an early match is a scoring convention, not negative physical computation time.')
    run=allruns[final['file']]
    chosen=next((r for r in run['hub_replies'] if r['action']=='ring'),run['hub_replies'][0])
    previous=[a for a in run['actions'] if a['action']=='visitor' and a['t']<=chosen['t']]
    visitor=previous[-1] if previous else None
    heading('A real trace from the final day-1 run')
    para((f"Visitor action at {visitor['t']:.3f} s; " if visitor else '')+f"{chosen['action']} at {chosen['t']:.3f} s. Hub: {chosen['reply']} Notification delivered: {chosen['notified']}. Battery source: {chosen['battery_source']}. The local reply arrived {chosen['from_board_ms']:.1f} ms after the board decision.")
    heading('Three observed errors; no retuning on day 2')
    examples=[]
    for rr,action,kind in [(final,'ring','missed_list'),(final,'visitor','false_list'),(final2,'dnd','missed_list')]:
        values=[x for x in rr['score']['actions'][kind] if x[1]==action]
        if not values: values=rr['score']['actions'][kind]
        if not values: continue
        t,actual=values[0]; source=allruns[rr['file']]
        nearby=[f"{e['kind']}:{e['label']}@{e['t']:.3f} ({e['conf']:.3f})" for e in source['events'] if abs(e['t']-t)<=3]
        label='Missed' if kind=='missed_list' else 'Unmatched/extra'
        explanation={action:msg for action,msg in [
            ('ring','A missed word, a lost wake-up or an earlier command can prevent ringing. The emitted-event trace locates the failure; non-fired model probabilities were not logged, so we do not invent an exact hidden confidence.'),
            ('visitor','This visitor action has no matching reference visitor in the scorer window. A lower gesture threshold trades this risk for more real wake-ups. False visitors also inflate the A1 input and can open the command gate for chatter.'),
            ('dnd','A missed tilt can leave hub DND state different from the intended state. The hub follows received actions correctly; it cannot recover a gesture that was never detected. This is a detection failure, not missing USB data.')]}[action]
        para(f"**{label} {actual}, day {rr['day']} at {t:.3f} s.** Nearby emitted events: "+('; '.join(nearby) or 'none')+'. '+explanation)
        examples.append(dict(day=rr['day'],category=kind,action=actual,t=t,nearby_events=nearby))
    (ROOT/'results/error_examples.json').write_text(json.dumps(examples,indent=2))
    para('All evaluated runs received every sample and event with no CRC/sequence loss. The errors above are algorithmic and were retained. If fewer examples exist in a future rerun, near-threshold cases should be explained rather than invented.')

    # PAGE 6
    page(); title('Responsible AI for this doorbell')
    heading('1. Ignored visitors versus false urgent alerts')
    para('A missed visitor loses access or leaves a person waiting, especially someone who relies on gestures. False urgent alerts interrupt the owner, may cause anxiety and can create alert fatigue. Our day-1 action-F1 choice prioritises visitor and command recall, accepting more false wake-ups. We report that cost, including the day-2 urgent count, rather than treating accuracy as the only objective. Before real use, urgent decisions should get independent confirmation and rate controls tested on new data; these safeguards are future work, not claims about this prototype.')
    heading('2. Privacy gained and privacy still at risk')
    para('A real device would keep raw voices and motion in local sliding buffers; only labels, confidence, times and actions leave it. That limits disclosure of conversations and detailed movement. It also removes raw evidence useful for debugging and makes misdetections harder to diagnose. Event timestamps and presence patterns remain sensitive. This synthetic laptop-generated setup is a simulation of the privacy boundary, not proof that we captured real visitors privately. The hub binds to loopback and sends nothing to a cloud service.')
    heading('3. What the owner reply must not claim')
    para('The reply must not invent identity, intent, a break-in, an emergency or certainty about a person. We use bounded templates: a possible visitor or a detected request, not a verified human identity. The original urgent wording implied someone spoke an urgent sentence; our template says an urgent gesture was detected. Held ring and message replies identify the right request, and a missing battery estimate is unknown rather than fabricated. Templates are used for every measured run; no untested language model is needed. Urgent bypasses DND, while ring/message remain logged and held.')
    heading('4. Who might fail outside the synthetic data?')
    para('Real accents, languages, speech impairments, quiet speech, children\'s voices, background television, wind and reverberation can differ from synthetic training. Tremor, limited mobility, left/right-hand style, different IMU mounting and sensor calibration can change gestures. Held-out windows and a new synthetic day do not establish fairness or real-world robustness. We need representative, consented real recordings, subgroup error analysis and accessible alternatives before deployment.')
    heading('Owner tilt is an assumption, not authentication')
    para('The rules interpret tilt as the owner changing DND, but the model cannot establish who caused the motion. Physical placement and access control would need to enforce that assumption in a real doorbell. A false tilt or missed toggle can change notification behaviour, so DND state should be visible to the owner. The prototype follows the supplied rule and reports its limitations.')

    # PAGE 7
    page(); title('Reproducibility, debugging and LLM log')
    table([['Observed issue / review finding','What we did'],
      ['Windows/native USB problems in the earlier assignments','Carried forward documented UART support. The project demo and all full runs use the same COM/UART path; native USB is not claimed repaired.'],
      ['Template changes serial settings around reads while another thread sends','Restored board_link.py exactly; uart_transport.py supplies the tested fixed 0.1 s OS reads and logical deadlines to the extended player. Fragmentation, text and corrupt-frame checks pass. CRC/loss checks are retained.'],
      ['Battery hub port 8000 already used by Docker/WSL','Left it alone. Our battery API uses 8001 and hub 8010, both loopback only. The demo helper supplies the actual URL.'],
      ['First demo model hears words that were not said','Retained the VALID 60-second domain-shift run. Trained the word model with Team 4 variants; no examples were dropped to hide poor results.'],
      ['Firmware bytes_out excludes its final summary frame','Kept the firmware measurements intact and added the calculated S-frame length in analysis. Reported counts explicitly exclude physical USB packet overhead.'],
      ['Assistant path and console mistakes','An initial relative ZIP path failed; using the resolved working directory fixed it before extraction. Unicode table output failed under cp1252; ASCII-safe extraction fixed the diagnostic output. These were tooling errors, not board outcomes.']],[187,312])
    heading('What assistance was used')
    para('The assistant read the brief, reused and checked the quantiser, prepared the environment, trained models, adapted transport, built/uploaded firmware, ran the twin and board experiments, integrated the real A1 model, analysed results and drafted this report. The team handled physical connections and must review and understand the work. LLM_LOG.md records the sequence and distinguishes forecasts from measurements; it is not a fabricated student transcript.')
    heading('Predictions, corrections and limits')
    para('The assistant predicted that both int8 models would fit SRAM and SIMD would be faster; board_check confirms both. It retained C for the frozen stream evaluation instead of assuming faster fixed-point kernels preserve every confidence threshold crossing. It qualified the energy draft after checking that the firmware polls rather than proving a sleep state. The before/after result has a real cost: higher recall also produced more false wakes. No unseen instructor-day result or viva performance is claimed in advance.')
    para('Reproducibility artifacts: original kit hashes under reference/; notebook with outputs; frozen configuration/model hashes; model_word.npz and model_gesture.npz; the sketch and two exported headers; board_check.json; four run_*.json files and scores; real hub replies; battery_a1/source_manifest.json; and results/project_analysis.json. Changing models or settings invalidates this freeze and requires a new controlled evaluation, not a quiet overwrite.')

    # PAGE 8
    page(); title('Team ownership and the live demo')
    para('The same four members were verified in TEAMS.csv. Equal review ownership is proposed below, building on the team\'s request for equal participation. These entries are not claims that each person independently wrote assistant-generated code. Before submission, each member should reproduce and explain their area, then update the contribution record to what they actually completed.')
    table([['Member','Equal ownership / viva preparation'],
      ['Priyanshi Gupta','Ears and word model: MFCC dimensions, training/test separation, word quantisation and event thresholds.'],
      ['Swayam Goyal','Gesture model and door rules: wake window, one-command rule, cooldowns, DND and the controlled threshold change.'],
      ['Yash Bhalotia','Hardware and cost: model placement, C/ANSI/SIMD, runtime buffers, stage timings, byte accounting and energy estimate.'],
      ['Yash Purwar','Hub and evaluation: real A1 API, visitor counts, templates, both-day scoring, error analysis and responsible AI.']],[132,367])
    heading('19 December: a day number supplied by the instructor')
    para('Bring this laptop and the ESP32-S3 with the final two-model sketch loaded. In the project folder run: .\\.venv\\Scripts\\python.exe start_system.py --day N . Replace N with the instructor\'s unseen day number. The helper verifies frozen models and the real A1 snapshot, starts or checks the local services, generates the requested scene if needed and plays it at speed 1. It does not train or tune. It detects the single CH343 board automatically; --port is available if needed.')
    para('The hub is http://127.0.0.1:8010 and the battery API is http://127.0.0.1:8001. Existing matching services are reused; only helper-started child services are stopped afterwards. Every decision should receive a real battery estimate and reply. An invalid transport run remains saved and unscored; fix the connection and use the allowed retry rather than presenting an old run as live.')
    heading('All four should explain the whole chain')
    para('Be ready to follow one actual wave/knock from raw samples to a model probability, threshold/agreement/cooldown, visitor wake, command decision, hub DND rule, visitor count, A1 feature vector and owner reply. Explain scale, int32 bias and STE; why two-bit byte storage is not packed compression; why static classification accuracy differs from stream scores; and which costs A1 cannot see.')
    heading('What remains human work')
    para('Team review and personal explanations, confirmation of actual contributions, the live unseen-day demonstration and viva, and submission of the report and public GitHub link on 19 December. The provided brief requests a live demo, not a replacement claim based on these saved runs. Source requirements: Edge_AI_Course_Project_Brief.pdf, read in full; the original kit README is preserved under reference/. No form submission has been made.')

    def footer(canvas,doc):
        canvas.setFont('Body',8); canvas.setFillColor(blue)
        canvas.drawString(48,26,'EdgeX | Team 4 | Complete Smart Doorbell | 6 December 2026')
        canvas.drawRightString(547,26,str(doc.page))
    path=OUT/'team_04_complete_smart_doorbell_report.pdf'
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=38,bottomMargin=46,
        title='The Complete Smart Doorbell - Team 4 EdgeX',author='EdgeX Team 4').build(story,onFirstPage=footer,onLaterPages=footer)
    reader=PdfReader(path)
    assert len(reader.pages)==8,f'Layout requires review: {len(reader.pages)} pages'
    text='\n'.join(p.extract_text() for p in reader.pages)
    for phrase in ['Responsible AI','65.9','87.9','Day / version','LLM log','Team ownership']:
        assert phrase in text,phrase
    print(path,len(reader.pages),'pages',path.stat().st_size,'bytes')

if __name__=='__main__': main()
