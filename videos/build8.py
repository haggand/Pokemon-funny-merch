import sys,os,subprocess; sys.path.insert(0,'/tmp/vid'); os.chdir('/tmp/vid')
os.environ['SUB_Y']='470'
import importlib
exec(open('/tmp/vid/render6.py').read().split('from kit.engine import render_video')[0])
import skits, slide2, cta, bait, make_covers
bait.BAIT_Y=60
O='/tmp/vid/promo_b8'; P='/mnt/project-files/critter-videos/promo/batch8'; os.makedirs(P,exist_ok=True)
J={ 'h6':('b8_h6_water_wet','fish',"Is water wet?",[('IS WATER',150),('WET?',190),('(hot take)',80)],["IS WATER","WET??"],"Wait. Is water wet?"),
    'h7':('b8_h7_ketchup_fridge','rock',"Fridge or cupboard?",[('KETCHUP',150),('FRIDGE?',170),('(hot take)',80)],["FRIDGE OR","CUPBOARD??"],"Where does ketchup go?"),
    'h8':('b8_h8_socks_in_bed','blorbo',"Socks in bed, yes or no?",[('SOCKS',160),('IN BED?',170),('(hot take)',80)],["SOCKS IN","BED??"],"Wait. Socks in bed?"),
    'h9':('b8_h9_cold_pizza','duck',"Cold pizza or hot pizza?",[('COLD',160),('PIZZA?',170),('(hot take)',80)],["COLD PIZZA","IS BETTER??"],"Is cold pizza better?")}
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
for k in sys.argv[1:]:
    name,cid,q,cov,bl,bline=J[k]
    skits.SKITS[k](); st=list(skits.LAST_STARTS)
    q_mp4=f'/tmp/vid/cta/q_{k}.mp4'; cta.make(cid,q_mp4,q)
    make_covers.make(f'{O}/{name}_still.png',f'/tmp/vid/covers/{name}.jpg',cov,380)
    for kind,suf in (('music','ig'),('voiceonly','tiktok')):
        s=f'{O}/{k}_{kind}_slide.mp4'; slide2.make(f'{O}/{name}_{kind}.mp4',s,st)
        c=f'{O}/{k}_{kind}_cta.mp4'
        subprocess.run(['bash','/tmp/vid/build_cta.sh',s,str(dur(s)),'/tmp/vid/covers/blank.png',q_mp4,f'/tmp/vid/covers/{name}.jpg',c],check=True)
        out=f'{P}/{name}_{suf}.mp4'
        bait.make(c,st[-1]+0.1,1.0,bl,out,f'{k}{kind}',bline,cid)
        print(name,suf,round(dur(out),2),'thumb_ms',int((dur(out)-0.4)*1000))
