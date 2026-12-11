"""Video 3: 'Do the Floppy Flop' - a dance-along challenge starring Floppy Fish."""
import os, sys, math, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import numpy as np
from PIL import Image, ImageDraw
import audio as A
from engine import Song, draw_lyrics, render_video
from gfx import *
from scenes import *

L = lambda beat, notes, **kw: dict(beat=beat, notes=notes, **kw)
L1a = [('Flop', 'G4', .5), ('to', 'G4', .5), ('the', 'A4', .5), ('left!', 'C5', 1.5)]
L1b = [('Flop', 'G4', .5), ('to', 'G4', .5), ('the', 'A4', .5), ('right!', 'D5', 1.5)]
L4 = [('Flop-', 'G4', .5), ('py', 'G4', .5), ('Flop,', 'C5', 1), ('now', 'B4', .5), ('hit', 'A4', .5), ('the', 'G4', .5), ('ground!', 'C5', 1.5)]
song = Song(124, style='dance', transpose=2, chords=[
    'C', 'C', 'G', 'G',                   # intro
    'C', 'C', 'G', 'G',                   # left / right
    'Am', 'F', 'G', 'G',                  # wiggle
    'C', 'C', 'F', 'F',                   # spin
    'F', 'G', 'C', 'C',                   # hit the ground
    'C', 'C', 'G', 'G', 'F', 'G', 'C', 'C',  # everybody now
    'C', 'C', 'G', 'G',                   # merch
    'F', 'G', 'C', 'C',                   # end
], lines=[
    L(8, L1a), L(12, L1b),
    L(16, [('Wig-', 'E5', .5), ('gle', 'D5', .5), ('your', 'C5', .5), ('fins', 'A4', 1), ('and', 'G4', .5), ('hold', 'G4', 1), ('on', 'A4', .5), ('tight!', 'B4', 3)]),
    L(24, [('Splish,', 'E4', 1), ('splash,', 'G4', 1), ('spin', 'C5', 1), ('a-', 'B4', .5), ('round,', 'A4', 2.5)]),
    L(32, L4),
    L(40, L1a), L(44, L1b), L(48, L4),
    L(56, [(s, m, b) for s, m, b in [('', 'G4', .5), ('', 'G4', .5), ('', 'A4', .5), ('', 'C5', 1.5), ('', 'G4', 1), ('', 'G4', .5), ('', 'G4', .5), ('', 'A4', .5), ('', 'D5', 2.5)]], instr=True),
])
DUR = song.duration
spb = song.spb
T_MERCH, T_END = 56 * spb, 64 * spb
SHOUTS = [11, 15, 37.5, 43, 47, 53.5]  # beats where everyone yells FLOP!
# dance moves: (start beat, end beat, move)
MOVES = [(8, 11, 'left'), (11, 12, 'flop'), (12, 15, 'right'), (15, 16, 'flop'), (16, 24, 'wiggle'),
         (26.5, 29, 'spin'), (35.5, 37.5, 'drop'), (37.5, 40, 'flat'),
         (40, 43, 'left'), (43, 44, 'flop'), (44, 47, 'right'), (47, 48, 'flop'), (51.5, 53.5, 'drop'), (53.5, 56, 'flat')]


def pose(b):
    """Returns dx, dy, rot, sx, sy for the dance at beat b."""
    dx = dy = rot = 0.0
    sx = sy = 1.0
    for b0, b1, mv in MOVES:
        if not (b0 <= b < b1):
            continue
        p = (b - b0) / (b1 - b0)
        if mv in ('left', 'right'):
            sgn = -1 if mv == 'left' else 1
            k = ease_out_back(min(1, p * 3))
            dx = sgn * 210 * k
            rot = -sgn * 14 * k + 6 * math.sin(b * math.pi * 2)
        elif mv == 'flop':
            k = math.sin(math.pi * p)
            sy, sx = 1 - 0.38 * k, 1 + 0.3 * k
            dy = 60 * k
        elif mv == 'wiggle':
            rot = 18 * math.sin(b * math.pi * 2)
            sx = 1 + 0.06 * math.sin(b * math.pi * 4)
        elif mv == 'spin':
            rot = -360 * ease_out(p)
            dy = -120 * math.sin(math.pi * p)
        elif mv == 'drop':
            dy = -160 * math.sin(math.pi * p * 0.5) if p < 0.6 else -160 + 400 * (p - 0.6) / 0.4
            rot = 30 * p
        elif mv == 'flat':
            k = max(0, 1 - p * 1.6)
            sy, sx = 1 - 0.5 * k, 1 + 0.35 * k
            dy = 110 * k
            rot = 90 * k * 0.3
    return dx, dy, rot, sx, sy


