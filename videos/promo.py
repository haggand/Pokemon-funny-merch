"""Five short promo clips (10-20 s) for the live shop. Usage: python3 promo.py OUTDIR [clip ...] [--still]"""
import os, sys, math, functools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit'))
import numpy as np
from PIL import Image, ImageDraw
import audio as A
import gfx
from engine import Song, render_video
from gfx import *
from scenes import *

gfx.REPO_ART = os.environ.get('ART_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'assets', 'art'))
URL = 'memecrittermart.com'
NARR = 1.0  # narrator pitch


# ---------------- shared pieces ----------------

def make_song(bpm, bars, chords, riff, style='dance', lead_gain=0.32):
    """Instrumental loop: riff (list of notes over 2 bars) repeated."""
    lines = [dict(beat=b, notes=riff, instr=True) for b in range(0, bars * 4, 8)]
    s = Song(bpm, (chords * 20)[:bars * 2], lines, style=style)
    s.lead_gain = lead_gain
    return s


RIFF_A = [('', 'C5', .5), ('', 'E5', .5), ('', 'G5', .5), ('', 'E5', .5), ('', 'A5', 1), ('', 'G5', 1),
          ('', 'E5', .5), ('', 'D5', .5), ('', 'C5', 1), (None, None, 2)]
RIFF_B = [('', 'A4', .5), (None, None, .5), ('', 'A4', .5), ('', 'C5', .5), ('', 'D5', 1), ('', 'C5', .5), ('', 'A4', .5),
          ('', 'G4', 1), ('', 'A4', 1), (None, None, 2)]


def slam(f, k, base, x, y, size, rot=0):
    """Text that slams in: big -> normal."""
    if k <= 0:
        return
    sc = 1 + 1.4 * (1 - ease_out(k))
    place(f, base, x, y, sc, sc, rot, alpha=min(1, k * 3))


def shake(f, t, t0, mag=26, dur=0.35):
    if not (t0 <= t < t0 + dur):
        return f
    k = 1 - (t - t0) / dur
    dx = int(mag * k * math.sin(t * 90))
    dy = int(mag * k * math.cos(t * 77))
    g = Image.new('RGBA', f.size, (31, 18, 53, 255))
    g.paste(f, (dx, dy))
    return g


def price_tag(f, t, t0, name, price, y=1300):
    k = pop_in(t, t0, 0.35)
    sz = fit_size(name, 900, 84, 50)
    place(f, text_cached(name, sz, '#ffffff'), W / 2, y, k, k)
    place(f, pill(price, 62, INK, '#fde047'), W / 2, y + 115, k, k, -3)


PRICES = {}
for line in open(os.path.join(os.path.dirname(gfx.REPO_ART.rstrip('/')), '..', '..', 'data', 'products.csv')).read().splitlines()[1:]:
    import csv
    row = next(csv.reader([line]))
    PRICES[row[0]] = (row[1], f'${row[6]}')
_dp = os.path.join(os.path.dirname(gfx.REPO_ART.rstrip('/')), '..', '..', 'data', 'drop-products.csv')
if os.path.exists(_dp):
    import csv as _csv
    for row in _csv.DictReader(open(_dp)):
        PRICES[row['id']] = (row['name'], f"${row['price']}")


def game_hook(f, song, t, t0, dur=3.2):
    """Mini Critter Catch: critters drop into a basket, score fills, '10% OFF' stamp."""
    lt = t - t0
    k = pop_in(t, t0, 0.3)
    place(f, text_cached('PLAY THE GAME', 92, '#ffffff'), W / 2, 330, k, k, -2)
    place(f, text_cached('WIN 10% OFF', 120, '#fde047'), W / 2, 460, k, k, 2)
    # game card
    card = game_card()
    place(f, card, W / 2, 900, k, k)
    if k < 0.9:
        return
    n_drop = 7
    caught = 0
    bx = W / 2
    for i in range(n_drop):
        ts = i * (dur - 1.0) / n_drop
        x = 330 + ((i * 263) % 420)
        p = (lt - ts) / 0.55
        if p < 0:
            continue
        if p >= 1:
            caught += 1
            continue
        cid = END_ROW[i % 6]
        place(f, critter(cid, 120), x, 640 + p * 420, 1, 1, p * 90)
    # basket follows the next critter
    nxt = min(n_drop - 1, int(lt / ((dur - 1.0) / n_drop)))
    bx = 330 + ((nxt * 263) % 420)
    place(f, basket(), bx, 1120)
    score = min(15, caught * 2 + (1 if caught >= n_drop else 0))
    place(f, text_cached(f'SCORE {score}/15', 56, '#ffffff'), W / 2, 620)
    if lt > dur - 0.9:
        sk = pop_in(t, t0 + dur - 0.9, 0.3)
        place(f, pill('YOU WIN 10% OFF!', 74, '#ffffff', '#ff4fa3'), W / 2, 900, sk, sk, -6)
        confetti_layer(f, t, seed=77, count=40, t0=t0 + dur - 0.9)
    place(f, text_cached('Critter Catch is on the site', 50, '#ffffff'), W / 2, 1330, k, k)


@functools.lru_cache(1)
def game_card():
    s = 3
    w, h = 760, 720
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=48 * s, fill=INK)
    d.rounded_rectangle([10 * s, 10 * s, (w - 10) * s, (h - 10) * s], radius=40 * s, fill='#7dd3fc')
    d.rounded_rectangle([10 * s, (h - 120) * s, (w - 10) * s, (h - 10) * s], radius=40 * s, fill='#86efac')
    return im.resize((w, h), Image.LANCZOS)


