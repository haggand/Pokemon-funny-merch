"""Shared scene pieces: bouncing critters, the merch moment, the end card, the Ad label."""
import math, functools
import numpy as np
from PIL import Image, ImageDraw
from gfx import *

SHOP = 'MEME CRITTER MART'


def bounce(song, t, amp=40, phase=0.0, squash=0.07):
    """Hop on every beat. Returns (dy, sx, sy)."""
    b = song.beat(t) + phase
    p = b % 1.0
    dy = -amp * math.sin(math.pi * p)
    land = max(0, 1 - p / 0.18) if p < 0.18 else 0
    sx = 1 + squash * land
    sy = 1 - squash * land
    return dy, sx, sy


def blink(t, seed=0):
    """Closed eyes for ~0.12s every ~2.7s."""
    per = 2.7 + (seed % 3) * 0.4
    return ((t + seed * 0.77) % per) < 0.12


def draw_critter(frame, song, cid, t, x, y, size, amp=40, phase=0.0, eyes=None, sing=False, rot=0.0,
                 seed=0, scale=1.0, shadow=True, floaty=False):
    dy, sx, sy = bounce(song, t, amp, phase)
    if floaty:  # ghosts float instead of hop
        dy, sx, sy = -amp * 0.5 * (1 + math.sin(t * 3 + seed)), 1, 1
    e = eyes or ('closed' if blink(t, seed) else 'open')
    m = 'open' if sing and song.singing(t) else 'closed'
    img = critter(cid, size, e, m)
    if shadow:
        sh = 1 - min(1, -dy / 200) * 0.5
        place(frame, disc(int(size * 0.6), (31, 18, 53, 50)), x, y + size * 0.42, sh * scale, 0.22 * sh * scale)
    place(frame, img, x, y + dy * scale, sx * scale, sy * scale, rot)


def ad_tag(frame, alpha=1.0):
    im = pill('Ad', 44, '#ffffff', INK)
    place(frame, im, 110, 255, alpha=alpha)


@functools.lru_cache(32)
def pill(txt, size, fg, bg):
    f = font(size)
    w = int(f.getlength(txt)) + size
    h = int(size * 1.45)
    s = 3
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=h * s // 2, fill=bg)
    im = im.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.text((w / 2, h / 2 + 2), txt, font=f, fill=fg, anchor='mm')
    return im


def sparkles(frame, t, cx, cy, radius=330, n=10, seed=3, color='#fff7ae'):
    r = np.random.default_rng(seed)
    for i in range(n):
        a = r.uniform(0, 2 * math.pi) + t * 0.4
        rr = radius * r.uniform(0.75, 1.15)
        ph = (t * r.uniform(1.2, 2.2) + r.uniform(0, 1)) % 1
        sz = int(30 + 50 * math.sin(math.pi * ph))
        place(frame, star(80, color, 4, 0.3), cx + rr * math.cos(a), cy + rr * math.sin(a), sz / 80, sz / 80)


def merch_moment(frame, song, t, t0, products, cid, title, sub='Grown-ups: shop at the link in bio'):
    """Products pop in with a burst; the critter shows them off. Clearly labelled as an ad."""
    lt = t - t0
    # burst backdrop
    k = ease_out(lt / 0.4)
    disc_im = disc(900, '#fffbeb')
    place(frame, disc_im, W / 2, 820, k, k, alpha=0.9)
    sparkles(frame, t, W / 2, 820, 430, 12)
    n = len(products)
    if n == 1:
        slots = [(W / 2, 790, 620)]
    elif n == 2:
        slots = [(300, 760, 470), (780, 840, 470)]
    else:
        slots = [(300, 640, 400), (780, 640, 400), (300, 1000, 400), (780, 1000, 400)][:n]
    for i, pid in enumerate(products):
        s = pop_in(t, t0 + 0.15 + i * 0.2, 0.45)
        x, y, size = slots[i]
        wob = math.sin(lt * 5 + i) * 3
        place(frame, product(pid, size), x, y, s, s, wob)
    # critter peeks in from the corner, showing off
    s = pop_in(t, t0 + 0.5, 0.4)
    if n < 3:
        draw_critter(frame, song, cid, t, 830 if n == 1 else 540, 1170, 300, amp=30, scale=s, sing=False)
    else:
        draw_critter(frame, song, cid, t, 900, 360, 180, amp=20, scale=s, sing=False, shadow=False)
    # headline
    hk = pop_in(t, t0 + 0.05, 0.35)
    place(frame, text_cached('NEW DROP!', 70, '#ff4fa3'), W / 2, 330, hk, hk, -4)
    sz = fit_size(title, 900, 96, 56)
    place(frame, text_cached(title, sz, '#fde047'), W / 2, 1350, hk, hk)
    sk = pop_in(t, t0 + 0.6, 0.35)
    place(frame, text_cached(sub, fit_size(sub, 920, 50, 34), '#ffffff'), W / 2, 1450, sk, sk)
    ad_tag(frame)


END_ROW = ['blorbo', 'toast', 'duck', 'rock', 'fish', 'ghost']


def end_card(frame, song, t, t0, hero=None):
    lt = t - t0
    bg = rays(t * 25, '#ff8ac6', '#ffb3da', 18, W / 2, 820)
    frame.alpha_composite(bg)
    confetti_layer(frame, t, seed=11, count=50, t0=t0)
    # logo
    k = pop_in(t, t0, 0.4)
    place(frame, text_cached('MEME', 150, '#fde047'), W / 2, 380, k, k, -3)
    place(frame, text_cached('CRITTER MART', 118, '#ffffff'), W / 2, 530, k, k, 2)
    # critters in two rows
    for i, cid in enumerate(END_ROW):
        s = pop_in(t, t0 + 0.12 + 0.08 * i, 0.35)
        row, col = divmod(i, 3)
        x = 230 + col * 310
        y = 800 + row * 290
        big = 1.25 if cid == hero else 1.0
        draw_critter(frame, song, cid, t, x, y, 250, amp=34, phase=i * 0.5, scale=s * big, seed=i,
                     floaty=(cid == 'ghost'))
    ck = pop_in(t, t0 + 0.6, 0.35)
    place(frame, pill('Shop the merch: link in bio', 52, '#ffffff', '#7c3aed'), W / 2, 1260, ck, ck)
    gk = pop_in(t, t0 + 0.9, 0.35)
    place(frame, pill('Play Critter Catch for 10% off', 46, INK, '#fde047'), W / 2, 1370, gk, gk)
    ad_tag(frame)
