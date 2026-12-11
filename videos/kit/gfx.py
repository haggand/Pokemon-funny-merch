"""Drawing helpers: critter sprites (from the shop's own SVG art), text, backgrounds."""
import io, os, math, functools
import numpy as np
import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
INK = '#1f1235'
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'LilitaOne-Regular.ttf')
REPO_ART = os.path.join(HERE, '..', '..', 'site', 'assets', 'art')


@functools.lru_cache(64)
def font(size):
    return ImageFont.truetype(FONT, size)


def svg_img(svg, width):
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=int(width))
    return Image.open(io.BytesIO(png)).convert('RGBA')


# ---------------- critters ----------------
# Shapes copied from the shop's own critter art, plus blink / singing-mouth variants.
WRAP = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -64 120 120">{}</svg>'
S = f'stroke="{INK}"'


def _blorbo(eyes, mouth):
    body = (f'<ellipse cx="0" cy="8" rx="46" ry="38" fill="#c084fc" {S} stroke-width="4"/>'
            '<ellipse cx="-14" cy="20" rx="20" ry="10" fill="#dcb8fd"/>'
            '<ellipse cx="-28" cy="14" rx="6" ry="4" fill="#f472b6"/><ellipse cx="28" cy="14" rx="6" ry="4" fill="#f472b6"/>')
    if eyes == 'open':
        e = (f'<circle cx="-16" cy="2" r="5.5" fill="{INK}"/><circle cx="16" cy="2" r="5.5" fill="{INK}"/>'
             '<circle cx="-14" cy="0" r="2" fill="#fff"/><circle cx="18" cy="0" r="2" fill="#fff"/>')
    else:
        e = f'<path d="M-24 2 q8 7 16 0 M8 2 q8 7 16 0" fill="none" {S} stroke-width="4" stroke-linecap="round"/>'
    if mouth == 'open':
        m = f'<ellipse cx="0" cy="22" rx="7" ry="8" fill="{INK}"/><ellipse cx="0" cy="26" rx="4.5" ry="3.5" fill="#f472b6"/>'
    else:
        m = f'<path d="M-6 20 q6 5 12 0" fill="none" {S} stroke-width="3" stroke-linecap="round"/>'
    return body + e + m


def _duck(eyes, mouth):
    b = (f'<circle cx="0" cy="6" r="40" fill="#fde047" {S} stroke-width="4"/>'
         f'<path d="M-6 -34 q4 -14 12 -2 q2 -12 10 0" fill="none" {S} stroke-width="3" stroke-linecap="round"/>')
    if eyes == 'open':
        e = (f'<circle cx="-15" cy="-2" r="11" fill="#fff" {S} stroke-width="3"/><circle cx="15" cy="-2" r="11" fill="#fff" {S} stroke-width="3"/>'
             f'<circle cx="-20" cy="-5" r="3.5" fill="{INK}"/><circle cx="19" cy="2" r="3.5" fill="{INK}"/>')
    else:
        e = f'<path d="M-24 -2 h18 M6 -2 h18" {S} stroke-width="4" stroke-linecap="round"/>'
    if mouth == 'open':
        m = (f'<ellipse cx="0" cy="30" rx="18" ry="8" fill="#fb923c" {S} stroke-width="3"/>'
             f'<ellipse cx="0" cy="25" rx="14" ry="5" fill="{INK}"/>'
             f'<ellipse cx="0" cy="17" rx="22" ry="8" fill="#fb923c" {S} stroke-width="3"/>')
    else:
        m = (f'<ellipse cx="0" cy="22" rx="22" ry="9" fill="#fb923c" {S} stroke-width="3"/>'
             f'<path d="M-20 22 h40" {S} stroke-width="2"/>')
    return b + e + m