@functools.lru_cache(1)
def basket():
    s = 3
    w, h = 200, 110
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.chord([0, -h * s, w * s - 1, h * s - 1], 0, 180, fill=INK)
    d.chord([9 * s, -h * s + 9 * s, (w - 9) * s, (h - 9) * s], 0, 180, fill='#f472b6')
    d.rectangle([0, 0, w * s, 14 * s], fill=INK)
    return im.resize((w, h), Image.LANCZOS)


def promo_end(f, song, t, t0, hero=None, extra=None):
    bg = rays(t * 25, '#ff8ac6', '#ffb3da', 18, W / 2, 820)
    f.alpha_composite(bg)
    confetti_layer(f, t, seed=11, count=40, t0=t0)
    k = pop_in(t, t0, 0.35)
    place(f, text_cached('MEME', 140, '#fde047'), W / 2, 360, k, k, -3)
    place(f, text_cached('CRITTER MART', 112, '#ffffff'), W / 2, 500, k, k, 2)
    for i, cid in enumerate(END_ROW):
        s = pop_in(t, t0 + 0.1 + 0.06 * i, 0.3)
        row, col = divmod(i, 3)
        big = 1.2 if cid == hero else 1.0
        draw_critter(f, song, cid, t, 230 + col * 310, 760 + row * 260, 220, amp=30, phase=i * 0.5,
                     scale=s * big, seed=i, floaty=(cid == 'ghost'))
    ck = pop_in(t, t0 + 0.35, 0.3)
    place(f, pill('link in bio', 64, '#ffffff', '#7c3aed'), W / 2, 1150, ck, ck, -2)
    place(f, text_cached(URL, 76, '#ffffff'), W / 2, 1265, ck, ck)
    gk = pop_in(t, t0 + 0.6, 0.3)
    place(f, pill('Play Critter Catch: win 10% off', 46, INK, '#fde047'), W / 2, 1375, gk, gk, 2)
    if extra:
        ek = pop_in(t, t0 + 0.8, 0.3)
        place(f, pill(extra, 46, '#ffffff', '#ff4fa3'), W / 2, 1475, ek, ek, -2)


def finish(f):
    ad_tag(f)
    return f


def base_bg(c1, c2):
    return _bg(c1, c2).copy()


@functools.lru_cache(8)
def _bg(c1, c2):
    return vgrad(c1, c2)


def show_product(f, t, t0, pid, cid, song, y=820, size=640, out=None, critter_side=1):
    """Product swings in, owner critter bounces beside it."""
    k = pop_in(t, t0, 0.4)
    if out is not None and t > out - 0.25:
        k *= max(0, (out - t) / 0.25)
    wob = 4 * math.sin((t - t0) * 5)
    place(f, disc(760, (255, 255, 255, 120)), W / 2, y, k, k)
    sparkles(f, t, W / 2, y, 380, 8, seed=hash(pid) % 100)
    place(f, product(pid, size), W / 2, y, k, k, wob)
    ck = pop_in(t, t0 + 0.25, 0.35)
    if out is not None and t > out - 0.25:
        ck *= max(0, (out - t) / 0.25)
    draw_critter(f, song, cid, t, W / 2 + critter_side * 330, y + 260, 250, amp=34, scale=ck, seed=3)