def build_audio(path):
    mix = A.Mix(DUR)
    song.render_music(mix)
    mix.add(0.1, A.say("It's time to do the Floppy Flop!", CRITTERS['fish']['pitch']), 0.9, voice=True)
    for b in SHOUTS:
        mix.add(b * spb, A.say('Flop!', 1.2), 0.75, voice=True)
        mix.add(b * spb, A.flop_sfx(), 0.5)
    mix.add(26.5 * spb, A.whoosh(2.4 * spb), 0.35)
    mix.add(35.5 * spb, A.slide_whistle(400, 1200, 1.0 * spb), 0.2)
    mix.add(51.5 * spb, A.slide_whistle(400, 1200, 1.0 * spb), 0.2)
    mix.add(39.2 * spb, A.say('Everybody now!', 1.15), 0.85, voice=True)
    mix.add(T_MERCH - 0.1, A.sparkle(A.n('D6'), 10), 0.4)
    mix.add(T_MERCH + 0.35, A.say('Psst, grown-ups! Flop into the Splash Zone shorts!', 1.02), 0.85, voice=True)
    mix.add(T_END + 0.3, A.say('Meme Critter Mart! Link in bio!', 1.08), 0.85, voice=True)
    mix.render(path)


BG = vgrad('#67e8f9', '#0284c7')


