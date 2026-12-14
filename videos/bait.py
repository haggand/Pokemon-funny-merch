import sys,subprocess,numpy as np,wave
sys.path.insert(0,'/tmp/vid')
from kit import audio as A
from PIL import Image,ImageDraw,ImageFont
FONT='/tmp/gh/videos/fonts/LilitaOne-Regular.ttf'
W,H=1080,1920
BAIT_Y=230
def overlay(lines,out):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    y=BAIT_Y
    for t in lines:
        f=ImageFont.truetype(FONT,104)
        while d.textlength(t,font=f)>W-90: f=ImageFont.truetype(FONT,f.size-4)
        w=d.textlength(t,font=f)
        d.text(((W-w)/2,y),t,font=f,fill=(255,224,40),stroke_width=10,stroke_fill=(25,20,30))
        y+=f.size+18
    im.save(out)
def sfx(out,dur,voice=None):
    n=int(A.SR*dur);x=np.zeros(n)
    k=A.kick();x[:len(k)]+=k*0.7
    p=A.pop();x[:len(p)]+=p*0.6
    if voice is not None: v=voice*0.95;s=int(A.SR*0.12);x[s:s+len(v)]+=v[:n-s]
    w=A.whoosh(0.35,up=False);s=int(A.SR*(dur-0.38));x[s:s+len(w)]+=w[:n-s]*0.9
    x=np.clip(x,-1,1);y=(np.stack([x,x],1)*32767).astype(np.int16)
    with wave.open(out,'wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(A.SR);f.writeframes(y.tobytes())
def make(src,t0,dur,lines,out,tag,line=None,cid=None):
    o=f'/tmp/bait/{tag}_ov.png';a=f'/tmp/bait/{tag}_sfx.wav';b=f'/tmp/bait/{tag}_bait.mp4'
    v=None;seg=dur
    if line:
        from kit import gfx
        v=A.say(line,gfx.CRITTERS[cid]['pitch'],0.9); dur=max(dur,len(v)/A.SR+0.35)
    overlay(lines,o);sfx(a,dur+0.25,v)
    # bait: zoomed punch-in segment, muted, + text, then 0.25s white flash
    vf=(f"[0:v]trim={t0}:{t0+seg},setpts=PTS-STARTPTS,scale=1188:-2,crop=1080:1920,"
        f"tpad=stop_mode=clone:stop_duration={dur-seg+0.25},"
        f"fade=t=out:st={dur}:d=0.25:color=white[v];[v][1:v]overlay=0:0:enable='lt(t,{dur})'[vo]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',o,'-i',a,'-filter_complex',vf,'-map','[vo]','-map','2:a',
        '-c:v','libx264','-pix_fmt','yuv420p','-r','30','-c:a','aac','-ar','44100','-ac','2','-shortest',b],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',b,'-i',src,'-filter_complex',
        '[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]','-map','[v]','-map','[a]','-c:v','libx264','-pix_fmt','yuv420p',
        '-crf','20','-r','30','-c:a','aac','-ar','44100','-ac','2','-movflags','+faststart',out],check=True)