# ---------------- clip 1: nap resolution ----------------

def clip_nap():
    song = make_song(120, 8, ['F', 'C', 'Am', 'G'], RIFF_A, style='pop')
    D = song.duration  # 16 s
    T_GAME, T_END = 9.2, 12.6

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('My 2027 resolution?', NARR), 0.9, voice=True)
        mix.add(2.6, A.kick(), 0.8)
        mix.add(2.6, A.flop_sfx(), 0.6)
        mix.add(2.65, A.say('Naps.', CRITTERS['blorbo']['pitch']), 0.9, voice=True)
        mix.add(3.8, A.whoosh(0.4), 0.3)
        mix.add(4.1, A.say('And I will be dressed for it.', CRITTERS['blorbo']['pitch']), 0.85, voice=True)
        mix.add(6.6, A.whoosh(0.4), 0.3)
        mix.add(T_GAME, A.sparkle(A.n('C6')), 0.3)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.85, voice=True)
        mix.add(T_END + 0.35, A.say('Meme Critter Mart. Link in bio.', NARR), 0.85, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg('#c7d2fe', '#fbcfe8')
        if t >= T_END:
            promo_end(f, song, t, T_END, 'blorbo')
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < 3.8:
            place(f, text_cached('my 2027 resolution:', 84, '#ffffff'), W / 2, 380)
            breathe = 1 + 0.04 * math.sin(t * 4)
            place(f, critter('blorbo', 620, 'closed', 'open' if 2.65 < t < 3.0 else 'closed'), W / 2, 950, breathe, 2 - breathe)
            if t >= 2.6:
                slam(f, (t - 2.6) / 0.3, text_cached('NAPS.', 200, '#fde047'), W / 2, 1380, 200)
            else:
                for kk in range(3):
                    ph = (t * 0.8 + kk / 3) % 1
                    place(f, text_cached('z', 90, '#ffffff'), 760 + ph * 160, 700 - ph * 300, 1, 1, alpha=1 - ph)
            return finish(shake(f, t, 2.6))
        show_product(f, t, 3.8, 'nap-tee', 'blorbo', song, out=6.6)
        if t < 6.6:
            price_tag(f, t, 4.0, *PRICES['nap-tee'])
        show_product(f, t, 6.6, 'nap-hoodie', 'blorbo', song, critter_side=-1) if t >= 6.6 else None
        if t >= 6.6:
            price_tag(f, t, 6.8, *PRICES['nap-hoodie'])
        place(f, text_cached('dressed for it', 80, '#ffffff'), W / 2, 330, 1, 1, -2)
        return finish(f)

    return 'promo1_nap_resolution', D, audio, frame


# ---------------- clip 2: Grumpus mood ----------------

def clip_grumpus():
    song = make_song(112, 8, ['Am', 'F', 'C', 'G'], RIFF_B, style='pop')
    D = song.duration  # 17.1 s
    T_GAME, T_END = 10.2, 13.6

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say("Me when someone says 'rise and shine'.", NARR), 0.9, voice=True)
        mix.add(2.7, A.kick(), 0.9)
        mix.add(2.7, A.snare_roll(0.15), 0.4)
        mix.add(2.8, A.say('No.', CRITTERS['rock']['pitch']), 1.0, voice=True)
        mix.add(3.9, A.whoosh(0.4), 0.3)
        mix.add(4.1, A.say('Finally. Clothes that match my mood.', CRITTERS['rock']['pitch']), 0.85, voice=True)
        mix.add(7.2, A.whoosh(0.4), 0.3)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.85, voice=True)
        mix.add(T_END + 0.35, A.say('Meme Critter Mart. Link in bio.', NARR), 0.85, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg('#d9f99d', '#86efac')
        if t >= T_END:
            promo_end(f, song, t, T_END, 'rock')
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < 3.9:
            place(f, text_cached('me when someone says', 78, '#ffffff'), W / 2, 340)
            place(f, text_cached('"rise and shine"', 104, '#fde047'), W / 2, 460)
            if t >= 2.7:
                k = (t - 2.7) / 0.2
                drop = max(0, 1 - ease_out(k))
                place(f, critter('rock', 640, 'open', 'open' if 2.8 < t < 3.2 else 'closed'), W / 2, 960 - 900 * drop)
                slam(f, (t - 2.75) / 0.25, text_cached('NO.', 220, '#ef4444'), W / 2, 1390, 220)
            else:
                # sun cheerfully rising
                sk = ease_out(t / 2.4)
                place(f, disc(300, '#fde047', INK, 6), W / 2, 1150 - 300 * sk)
            return finish(shake(f, t, 2.7, 34))
        show_product(f, t, 3.9, 'rock-tee', 'rock', song, out=7.2)
        if t < 7.2:
            price_tag(f, t, 4.1, *PRICES['rock-tee'])
        if t >= 7.2:
            show_product(f, t, 7.2, 'rock-sweats', 'rock', song, critter_side=-1)
            price_tag(f, t, 7.4, *PRICES['rock-sweats'])
        place(f, text_cached('Grumpus approved', 80, '#ffffff'), W / 2, 330, 1, 1, -2)
        return finish(f)

    return 'promo2_grumpus_mood', D, audio, frame


# ---------------- clip 3: the 10% off game ----------------

def clip_game():
    song = make_song(128, 8, ['C', 'G', 'Am', 'F'], RIFF_A, style='dance')
    D = song.duration  # 15 s
    T_SHOP, T_END = 8.6, 11.6

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('Can you catch fifteen critters in twenty seconds?', NARR), 0.9, voice=True)
        for i in range(12):
            mix.add(2.4 + i * 0.42, A.pop(), 0.35)
        mix.add(7.6, A.sparkle(A.n('C6'), 10), 0.45)
        mix.add(7.7, A.say('Ten percent off. Easy.', CRITTERS['duck']['pitch']), 0.9, voice=True)
        mix.add(T_SHOP + 0.2, A.say('Spend it on these.', NARR), 0.85, voice=True)
        mix.add(T_END + 0.35, A.say('Meme Critter Mart. Link in bio.', NARR), 0.85, voice=True)
        mix.render(path)

    def frame(t):
        f = rays(t * 20, '#bae6fd', '#7dd3fc', 16, W / 2, 900)
        if t >= T_END:
            promo_end(f, song, t, T_END, 'duck')
            return finish(f)
        if t >= T_SHOP:
            k = pop_in(t, T_SHOP, 0.3)
            place(f, text_cached('spend it on these', 92, '#ffffff'), W / 2, 330, k, k, -2)
            for i, pid in enumerate(['duck-tee', 'ghost-hoodie', 'toast-sweats', 'fish-shorts']):
                s = pop_in(t, T_SHOP + 0.1 + i * 0.15, 0.35)
                x, y = [(300, 640), (780, 640), (300, 1090), (780, 1090)][i]
                place(f, product(pid, 360), x, y, s, s, 3 * math.sin(t * 4 + i))
                place(f, pill(PRICES[pid][1], 50, INK, '#fde047'), x, y + 185, s, s, -3)
            return finish(f)
        if t < 2.0:
            k = pop_in(t, -0.1, 0.3)
            place(f, text_cached('can you catch', 96, '#ffffff'), W / 2, 380, k, k, -2)
            k2 = pop_in(t, 0.25, 0.3)
            place(f, text_cached('15 CRITTERS', 150, '#fde047'), W / 2, 540, k2, k2, 2)
            k3 = pop_in(t, 0.6, 0.3)
            place(f, text_cached('in 20 seconds?', 96, '#ffffff'), W / 2, 700, k3, k3, -1)
            draw_critter(f, song, 'duck', t, W / 2, 1060, 420, amp=40, seed=1)
            return finish(f)
        # gameplay
        place(f, game_card_big(), W / 2, 880)
        lt = t - 2.0
        caught = min(15, int(lt / 0.42) + (1 if lt > 0.42 else 0))
        for i in range(16):
            ts = i * 0.42 - 0.6
            p = (lt - ts) / 0.6
            if 0 <= p < 1:
                x = 260 + ((i * 311) % 560)
                place(f, critter(END_ROW[i % 6], 130), x, 480 + p * 700, 1, 1, 120 * p)
        nxt = min(15, int((lt + 0.6) / 0.42))
        tx = 260 + ((nxt * 311) % 560)
        place(f, basket(), tx, 1180, 1.2, 1.2)
        secs = max(0, 20 - int(lt * 3.2))
        place(f, text_cached(f'{min(15, caught)}/15', 110, '#fde047'), 300, 330)
        place(f, text_cached(f'0:{secs:02d}', 90, '#ffffff'), 800, 330)
        if lt > 5.6:
            sk = pop_in(t, 7.6, 0.3)
            place(f, pill('10% OFF UNLOCKED!', 76, '#ffffff', '#ff4fa3'), W / 2, 860, sk, sk, -6)
            confetti_layer(f, t, seed=8, count=50, t0=7.6)
        return finish(f)

    return 'promo3_win_10_percent', D, audio, frame