@functools.lru_cache(1)
def sand():
    s = 2
    im = Image.new('RGBA', (W * s, H * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([-600 * s, 1500 * s, 1700 * s, 2600 * s], fill='#fde68a')
    d.ellipse([-300 * s, 1560 * s, 400 * s, 1700 * s], fill='#fcd34d')
    return im.resize((W, H), Image.LANCZOS)


@functools.lru_cache(4)
def seaweed(h, color):
    s = 3
    im = Image.new('RGBA', (120 * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(60 * s + 28 * s * math.sin(y / 70), y * s) for y in range(0, h, 8)]
    d.line(pts, fill=color, width=26 * s, joint='curve')
    return im.resize((120, h), Image.LANCZOS)


BUB = [(np.random.default_rng(i).uniform(40, 1040), np.random.default_rng(i + 50).uniform(0, 1),
        np.random.default_rng(i + 90).integers(18, 46)) for i in range(18)]


def background(t):
    f = BG.copy()
    for i, (x, ph, r) in enumerate(BUB):
        y = H - ((t * 160 + ph * H) % (H + 100))
        place(f, disc(int(r), (255, 255, 255, 90), (255, 255, 255, 200), 3), x + 18 * math.sin(t * 2 + i), y)
    for k, (x, h, c) in enumerate([(90, 520, '#22c55e'), (180, 380, '#16a34a'), (960, 460, '#22c55e'), (1030, 320, '#16a34a')]):
        place(f, seaweed(h, c), x, 1700, 1, 1, 6 * math.sin(t * 1.6 + k), anchor='bottom')
    f.alpha_composite(sand())
    return f


DANCERS2 = [('blorbo', 230, 700), ('toast', 540, 680), ('duck', 850, 700), ('rock', 230, 1030), ('fish', 540, 1010), ('ghost', 850, 1030)]


def frame(t):
    f = background(t)
    if t >= T_END:
        end_card(f, song, t, T_END, hero='fish')
        return f
    if t >= T_MERCH:
        merch_moment(f, song, t, T_MERCH, ['fish-shorts', 'fish-hoodie'], 'fish', 'SPLASH ZONE SHORTS + HOODIE')
        return f
    b = song.beat(t)
    dx, dy, rot, sx, sy = pose(b)
    bob = -abs(math.sin(math.pi * b)) * 22
    if b < 40:
        intro = b < 8
        size = 560
        k = ease_out_back(t / 0.5) if t < 0.5 else 1
        if intro:
            rot = 10 * math.sin(b * math.pi)
        place(f, disc(340, (31, 18, 53, 50)), W / 2 + dx, 1180, 1.2 * sx, 0.22)
        e = 'closed' if blink(t, 2) else 'open'
        m = 'open' if song.singing(t) or any(bb <= b < bb + 0.7 for bb in SHOUTS) else 'closed'
        place(f, critter('fish', size, e, m), W / 2 + dx, 870 + dy + bob, sx * k, sy * k, rot)
        if intro:
            k1 = pop_in(t, 0.1, 0.45)
            place(f, text_cached('DO THE', 96, '#ffffff'), W / 2, 300, k1, k1, -3)
            k2 = pop_in(t, 0.35, 0.45)
            place(f, text_cached('FLOPPY FLOP!', 132, '#fde047'), W / 2, 430, k2, k2, 2 + 2 * math.sin(t * 5))
            k3 = pop_in(t, 1.2, 0.4)
            place(f, pill('dance along!', 52, '#ffffff', '#ff4fa3'), W / 2, 560, k3, k3, -3)
        else:
            place(f, text_cached('THE FLOPPY FLOP', 66, '#fde047'), W / 2, 290, 1, 1, -2)
    else:
        # everybody dances
        kb = pop_in(t, 39 * spb, 0.4)
        place(f, text_cached('EVERYBODY NOW!', 104, '#fde047'), W / 2, 330, kb, kb, -3 + 2 * math.sin(t * 6))
        place(f, pill('#FloppyFlopChallenge', 46, '#ffffff', '#7c3aed'), W / 2, 460, kb, kb, 2)
        for i, (cid, x, y) in enumerate(DANCERS2):
            s = pop_in(t, 39 * spb + i * 0.08, 0.35)
            ddx = dx * 0.45
            place(f, disc(170, (31, 18, 53, 45)), x + ddx, y + 140, sx * s, 0.22 * s)
            e = 'closed' if blink(t, i) else 'open'
            m = 'open' if song.singing(t) or any(bb <= b < bb + 0.7 for bb in SHOUTS) else 'closed'
            place(f, critter(cid, 270, e, m), x + ddx, y + dy * 0.5 + bob * (1 + 0.2 * (i % 2)), sx * s, sy * s, rot)
    # move callouts
    for b0, b1, mv in MOVES:
        if b0 <= b < b1 and mv in ('left', 'right', 'flop', 'spin', 'flat', 'wiggle'):
            word = {'left': '< LEFT!', 'right': 'RIGHT! >', 'flop': 'FLOP!', 'spin': 'SPIN!', 'flat': 'FLOP!', 'wiggle': 'WIGGLE!'}[mv]
            if mv in ('flop', 'flat') and b > b0 + 0.9:
                continue
            kk = pop_in(b * spb, b0 * spb, 0.25)
            col = {'left': '#38bdf8', 'right': '#f472b6', 'flop': '#fb923c', 'flat': '#fb923c', 'spin': '#a3e635', 'wiggle': '#c084fc'}[mv]
            x = {'left': 270, 'right': 810}.get(mv, W / 2)
            y = 1170 if b < 40 else 1230
            size = 110 if mv in ('flop', 'flat') else 92
            place(f, text_cached(word, size, col), x, y, kk, kk, -6 if mv != 'right' else 6)
            if mv in ('flop', 'flat'):
                sparkles(f, t, W / 2, 1000 if b < 40 else 900, 360, 8, seed=int(b0), color='#ffffff')
    draw_lyrics(f, song, t, y=1420)
    return f


if __name__ == '__main__':
    import os
    out = sys.argv[1] if len(sys.argv) > 1 else 'out'
    os.makedirs(out, exist_ok=True)
    if '--still' in sys.argv:
        for tt in [0.8, 4.6, 5.5, 8.5, 13.6, 18.2, 21.0, 24.0, 28.5, 32.0]:
            frame(tt).convert('RGB').save(f'{out}/flop_{tt:.1f}.png')
        sys.exit()
    build_audio(f'{out}/floppy.wav')
    render_video(frame, DUR, f'{out}/floppy.wav', f'{out}/03_floppy_flop_dance.mp4')