def _fish(eyes, mouth):
    b = (f'<path d="M24 0 L50 -24 L46 0 L50 24 Z" fill="#f97316" {S} stroke-width="4" stroke-linejoin="round"/>'
         f'<ellipse cx="-6" cy="0" rx="36" ry="26" fill="#fb923c" {S} stroke-width="4"/>'
         f'<path d="M-14 -24 q10 -18 26 -4" fill="#fdba74" {S} stroke-width="3"/>'
         '<path d="M-4 4 q6 6 0 12 M8 4 q6 6 0 12" fill="none" stroke="#fde68a" stroke-width="3"/>')
    if eyes == 'open':
        e = f'<circle cx="-22" cy="-6" r="11" fill="#fff" {S} stroke-width="3"/><circle cx="-24" cy="-4" r="4" fill="{INK}"/>'
    else:
        e = f'<path d="M-31 -5 q9 6 18 0" fill="none" {S} stroke-width="3.5" stroke-linecap="round"/>'
    if mouth == 'open':
        m = f'<ellipse cx="-37" cy="11" rx="6" ry="6.5" fill="{INK}"/><ellipse cx="-37" cy="14" rx="3.5" ry="2.5" fill="#f472b6"/>'
    else:
        m = f'<path d="M-40 10 q4 6 10 2" fill="none" {S} stroke-width="3" stroke-linecap="round"/>'
    return b + e + m


def _ghost(eyes, mouth):
    b = (f'<path d="M-36 44 V-6 q0 -40 36 -40 q36 0 36 40 V44 l-12 -10 l-12 10 l-12 -10 l-12 10 l-12 -10 Z" fill="#fff" {S} stroke-width="4" stroke-linejoin="round"/>'
         '<ellipse cx="-24" cy="8" rx="6" ry="4" fill="#f9a8d4"/><ellipse cx="24" cy="8" rx="6" ry="4" fill="#f9a8d4"/>')
    if eyes == 'open':
        e = (f'<ellipse cx="-13" cy="-6" rx="6" ry="9" fill="{INK}"/><ellipse cx="13" cy="-6" rx="6" ry="9" fill="{INK}"/>'
             '<circle cx="-11" cy="-9" r="2" fill="#fff"/><circle cx="15" cy="-9" r="2" fill="#fff"/>')
    else:
        e = f'<path d="M-19 -4 q6 -6 12 0 M7 -4 q6 -6 12 0" fill="none" {S} stroke-width="4" stroke-linecap="round"/>'
    if mouth == 'open':
        m = f'<ellipse cx="0" cy="16" rx="9" ry="11" fill="{INK}"/><ellipse cx="0" cy="21" rx="5" ry="4" fill="#f472b6"/>'
    else:
        m = f'<path d="M-8 12 q8 8 16 0" fill="{INK}"/><path d="M-3 16 q3 8 6 0" fill="#f472b6"/>'
    return b + e + m


def _rock(eyes, mouth):
    b = (f'<path d="M-44 40 L-48 4 L-30 -30 L2 -42 L34 -28 L48 6 L40 40 Z" fill="#a8a29e" {S} stroke-width="4" stroke-linejoin="round"/>'
         '<path d="M-30 -14 l8 -4 M24 -18 l6 6 M-36 24 l10 4" stroke="#78716c" stroke-width="3" stroke-linecap="round"/>'
         f'<path d="M-24 -6 l16 6 M24 -6 l-16 6" {S} stroke-width="5" stroke-linecap="round"/>'
         '<path d="M30 -44 q8 -8 16 0 q-8 8 -16 0" fill="#60a5fa"/>')
    if eyes == 'open':
        e = f'<circle cx="-14" cy="6" r="4" fill="{INK}"/><circle cx="14" cy="6" r="4" fill="{INK}"/>'
    else:
        e = f'<path d="M-19 7 h10 M9 7 h10" {S} stroke-width="3.5" stroke-linecap="round"/>'
    if mouth == 'open':
        m = f'<path d="M-13 30 q13 -16 26 0 q-13 6 -26 0 Z" fill="{INK}" {S} stroke-width="3" stroke-linejoin="round"/>'
    else:
        m = f'<path d="M-14 28 q14 -12 28 0" fill="none" {S} stroke-width="4" stroke-linecap="round"/>'
    return b + e + m


