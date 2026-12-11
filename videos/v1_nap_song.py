"""Video 1: 'The Nap Song' starring Blorbo. Original melody + lyrics."""
import os, sys, math, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import numpy as np
from PIL import Image, ImageDraw
import audio as A
from engine import Song, draw_lyrics, render_video
from gfx import *
from scenes import *

L = lambda beat, notes, **kw: dict(beat=beat, notes=notes, **kw)
song = Song(120, style='lullaby', chords=[
    'C', 'G',                      # bar 0 intro
    'C', 'C', 'G', 'G',            # L1
    'C', 'C', 'F', 'C',            # L2
    'F', 'F', 'C', 'C',            # L3
    'Dm', 'Dm', 'G', 'C',          # L4
    'F', 'C', 'Am', 'G',           # chorus 1
    'C', 'F', 'G', 'C',            # chorus 2
    'F', 'C', 'G', 'C',            # merch (instrumental)
    'F', 'G', 'C', 'C',            # end card
], lines=[
    L(4, [('Blor-', 'G4', 1), ('bo,', 'E4', 1), ('Blor-', 'G4', 1), ('bo,', 'E4', 1), ('round', 'F4', 1), ('and', 'E4', 1), ('slow,', 'D4', 2)]),
    L(12, [("Where's", 'E4', .5), ('he', 'F4', .5), ('go-', 'G4', 1), ('ing?', 'G4', 1), ('Bed-', 'A4', 1), ('time,', 'G4', 1), ('you', 'E4', 1), ('know!', 'C4', 2)]),
    L(20, [('Fluf-', 'A4', 1), ('fy', 'F4', 1), ('pil-', 'A4', 1), ('low,', 'F4', 1), ('co-', 'G4', 1), ('zy', 'F4', 1), ('toes,', 'E4', 2)]),
    L(28, [('Zzz', 'D4', 1), ('goes', 'E4', 1), ('Blor-', 'F4', 1), ('bo,', 'D4', 1), ('off', 'G4', 1), ('he', 'B3', 1), ('goes!', 'C4', 2)]),
    L(36, [('Nap,', 'C5', 1), ('nap,', 'A4', 1), ('nap', 'G4', 1), ('all', 'E4', 1), ('day!', 'G4', 2)]),
    L(44, [('I', 'E4', .5), ('choose', 'F4', .5), ('naps!', 'G4', 1), ('Hoo-', 'A4', .5), ('ray,', 'G4', 1.5), ('hoo-', 'D4', .5), ('ray!', 'C4', 3.5)]),
    # instrumental reprise under the merch moment
    L(52, [('', 'C5', 1), ('', 'A4', 1), ('', 'G4', 1), ('', 'E4', 1), ('', 'G4', 2)], instr=True),
    L(60, [('', 'E4', .5), ('', 'F4', .5), ('', 'G4', 1), ('', 'A4', .5), ('', 'G4', 1.5), ('', 'D4', .5), ('', 'C4', 3)], instr=True),
])
DUR = song.duration  # 34 s
T_MERCH, T_END = 26.0, 30.0


def build_audio(path):
    mix = A.Mix(DUR)
    song.render_music(mix)
    v = A.say("Shh! It's nap time!", CRITTERS['blorbo']['pitch'])
    mix.add(0.15, v, 0.9, voice=True)
    mix.add(0.0, A.sparkle(A.n('C6')), 0.35)
    mix.add(15.6, A.slide_whistle(900, 300, 0.4), 0.18)            # 'off he goes'
    mix.add(17.9, A.sparkle(A.n('G5')), 0.3)                      # chorus lift
    mix.add(22.4, A.say('Hooray!', 1.15), 0.8, voice=True)
    mix.add(25.9, A.sparkle(A.n('C6'), 10), 0.4)                  # merch reveal
    mix.add(26.4, A.say('Psst, grown-ups! Get the I Choose Naps tee!', 1.0), 0.85, voice=True)
    mix.add(29.95, A.pop(), 0.5)
    mix.add(30.4, A.say('Meme Critter Mart! Link in bio!', 1.08), 0.85, voice=True)
    for k, tt in enumerate([4.0, 12.0, 20.0, 28.0]):
        mix.add(tt - 0.05, A.pop(), 0.12)
    mix.render(path)


BG = vgrad('#a5b4fc', '#fbcfe8')


@functools.lru_cache(1)
def static_bg():
    im = BG.copy()
    im.alpha_composite(hills(('#c4b5fd', '#ddd6fe'), 1480))
    return im


