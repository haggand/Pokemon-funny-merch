"""Lean render: skit part only (no shop tail). Writes <name>_voiceonly.mp4 and <name>_music.mp4. Prints TP."""
import sys, math, subprocess; sys.path.insert(0,'/tmp/vid')
import promo; promo.ad_tag=lambda *a,**k: None
import skits, variants3
from variants3 import make_song, base_bg, finish, RIFF_A, RIFF_DARK, A
OUT='/tmp/vid/promo_b6'
import os; os.makedirs(OUT,exist_ok=True)
def lean(name,bold,owner,T_P,items,header,header_line,bgc,chords,bpm,scene,scene_audio,end_hero=None):
    D=T_P+0.3
    song=make_song(bpm, math.ceil((D+1)*bpm/240), chords, RIFF_DARK if bold else RIFF_A, style='dance' if bold else 'pop', lead_gain=0.3)
    def audio(path, music):
        mix=A.Mix(D)
        if music: song.render_music(mix)
        scene_audio(mix); mix.render(path)
    def frame(t): return finish(scene(base_bg(*bgc), min(t,T_P-0.01), song))
    return name,D,audio,frame,T_P
skits.tail=lean
import skits6, skits7, skits8, os as _o
if _o.environ.get('SUB_Y'): skits.SUB_Y=int(_o.environ['SUB_Y'])
if _o.environ.get('OUT'): OUT=_o.environ['OUT']; _o.makedirs(OUT,exist_ok=True)
from kit.engine import render_video
for nm in sys.argv[1:]:
    name,D,audio,frame,TP=skits.SKITS[nm]()
    v=f'{OUT}/{name}_voiceonly'; m=f'{OUT}/{name}_music'
    audio(v+'.wav',False); audio(m+'.wav',True)
    render_video(frame,D,v+'.wav',v+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-i',v+'.mp4','-i',m+'.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-ar','44100','-ac','2',m+'.mp4'],check=True)
    frame(1.0).convert('RGB').save(f'{OUT}/{name}_still.png')
    print('TP',name,TP,D)
