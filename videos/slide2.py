"""Punchier hit-down: big fast drops with shake + clang, final slam drop."""
import sys,subprocess; sys.path.insert(0,'/tmp/vid')
from variants4 import A
def make(src,out,starts,step=120,final=280,ease=0.06):
    D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
    st=starts[1:]; steps=[step]*(len(st)-1)+[final]
    y='+'.join(f"{h}*clip((t-{s:.3f})/{ease},0,1)" for s,h in zip(st,steps))
    x='+'.join(f"28*sin(95*(t-{s:.3f}))*clip(1-(t-{s:.3f})/0.3,0,1)*gte(t,{s:.3f})" for s in st)
    mix=A.Mix(D)
    for s,h in zip(st,steps):
        mix.add(s,A.kick(),1.0); mix.add(s,A.clap(),0.6); mix.add(s,A.pop(),0.4)
        if h==final: mix.add(s,A.boing(120),0.5)
    mix.render(out+'.thud.wav')
    fc=(f"color=black:s=1080x1920:r=30:d={D}[bg];[0:v]fps=30,format=yuv420p[v0];[bg][v0]overlay=x='{x}':y='{y}':eval=frame,format=yuv420p[v];"
        f"[0:a]aresample=44100,aformat=channel_layouts=stereo[a0];[1:a]aresample=44100,aformat=channel_layouts=stereo[a1];[a0][a1]amix=inputs=2:normalize=0[a]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i',out+'.thud.wav','-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-crf','20','-c:a','aac','-t',str(D),out],check=True)
