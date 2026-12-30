import json,subprocess,os,sys,glob
W='/home/claude/work';p=json.load(open(W+'/new/props.json'));N=round(p['durationSec']*25)
av=[(round(b['startSec']*25),round(b['endSec']*25)) for b in p['avatarBlocks']]
seg=[];x=0
for a,b in av: seg+=[(x,a,0),(a,b,1)];x=b
seg.append((x,N,0));o=[]
for a,b,k in seg:
    if b<=a: continue
    n=max(1,round((b-a)/1200));
    for i in range(n): o.append((a+(b-a)*i//n,a+(b-a)*(i+1)//n,k))
json.dump(o,open(W+'/new/seg.json','w'));os.makedirs(W+'/seg',exist_ok=True)
br=glob.glob('/opt/pw-browsers/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell')[0]
skip=[tuple(map(int,x.split('-'))) for x in sys.argv[1:]]  # frame windows to leave for later
for a,b,k in o:
    f=f'{W}/seg/{a:05d}.mp4'
    if os.path.exists(f) or any(a<y and b>x for x,y in skip): continue
    r=subprocess.run(['npx','remotion','render',W+'/bundle','Long16x9',f+'.tmp.mp4',f'--props={W}/new/props.json',f'--frames={a}-{b-1}','--muted','--crf=18','--concurrency=2',f'--browser-executable={br}','--log=error'],cwd='/home/claude/workflow-dynamics-pipeline/remotion',capture_output=True,text=True)
    if r.returncode: print('FAIL',a,b,r.stderr[-600:],r.stdout[-300:],flush=True); sys.exit(1)
    os.rename(f+'.tmp.mp4',f);print('OK',a,b,flush=True)
print('DONE',flush=True)