def _toast(eyes, mouth):
    b = (f'<path d="M-34 46 V-10 q-12 -4 -12 -18 q0 -22 46 -22 q46 0 46 22 q0 14 -12 18 V46 Z" fill="#b45309" {S} stroke-width="4" stroke-linejoin="round"/>'
         '<path d="M-26 40 V-14 q-10 -2 -10 -12 q0 -16 36 -16 q36 0 36 16 q0 10 -10 12 V40 Z" fill="#fcd34d"/>'
         '<circle cx="-22" cy="18" r="6" fill="#ef4444"/><circle cx="22" cy="18" r="6" fill="#ef4444"/>'
         '<path d="M40 -40 l-10 18 h10 l-12 22" fill="none" stroke="#facc15" stroke-width="5" stroke-linejoin="round"/>'
         '<path d="M-44 -30 l-6 10 h6 l-7 12" fill="none" stroke="#facc15" stroke-width="4" stroke-linejoin="round"/>')
    if eyes == 'open':
        e = (f'<circle cx="-12" cy="2" r="9" fill="#fff" {S} stroke-width="3"/><circle cx="12" cy="2" r="9" fill="#fff" {S} stroke-width="3"/>'
             f'<circle cx="-12" cy="2" r="3" fill="{INK}"/><circle cx="12" cy="2" r="3" fill="{INK}"/>')
    else:
        e = f'<path d="M-20 2 h16 M4 2 h16" {S} stroke-width="3.5" stroke-linecap="round"/>'
    m = (f'<ellipse cx="0" cy="24" rx="9" ry="12" fill="{INK}"/><ellipse cx="0" cy="30" rx="5" ry="4" fill="#f472b6"/>'
         if mouth == 'open' else f'<ellipse cx="0" cy="22" rx="7" ry="9" fill="{INK}"/>')
    return b + e + m


CRITTERS = {
    'blorbo': dict(name='Blorbo', fn=_blorbo, color='#c084fc', pitch=1.08),
    'toast': dict(name='Sparky Toast', fn=_toast, color='#fcd34d', pitch=1.3),
    'duck': dict(name='Derp Duck', fn=_duck, color='#fde047', pitch=1.32),
    'rock': dict(name='Grumpus', fn=_rock, color='#a8a29e', pitch=0.82),
    'fish': dict(name='Floppy Fish', fn=_fish, color='#fb923c', pitch=1.25),
    'ghost': dict(name='Ghosty', fn=_ghost, color='#e9d5ff', pitch=1.18),
}


@functools.lru_cache(256)
def critter(cid, size, eyes='open', mouth='closed', sleepy_z=False):
    body = CRITTERS[cid]['fn'](eyes, mouth)
    return svg_img(WRAP.format(body), size)


@functools.lru_cache(64)
def product(pid, size):
    svg = open(f'{REPO_ART}/{pid}.svg').read()
    svg = svg.replace('Arial Black,Arial', 'Inter')
    return svg_img(svg, size)


def silhouette(img, color):
    s = Image.new('RGBA', img.size, color)
    s.putalpha(img.getchannel('A'))
    return s


def shadow_of(img, blur=10, opacity=0.25):
    a = img.getchannel('A').point(lambda v: int(v * opacity))
    s = Image.new('RGBA', img.size, (31, 18, 53, 0))
    s.putalpha(a)
    return s.filter(ImageFilter.GaussianBlur(blur))


def place(frame, img, cx, cy, sx=1.0, sy=1.0, rot=0.0, alpha=1.0, anchor='center'):
    """Paste img centred at (cx,cy) (or bottom-anchored) with scale/rotation."""
    if sx <= 0.01 or sy <= 0.01 or alpha <= 0.01:
        return
    w, h = img.size
    nw, nh = max(1, int(w * sx)), max(1, int(h * sy))
    im = img if (nw, nh) == (w, h) else img.resize((nw, nh), Image.BILINEAR)
    if abs(rot) > 0.2:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    x = int(cx - im.width / 2)
    y = int(cy - im.height / 2) if anchor == 'center' else int(cy - im.height)
    frame.alpha_composite(im, (x, y)) if 0 <= x and 0 <= y and x + im.width <= W and y + im.height <= H \
        else frame.paste(im, (x, y), im)


# ---------------- text ----------------

