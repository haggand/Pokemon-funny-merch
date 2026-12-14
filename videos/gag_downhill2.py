"""Punchier: screen SNAPS to 35deg with shake, camera chases Grumpus rolling down a long hill."""
import sys, math; sys.path.insert(0,'/tmp/vid'); sys.path.insert(0,'/tmp/vid/kit')
from variants4 import *  # noqa
from kit.engine import render_video
from PIL import Image, ImageDraw
D=3.6; WW=3400
def bg():
    f=Image.new('RGBA',(WW,H)); f.paste(vgrad('#7dd3fc','#bae6fd',WW,H),(0,0)); d=ImageDraw.Draw(f)
    for cx in (900,2300): d.ellipse([cx,150,cx+180,330],fill='#fde047',outline='#1f1235',width=6) if cx==900 else None
    for i,cx in enumerate(range(300,WW,700)): d.ellipse([cx,420+60*(i%2),cx+260,520+60*(i%2)],fill='#ffffff')
    d.rectangle([0,1300,WW,H],fill='#4ade80'); d.line([0,1300,WW,1300],fill='#1f1235',width=8)
    for x in range(40,WW,140): d.line([x,1300,x+20,1260],fill='#16a34a',width=8)
    return f
BG=bg()
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def frame(t):
    f=BG.copy()
    talk=2.35<t<2.9 and math.sin(t*22)>-0.2
    place(f,critter('duck',300,'open','open' if talk else 'closed'),400,1170)
    a=ease((t-0.1)/0.15)*35
    p=max(0,t-0.25); x=600+520*p*p; rot=-x*0.35
    bounce=-abs(math.sin(p*9))*60*min(1,p)
    place(f,critter('rock',300,'open','open'),x,1130+bounce,1,1,rot)
    cam=min(max(x-60,540),WW-540) if t>0.25 else 540
    if t>2.2: cam=cam+(540-cam)*ease((t-2.2)/0.35)  # whip back to Duck
    view=f.crop((int(cam-W/2),0,int(cam+W/2),H))
    sh=28*math.sin(t*95)*max(0,1-(t-0.1)/0.35) if t>0.1 else 0
    g=view.rotate(-a,resample=Image.BICUBIC,center=(W/2,H/2)).resize((int(W*1.9),int(H*1.9)),Image.LANCZOS)
    ox,oy=(g.width-W)//2+int(sh),(g.height-H)//2
    g=g.crop((ox,oy,ox+W,oy+H))
    if t>1.3:
        k=pop_in(t,1.3,0.25); place(g,text_cached('IT WENT',150,'#ffffff'),W/2,330,k,k,-4)
        place(g,text_cached('DOWNHILL.',fit_size('DOWNHILL.',980,200,90),'#ef4444'),W/2,500,k,k,-4)
    if t>2.35: place(g,text_cached('...literally.',72,'#ffffff'),W/2,1690)
    return g
mix=A.Mix(D)
mix.add(0.08,A.whoosh(0.3),0.8); mix.add(0.1,A.kick(),1.0); mix.add(0.1,A.clap(),0.6)
mix.add(0.25,A.slide_whistle(1000,150,1.6),0.5)
for i in range(5): mix.add(0.45+i*0.35,A.boing(140+i*30),0.25)
mix.add(1.3,A.kick(),1.0); mix.add(1.3,A.pop(),0.6)
mix.add(2.2,A.whoosh(0.3),0.6)
mix.add(2.35,A.say('Literally.',CRITTERS['duck']['pitch']),0.95,voice=True)
mix.render('/tmp/vid/promo_b6s/gag_downhill2.wav')
render_video(frame,D,'/tmp/vid/promo_b6s/gag_downhill2.wav','/tmp/vid/promo_b6s/gag_downhill2.mp4')