@functools.lru_cache(1)
def moon():
    s = 4
    R = 120
    im = Image.new('RGBA', (R * 2 * s, R * 2 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, R * 2 * s, R * 2 * s], fill='#fef9c3')
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse([0, 0, R * 2 * s, R * 2 * s], fill=255)
    ImageDraw.Draw(m).ellipse([R * 0.75 * s, -R * 0.35 * s, R * 2.6 * s, R * 1.5 * s], fill=0)
    im.putalpha(m)
    return im.resize((R * 2, R * 2), Image.LANCZOS)


@functools.lru_cache(1)
def pillow():
    s = 3
    w, h = 900, 300
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * s, h * s], radius=140 * s, fill=INK)
    d.rounded_rectangle([8 * s, 8 * s, (w - 8) * s, (h - 8) * s], radius=132 * s, fill='#ffffff')
    for i in range(5):
        x = (150 + i * 150) * s
        d.line([x, 30 * s, x, (h - 30) * s], fill='#bfdbfe', width=18 * s)
    return im.resize((w, h), Image.LANCZOS)


STARS = [(np.random.default_rng(i).uniform(60, 1020), np.random.default_rng(i + 99).uniform(380, 900)) for i in range(16)]


def frame(t):
    f = static_bg().copy()
    # twinkling stars + moon + drifting clouds
    for i, (x, y) in enumerate(STARS):
        tw = 0.6 + 0.4 * math.sin(t * 3 + i * 1.7)
        place(f, star(46, '#fffbeb'), x, y, tw, tw, alpha=0.85)
    place(f, moon(), 870, 560, 1, 1, -15 + 3 * math.sin(t))
    for i, (y, sp, w) in enumerate([(560, 22, 300), (760, 14, 220), (420, 30, 260)]):
        x = (i * 400 + t * sp) % (W + 400) - 200
        place(f, cloud(w), x, y, alpha=0.9)
    if t >= T_END:
        end_card(f, song, t, T_END, hero='blorbo')
        return f
    merch = t >= T_MERCH
    if not merch:
        # bed + Blorbo
        place(f, pillow(), W / 2, 1120)
        chorus = 18.0 <= t < 26.0
        amp = 55 if chorus else 18
        eyes = 'open' if chorus and not blink(t, 1) else 'closed'
        if t < 2.0:
            amp = 6
        scale = 1 + 0.03 * math.sin(t * 2.2)
        intro_k = ease_out_back(t / 0.5) if t < 0.5 else 1
        draw_critter(f, song, 'blorbo', t, W / 2, 900, 600, amp=amp, eyes=eyes, sing=True,
                     scale=scale * intro_k, rot=4 * math.sin(song.beat(t) * math.pi / 2) if chorus else 0, shadow=False)
        # floating Zzz
        if not chorus:
            for k in range(3):
                ph = (t * 0.45 + k / 3) % 1
                place(f, text_cached('z', 70 + k * 18, '#ffffff'), 760 + ph * 130 + k * 15, 700 - ph * 330,
                      1, 1, -10, alpha=1 - ph)
        else:
            # friends join the chorus
            for i, (cid, x) in enumerate([('ghost', 170), ('fish', 910)]):
                s = pop_in(t, 18.0 + i * 0.25, 0.4)
                draw_critter(f, song, cid, t, x, 1010 - (40 if cid == 'ghost' else 0), 250, amp=45, phase=0.5 * i,
                             scale=s, seed=i + 3, floaty=(cid == 'ghost'), sing=True)
            confetti_layer(f, t, seed=5, count=34, t0=18.0, colors=('#fff7ae', '#ffffff', '#f9a8d4', '#c4b5fd'))
        # title
        if t < 4.0:
            k = pop_in(t, 0.1, 0.45)
            place(f, text_cached('THE NAP SONG', 128, '#fde047'), W / 2, 330, k, k, -3 + math.sin(t * 3) * 2)
            k2 = pop_in(t, 0.6, 0.4)
            place(f, pill('sing along!', 52, '#ffffff', '#ff4fa3'), W / 2, 470, k2, k2, 3)
        else:
            place(f, text_cached('THE NAP SONG', 70, '#fde047'), W / 2, 290, 1, 1, -2)
        draw_lyrics(f, song, t, y=1360)
    else:
        merch_moment(f, song, t, T_MERCH, ['nap-tee'], 'blorbo', 'I CHOOSE NAPS TEE')
    return f


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'out'
    import os
    os.makedirs(out, exist_ok=True)
    if '--still' in sys.argv:
        for tt in [0.4, 3.0, 6.3, 20.5, 27.5, 31.5]:
            frame(tt).convert('RGB').save(f'{out}/nap_{tt:.1f}.png')
        sys.exit()
    build_audio(f'{out}/nap_song.wav')
    render_video(frame, DUR, f'{out}/nap_song.wav', f'{out}/01_the_nap_song.mp4')
