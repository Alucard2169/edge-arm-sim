"""Step (a) of the one-day check (docs/phase4/plan.md section 5): rerun scripts/phase4/outside/fault_test.py.

Changes against fault_test.py, and nothing else:
- paths: repo root = this repository; object root from EDGE_ARM_YCB_ROOT (default ext/pilot_objects);
  output to results/phase4/a_reproduce/faults{part}.jsonl;
- pacing only: q8's pace() (pause at Tctl >= 75 C until < 70 C; pause on battery below 50%) before each scene.
The scene selection, fault definitions and attempt code are copied unchanged.
Usage: python -m scripts.phase4.a_reproduce <part 0|1>
"""
import os,sys,json,io,contextlib,random,math
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('EDGE_ARM_YCB_ROOT',os.path.join(ROOT,'ext','pilot_objects'))
sys.path.insert(0,ROOT);os.chdir(ROOT)
import scripts.q3_pilot_tree as PT, collections as C
import scripts.q8_crop_wall_trials as Q
from dataclasses import replace
from sim.grasp import GraspTarget
part=int(sys.argv[1]);os.makedirs('results/phase4/a_reproduce',exist_ok=True);out=open(f'results/phase4/a_reproduce/faults{part}.jsonl','w')
base=PT.TrialConfig(camera_height=PT.CAMERA_HEIGHT);print('force',base.finger_force_n,'friction',base.finger_friction,flush=True)
R=[json.loads(l) for l in open('results/q10-final/trials.jsonl')]
R=[r for r in R if r['arm']=='e' and r['attempt']==0 and r['object'].startswith('Egad')]
random.Random(7).shuffle(R);seen={};S=[]
for r in R:
    if seen.get(r['object'],0)<2: seen[r['object']]=seen.get(r['object'],0)+1;S.append(r)
random.Random(8).shuffle(S);S=S[part::2]
def att(w,r,dx,dy):
    rd,wr=os.pipe();pid=os.fork()
    if pid==0:
        try:
            with contextlib.redirect_stdout(io.StringIO()): x,_=w.attempt(GraspTarget(xy=(r['grasp_x']+dx,r['grasp_y']+dy),yaw=math.radians(r['yaw_deg']),tip_z=r['tip_z'],opening_m=r['opening_m']),save_state=False)
            o=x['outcome']
        except Exception as e:o='ERR '+repr(e)[:100]
        os.write(wr,o.encode());os._exit(0)
    os.close(wr);o=os.read(rd,300).decode();os.close(rd);os.waitpid(pid,0);return o
cfgs={'n':base,'force/8':replace(base,finger_force_n=base.finger_force_n/8),'force/20':replace(base,finger_force_n=base.finger_force_n/20),'fric/3':replace(base,finger_friction=base.finger_friction/3 if base.finger_friction else .3),'fric/5':replace(base,finger_friction=base.finger_friction/5 if base.finger_friction else .2)}
for r in S:
    Q.pace()
    row=dict(object=r['object'],ps=r['ps']);a=random.Random(r['object']+str(r['ps'])).uniform(0,2*math.pi)
    for n,c in cfgs.items():
        with contextlib.redirect_stdout(io.StringIO()): w=PT.PilotWorld([r['object']],r['ps'],c)
        if n=='n':
            row['healthy']=att(w,r,0,0);row['camera moved 17mm']=att(w,r,.012,.012);row['bad parking 17mm']=att(w,r,.017*math.cos(a),.017*math.sin(a))
        else: row[n]=att(w,r,0,0)
        w.close()
    out.write(json.dumps(row)+'\n');out.flush()
print('PART_DONE',part,flush=True)