@functools.lru_cache(1)
def game_card_big():
    s = 3
    w, h = 900, 1000
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=56 * s, fill=INK)
    d.rounded_rectangle([12 * s, 12 * s, (w - 12) * s, (h - 12) * s], radius=46 * s, fill='#e0f2fe')
    d.rounded_rectangle([12 * s, (h - 150) * s, (w - 12) * s, (h - 12) * s], radius=46 * s, fill='#86efac')
    return im.resize((w, h), Image.LANCZOS)


# ---------------- clip 4: fit check ----------------

def clip_fitcheck():
    song = make_song(96, 7, ['C', 'Am', 'F', 'G'], RIFF_A, style='dance')
    D = song.duration  # 17.5 s
    ITEMS = [('nap-tee', 'blorbo', '10/10'), ('toast-tee', 'toast', 'CRISPY/10'), ('duck-tee', 'duck', '404/10'),
             ('ghost-hoodie', 'ghost', 'BOO/10'), ('fish-hoodie', 'fish', '11/10'), ('rock-sweats', 'rock', '...fine.'),
             ('duck-shorts', 'duck', '???/10')]
    T0, STEP = 1.25, 1.25  # two beats per item at 96 bpm
    T_GAME = T0 + STEP * len(ITEMS)  # 10.0
    T_END = T_GAME + 3.5

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('Rating every critter fit.', CRITTERS['duck']['pitch']), 0.9, voice=True)
        for i in range(len(ITEMS)):
            mix.add(T0 + i * STEP, A.whoosh(0.3), 0.25)
            mix.add(T0 + i * STEP + 0.45, A.clap(), 0.5)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.85, voice=True)
        mix.add(T_END + 0.35, A.say('Meme Critter Mart. Link in bio.', NARR), 0.85, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg('#fef9c3', '#fbcfe8')
        if t >= T_END:
            promo_end(f, song, t, T_END, 'duck')
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < T0:
            k = pop_in(t, -0.1, 0.3)
            place(f, text_cached('rating every', 100, '#ffffff'), W / 2, 420, k, k, -2)
            place(f, text_cached('CRITTER FIT', 150, '#ff4fa3'), W / 2, 580, k, k, 2)
            draw_critter(f, song, 'duck', t, W / 2, 1020, 460, amp=40, seed=1, sing=False,
                         eyes='open')
            return finish(f)
        i = min(len(ITEMS) - 1, int((t - T0) / STEP))
        pid, cid, rating = ITEMS[i]
        t0 = T0 + i * STEP
        k = ease_out_back((t - t0) / 0.3)
        place(f, text_cached('fit check', 80, '#ffffff'), W / 2, 330, 1, 1, -2)
        place(f, text_cached(f'{i + 1}/{len(ITEMS)}', 60, '#ffffff'), 900, 330)
        place(f, disc(720, (255, 255, 255, 140)), W / 2, 800, k, k)
        place(f, product(pid, 600), W / 2 - 900 * (1 - min(1, k)), 800, 1, 1, 3 * math.sin(t * 6))
        draw_critter(f, song, cid, t, 220, 1080, 230, amp=30, seed=i)
        sk = pop_in(t, t0 + 0.45, 0.2)
        slam(f, (t - t0 - 0.45) / 0.2, text_cached(rating, 120, '#ef4444'), 760, 1100, 0)
        name, price = PRICES[pid]
        place(f, pill(f'{name}  {price}', 54, '#ffffff', INK), W / 2, 1310, k, k)
        return finish(f)

    return 'promo4_fit_check', D, audio, frame


# ---------------- clip 5: January drop teaser ----------------

def clip_drop():
    song = make_song(120, 8, ['Am', 'F', 'C', 'G'], RIFF_B, style='dance')
    D = song.duration  # 16 s
    T_REVEAL, T_GAME, T_END = 2.5, 9.0, 12.4
    DROP = ['jan27-nap-tee', 'jan27-nap-hoodie', 'jan27-year-hoodie']

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix, drums_from=4)
        mix.add(0.05, A.say("Something's coming January first.", NARR), 0.9, voice=True)
        mix.add(1.5, A.snare_roll(1.0), 0.4)
        mix.add(T_REVEAL, A.pop(), 0.6)
        mix.add(T_REVEAL, A.sparkle(A.n('C6'), 10), 0.45)
        mix.add(T_REVEAL + 0.3, A.say('New Year, Same Nap. Embroidered. Limited. Thirty-one days, then it is gone.', NARR), 0.85, voice=True)
        mix.add(T_GAME + 0.25, A.say('Want ten percent off? Play the game.', NARR), 0.85, voice=True)
        mix.add(T_END + 0.35, A.say('Meme Critter Mart. Link in bio.', NARR), 0.85, voice=True)
        mix.render(path)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from v2_peekaboo import box_parts

    def frame(t):
        f = base_bg('#312e81', '#a5b4fc')
        if t >= T_END:
            promo_end(f, song, t, T_END, 'blorbo', extra='New drop: Jan 1')
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        for i in range(14):  # night stars
            r = np.random.default_rng(i)
            tw = 0.6 + 0.4 * math.sin(t * 3 + i)
            place(f, star(40), r.uniform(60, 1020), r.uniform(250, 1400), tw, tw, alpha=0.8)
        body, lid = box_parts('#7c3aed')
        if t < T_REVEAL:
            k = pop_in(t, -0.1, 0.3)
            place(f, text_cached("something's coming", 92, '#ffffff'), W / 2, 380, k, k, -2)
            place(f, text_cached('JAN 1', 200, '#fde047'), W / 2, 560, k, k, 3)
            wig = (4 + 10 * t / T_REVEAL) * math.sin(t * 20)
            place(f, body, W / 2, 1150, 1, 1, wig * 0.4)
            place(f, lid, W / 2, 975 - 4 * abs(wig), 1, 1, wig)
            return finish(f)
        lt = t - T_REVEAL
        place(f, body, W / 2, 1290, 1, 1)
        if lt < 1.2:
            place(f, lid, W / 2 - 800 * lt, 1075 - 1300 * lt + 1500 * lt * lt, 1, 1, 240 * lt)
        confetti_layer(f, t, seed=31, count=50, t0=T_REVEAL - 0.3)
        k = pop_in(t, T_REVEAL + 0.1, 0.35)
        place(f, text_cached('NEW YEAR,', 120, '#ffffff'), W / 2, 330, k, k, -2)
        place(f, text_cached('SAME NAP', 150, '#fde047'), W / 2, 470, k, k, 2)
        # cycle through the three drop designs
        idx = min(2, int(lt / 1.6))
        t0 = T_REVEAL + idx * 1.6
        pk = ease_out_back((t - t0) / 0.35)
        place(f, product(DROP[idx], 540), W / 2, 790 + 40 * (1 - min(1, pk)), pk, pk, 3 * math.sin(t * 4))
        place(f, pill(f'{PRICES[DROP[idx]][1]}  ·  embroidered', 50, INK, '#fde047'), W / 2, 1100, pk, pk, -2)
        if lt > 0.6:
            bk = pop_in(t, T_REVEAL + 0.6, 0.3)
            place(f, pill('LIMITED: 31 DAYS ONLY', 52, '#ffffff', '#ff4fa3'), W / 2, 1410, bk, bk, -2)
        return finish(f)

    return 'promo5_jan1_drop_teaser', D, audio, frame


CLIPS = {'nap': clip_nap, 'grumpus': clip_grumpus, 'game': clip_game, 'fit': clip_fitcheck, 'drop': clip_drop}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(CLIPS)
    for nm in names:
        name, D, audio, frame = CLIPS[nm]()
        if '--still' in sys.argv:
            ts = np.linspace(0.05, D - 0.3, 8)
            ims = [frame(x).convert('RGB').resize((270, 480)) for x in ts]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, im in enumerate(ims):
                sheet.paste(im, (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1), [round(x, 1) for x in ts])
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