def text_img(txt, size, fill='#ffffff', stroke=INK, sw=None, shadow=True):
    f = font(size)
    sw = sw if sw is not None else max(4, size // 9)
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    pad = sw + 14
    im = Image.new('RGBA', (r - l + pad * 2, b - t + pad * 2 + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((pad - l, pad - t + max(6, size // 14)), txt, font=f, fill=stroke, stroke_width=sw, stroke_fill=stroke)
    d.text((pad - l, pad - t), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return im


@functools.lru_cache(512)
def text_cached(txt, size, fill='#ffffff', stroke=INK):
    return text_img(txt, size, fill, stroke)


def fit_size(txt, maxw, start=110, minimum=56):
    s = start
    while s > minimum and font(s).getlength(txt) > maxw:
        s -= 4
    return s


# ---------------- backgrounds ----------------

def vgrad(top, bottom, w=W, h=H):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(Image.new('RGB', (1, 1), top).getpixel((0, 0)), float)
    b = np.array(Image.new('RGB', (1, 1), bottom).getpixel((0, 0)), float)
    arr = (a * (1 - t) + b * t) * np.ones((1, w, 1))
    return Image.fromarray(arr.astype(np.uint8), 'RGB').convert('RGBA')


@functools.lru_cache(16)
def cloud(width, color='#ffffff'):
    s = 3
    w, h = width * s, int(width * 0.55) * s
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (cx, cy, r) in [(0.25, 0.65, 0.2), (0.45, 0.45, 0.27), (0.68, 0.55, 0.22), (0.82, 0.7, 0.15), (0.5, 0.75, 0.22)]:
        d.ellipse([(cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w], fill=color)
    return im.resize((width, int(width * 0.55)), Image.LANCZOS)


@functools.lru_cache(64)
def star(size, color='#fff7ae', points=5, inner=0.45):
    s = 4
    R = size * s / 2
    im = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0))
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rr = R * (1 if i % 2 == 0 else inner)
        pts.append((R + rr * math.cos(ang), R + rr * math.sin(ang)))
    ImageDraw.Draw(im).polygon(pts, fill=color)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(64)
def disc(size, color, ring=None, ring_w=0):
    s = 4
    im = Image.new('RGBA', (size * s, size * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size * s - 1, size * s - 1], fill=color)
    if ring:
        d.ellipse([0, 0, size * s - 1, size * s - 1], outline=ring, width=ring_w * s)
    return im.resize((size, size), Image.LANCZOS)


@functools.lru_cache(8)
def hills(colors=('#86efac', '#4ade80'), top=1450):
    s = 2
    im = Image.new('RGBA', (W * s, H * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([-400 * s, (top - 60) * s, 800 * s, (top + 900) * s], fill=colors[0])
    d.ellipse([300 * s, (top + 20) * s, 1600 * s, (top + 1000) * s], fill=colors[1])
    return im.resize((W, H), Image.LANCZOS)


def rays(angle, c1, c2, n=16, cx=W / 2, cy=H * 0.42):
    """Rotating sunburst, drawn at half res and upscaled for soft edges."""
    s = 0.5
    im = Image.new('RGB', (int(W * s), int(H * s)), c1)
    d = ImageDraw.Draw(im)
    R = 2400 * s
    for i in range(n):
        a0 = math.radians(angle + i * 360 / n)
        a1 = a0 + math.radians(360 / n / 2)
        d.polygon([(cx * s, cy * s), (cx * s + R * math.cos(a0), cy * s + R * math.sin(a0)),
                   (cx * s + R * math.cos(a1), cy * s + R * math.sin(a1))], fill=c2)
    return im.resize((W, H), Image.BILINEAR).convert('RGBA')


def confetti_layer(frame, t, seed=1, count=60, t0=0.0, colors=('#f472b6', '#facc15', '#38bdf8', '#a3e635', '#c084fc', '#fb923c')):
    """Falling confetti that starts at t0."""
    if t < t0:
        return
    r = np.random.default_rng(seed)
    d = ImageDraw.Draw(frame)
    for i in range(count):
        x0 = r.uniform(0, W)
        sp = r.uniform(380, 700)
        y = -60 + (t - t0) * sp - r.uniform(0, 500)
        if y < -40 or y > H + 40:
            continue
        x = x0 + 40 * math.sin((t - t0) * r.uniform(2, 5) + i)
        c = colors[i % len(colors)]
        ang = (t - t0) * r.uniform(3, 9) + i
        ww, hh = 22, 12 * abs(math.cos(ang)) + 3
        d.rounded_rectangle([x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2], radius=3, fill=c)


def ease_out_back(x, k=1.7):
    x = min(max(x, 0), 1) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def pop_in(t, t0, dur=0.35):
    return ease_out_back((t - t0) / dur) if t >= t0 else 0.0
