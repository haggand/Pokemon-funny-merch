"""Video 2: 'Peekaboo Critters' - surprise box reveal song featuring all six critters."""
import os, sys, math, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import numpy as np
from PIL import Image, ImageDraw
import audio as A
from engine import Song, draw_lyrics, render_video
from gfx import *
from scenes import *

ORDER = [  # critter, name syllables, catchphrase, box color, bg colours
    ('blorbo', ['Blor-', 'bo!'], 'Zzz... naps!', '#f472b6', ('#fbcfe8', '#f9a8d4')),
    ('toast', ['Spar-', 'ky', 'Toast!'], "I'm toast!", '#38bdf8', ('#fef3c7', '#fde68a')),
    ('duck', ['Derp', 'Duck!'], 'Quack? What?', '#a855f7', ('#cffafe', '#a5f3fc')),
    ('rock', ['Grum-', 'pus!'], 'Go away.', '#f97316', ('#dcfce7', '#bbf7d0')),
    ('fish', ['Flop-', 'py', 'Fish!'], 'Splash!', '#22c55e', ('#e0f2fe', '#bae6fd')),
    ('ghost', ['Ghos-', 'ty!'], 'Boo! Hee hee!', '#facc15', ('#ede9fe', '#ddd6fe')),
]

L = lambda beat, notes, **kw: dict(beat=beat, notes=notes, **kw)
lines, chords = [], ['F', 'C']
for i, (cid, syls, _, _, _) in enumerate(ORDER):
    a = 4 + 8 * i
    lines.append(L(a, [('Peek-', 'C5', .5), ('a-', 'A4', .5), ('boo,', 'C5', 1), ('who', 'A4', .5), ('are', 'G4', .5), ('you?', 'F4', 1)]))
    mel = ['G4', 'C5'] if len(syls) == 2 else ['G4', 'A4', 'C5']
    notes = [("It's", 'E4', .5)] + [(s, m, .5 if k < len(syls) - 1 else 1) for k, (s, m) in enumerate(zip(syls, mel))]
    lines.append(L(a + 4, notes, pre=0))
    chords += ['F', 'F', 'C', 'C']
lines.append(L(52, [('Six', 'F4', 1), ('sil-', 'G4', .5), ('ly', 'A4', .5), ('crit-', 'C5', 1), ('ters,', 'A4', 1), ('peek-', 'G4', .5), ('a-', 'A4', .5), ('boo!', 'F4', 3)]))
lines.append(L(60, [('Which', 'F4', .5), ("one's", 'G4', .5), ('your', 'A4', .5), ('fa-', 'C5', 1), ('vo-', 'D5', .5), ('rite?', 'C5', 1), ('Tell', 'A4', .5), ('us', 'G4', .5), ('who!', 'F4', 3)]))
chords += ['F', 'F', 'C', 'F', 'F', 'Bb', 'C', 'F']
lines.append(L(68, [('', 'F4', 1), ('', 'G4', .5), ('', 'A4', .5), ('', 'C5', 1), ('', 'A4', 1), ('', 'G4', .5), ('', 'A4', .5), ('', 'F4', 3)], instr=True))
chords += ['F', 'F', 'C', 'F']
chords += ['Bb', 'C', 'F', 'F']
song = Song(126, chords, lines, style='pop')
DUR = song.duration
spb = song.spb
T_CHORUS, T_MERCH, T_END = 52 * spb, 68 * spb, 76 * spb
POP = [(8 + 8 * i) * spb for i in range(6)]  # box pops


def build_audio(path):
    mix = A.Mix(DUR)
    song.render_music(mix)
    mix.add(0.1, A.say("Peekaboo! Who's in the box?", 1.15), 0.9, voice=True)
    for i, (cid, syls, phrase, _, _) in enumerate(ORDER):
        tp = POP[i]
        mix.add(tp - 1 * spb, A.snare_roll(1 * spb), 0.25)
        mix.add(tp, A.pop(), 0.55)
        mix.add(tp, A.boing(260), 0.3)
        mix.add(tp + 0.05, A.sparkle(A.n('C6'), 6, 0.035), 0.25)
        v = A.say(phrase, CRITTERS[cid]['pitch'])
        if cid == 'ghost':
            v = A.echo(v, 0.11, 0.3)
        mix.add(tp + 2.4 * spb, v, 0.85, voice=True)
    mix.add(T_CHORUS - 0.1, A.sparkle(A.n('F5'), 10), 0.35)
    mix.add(T_MERCH - 0.1, A.sparkle(A.n('C6'), 10), 0.4)
    mix.add(T_MERCH + 0.35, A.say('Psst, grown-ups! Every critter comes on tees and hoodies!', 1.02), 0.85, voice=True)
    mix.add(T_END + 0.3, A.say('Meme Critter Mart! Link in bio!', 1.08), 0.85, voice=True)
    mix.render(path)


@functools.lru_cache(8)
def box_parts(color):
    s = 3
    bw, bh, lw, lh = 440, 300, 500, 110
    body = Image.new('RGBA', (bw * s, bh * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle([0, 0, bw * s - 1, bh * s - 1], radius=24 * s, fill=INK)
    d.rounded_rectangle([7 * s, 0, (bw - 7) * s, (bh - 7) * s], radius=20 * s, fill=color)
    d.rectangle([(bw / 2 - 32) * s, 0, (bw / 2 + 32) * s, (bh - 7) * s], fill='#ffffff')
    d.rectangle([(bw / 2 - 32) * s, 0, (bw / 2 - 26) * s, (bh - 7) * s], fill=INK)
    d.rectangle([(bw / 2 + 26) * s, 0, (bw / 2 + 32) * s, (bh - 7) * s], fill=INK)
    for k in range(6):  # polka dots
        x = (60 + (k % 3) * 140 + (40 if k >= 3 else 0)) * s
        y = (80 + (k // 3) * 120) * s
        if abs(x / s - bw / 2) > 60:
            d.ellipse([x - 18 * s, y - 18 * s, x + 18 * s, y + 18 * s], fill=(255, 255, 255, 120))
    lid = Image.new('RGBA', (lw * s, (lh + 70) * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(lid)
    # bow
    for sgn in (-1, 1):
        cx = lw / 2 + sgn * 52
        d.ellipse([(cx - 58) * s, 0, (cx + 58) * s, 86 * s], fill=INK)
        d.ellipse([(cx - 50) * s, 8 * s, (cx + 50) * s, 78 * s], fill='#ffffff')
    d.rounded_rectangle([0, 60 * s, lw * s - 1, (lh + 70) * s - 1], radius=22 * s, fill=INK)
    d.rounded_rectangle([7 * s, 67 * s, (lw - 7) * s, (lh + 63) * s], radius=18 * s, fill=color)
    d.rectangle([(lw / 2 - 32) * s, 67 * s, (lw / 2 + 32) * s, (lh + 63) * s], fill='#ffffff')
    d.ellipse([(lw / 2 - 26) * s, 26 * s, (lw / 2 + 26) * s, 78 * s], fill=INK)
    d.ellipse([(lw / 2 - 19) * s, 33 * s, (lw / 2 + 19) * s, 71 * s], fill='#ffffff')
    return body.resize((bw, bh), Image.LANCZOS), lid.resize((lw, lh + 70), Image.LANCZOS)


BOX_Y = 1130  # body centre


def found_row(f, t, upto):
    for i, (cid, *_rest) in enumerate(ORDER):
        x = 170 + i * 148
        y = 300
        if i < upto:
            s = pop_in(t, POP[i] + 0.6, 0.35)
            place(f, disc(128, (255, 255, 255, 230), INK, 5), x, y)
            place(f, critter(cid, 112), x, y, s, s)
        else:
            place(f, disc(128, (255, 255, 255, 110)), x, y)
            place(f, text_cached('?', 64, '#ffffff'), x, y + 4)


def frame(t):
    if t >= T_END:
        f = Image.new('RGBA', (W, H), '#ff8ac6')
        end_card(f, song, t, T_END, hero='duck')
        return f
    b = song.beat(t)
    if t < T_CHORUS:
        rnd = max(0, min(5, int((b - 4) // 8))) if b >= 4 else 0
        cid, syls, phrase, color, (c1, c2) = ORDER[rnd]
        f = rays(t * 18, c1, c2, 16, W / 2, 900)
        found = rnd if t < POP[rnd] else rnd + 1
        if t < 4 * spb:
            k = pop_in(t, 0.1, 0.45)
            place(f, text_cached('PEEKABOO', 150, '#ff4fa3'), W / 2, 330, k, k, -4 + 2 * math.sin(t * 4))
            k2 = pop_in(t, 0.35, 0.45)
            place(f, text_cached('CRITTERS!', 120, '#fde047'), W / 2, 480, k2, k2, 3)
        else:
            found_row(f, t, found)
        body, lid = box_parts(color)
        tp = POP[rnd]
        if t < tp:
            # box wiggles harder as the pop gets closer
            into = (b - (4 + 8 * rnd)) / 4 if b >= 4 else 0.15
            wig = (3 + 9 * max(0, into)) * math.sin(t * (14 + 10 * into))
            hop = abs(math.sin(math.pi * b)) * (10 + 40 * max(0, into) ** 2)
            place(f, disc(380, (31, 18, 53, 45)), W / 2, BOX_Y + 170, 1.3, 0.2)
            place(f, body, W / 2, BOX_Y - hop, 1, 1, wig * 0.5)
            place(f, lid, W / 2, BOX_Y - 175 - hop - 4 * abs(wig), 1, 1, wig)
        else:
            lt = t - tp
            # critter springs out
            k = ease_out_back(lt / 0.45, 2.2)
            cy = BOX_Y - 150 - 360 * k
            draw_critter(f, song, cid, t, W / 2, cy, 470, amp=25 if lt > 0.5 else 0, scale=max(0.01, k),
                         shadow=False, seed=rnd, floaty=(cid == 'ghost' and lt > 0.5),
                         sing=False, eyes=None)
            place(f, disc(380, (31, 18, 53, 45)), W / 2, BOX_Y + 170, 1.3, 0.2)
            place(f, body, W / 2, BOX_Y, 1, 1)
            # lid flies off spinning
            if lt < 1.2:
                place(f, lid, W / 2 + 900 * lt, BOX_Y - 175 - 1300 * lt + 1500 * lt * lt, 1, 1, -260 * lt)
            confetti_layer(f, t, seed=20 + rnd, count=40, t0=tp - 0.4)
            nk = pop_in(t, tp + 0.15, 0.35)
            name = CRITTERS[cid]['name'].upper()
            place(f, pill(name, 64, '#ffffff', INK), W / 2, BOX_Y - 30, nk, nk, -3)
        draw_lyrics(f, song, t, y=1440)
        return f
    f = rays(t * 25, '#e0f2fe', '#bae6fd', 16, W / 2, 900)
    if t < T_MERCH:
        found_row(f, t, 6)
        for i, (cid, *_r) in enumerate(ORDER):
            row, col = divmod(i, 3)
            draw_critter(f, song, cid, t, 230 + col * 310, 640 + row * 330, 270, amp=50, phase=0.5 * (i % 2),
                         seed=i, sing=True, floaty=(cid == 'ghost'))
        if t > 60 * spb:
            k = pop_in(t, 60 * spb, 0.4)
            place(f, pill('Comment your favorite!', 52, '#ffffff', '#ff4fa3'), W / 2, 1220, k, k, -2)
        confetti_layer(f, t, seed=40, count=40, t0=T_CHORUS)
        draw_lyrics(f, song, t, y=1440)
        return f
    merch_moment(f, song, t, T_MERCH, ['nap-tee', 'toast-tee', 'duck-tee', 'ghost-hoodie'], 'duck',
                 'TEES, HOODIES & MORE')
    return f


if __name__ == '__main__':
    import os
    out = sys.argv[1] if len(sys.argv) > 1 else 'out'
    os.makedirs(out, exist_ok=True)
    if '--still' in sys.argv:
        for tt in [0.5, 3.0, 4.3, 9.0, 22.5, 26.0, 30.0, 33.8, 38.0]:
            frame(tt).convert('RGB').save(f'{out}/peek_{tt:.1f}.png')
        sys.exit()
    build_audio(f'{out}/peekaboo.wav')
    render_video(frame, DUR, f'{out}/peekaboo.wav', f'{out}/02_peekaboo_critters.mp4')
