"""Batch 4b: dialogue skits with two critters in real-life settings, camera cuts and TikTok-style captions."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from variants4 import *  # noqa
from PIL import ImageDraw

POS = {'A': (300, 1190), 'B': (780, 1190)}
GAP = 0.22


# ---------- settings ----------
import functools


@functools.lru_cache(8)
def room(kind):
    f = vgrad('#fde68a', '#fcd34d') if kind in ('kitchen',) else None
    if kind == 'living':
        f = vgrad('#fecaca', '#fda4af')
    elif kind == 'kitchen':
        f = vgrad('#bbf7d0', '#86efac')
    elif kind == 'gym':
        f = vgrad('#27272a', '#3f3f46')
    elif kind == 'office':
        f = vgrad('#c7d2fe', '#a5b4fc')
    elif kind == 'bedroom':
        f = vgrad('#ddd6fe', '#c4b5fd')
    d = ImageDraw.Draw(f)
    floor = '#a16207' if kind != 'gym' else '#18181b'
    d.rectangle([0, 1420, W, H], fill=floor)
    d.line([0, 1420, W, 1420], fill='#1f1235', width=6)
    if kind == 'living':
        d.rounded_rectangle([640, 560, 980, 900], 12, fill='#bae6fd', outline='#1f1235', width=8)
        d.line([810, 560, 810, 900], fill='#1f1235', width=6)
        d.polygon([(170, 620), (40, 1400), (300, 1400)], fill='#16a34a', outline='#1f1235')
        for x, y, c in [(150, 900, '#ef4444'), (210, 1100, '#fde047'), (110, 1250, '#38bdf8'), (190, 1330, '#ff4fa3')]:
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=c, outline='#1f1235', width=3)
        d.rounded_rectangle([0, 1330, W, 1480], 30, fill='#7c3aed', outline='#1f1235', width=6)  # couch
    elif kind == 'kitchen':
        d.rectangle([0, 1100, W, 1440], fill='#f8fafc', outline='#1f1235', width=6)
        d.rectangle([0, 1080, W, 1120], fill='#94a3b8', outline='#1f1235', width=6)
        d.rounded_rectangle([760, 420, 1040, 1080], 20, fill='#f1f5f9', outline='#1f1235', width=8)  # fridge
        d.line([760, 640, 1040, 640], fill='#1f1235', width=6)
        for x in range(60, 700, 200):
            d.rectangle([x, 520, x + 160, 760], fill='#fef3c7', outline='#1f1235', width=6)
    elif kind == 'gym':
        d.rectangle([0, 520, W, 560], fill='#ef4444')
        d.rectangle([80, 640, 1000, 1000], fill='#52525b', outline='#a1a1aa', width=6)  # mirror
        d.line([540, 1150, 540, 1420], fill='#a1a1aa', width=14)
        d.line([380, 1150, 700, 1150], fill='#d4d4d8', width=16)  # empty bar
    elif kind == 'office':
        d.rounded_rectangle([90, 560, 990, 1000], 16, fill='#1e293b', outline='#1f1235', width=8)  # big screen
        d.text((540, 600), 'Q4 SYNC (recording)', font=font(40), fill='#f87171', anchor='mm')
        d.rectangle([0, 1300, W, 1420], fill='#78350f', outline='#1f1235', width=6)  # desk
    elif kind == 'bedroom':
        d.rounded_rectangle([660, 560, 980, 880], 12, fill='#1e3a8a', outline='#1f1235', width=8)
        d.ellipse([860, 600, 930, 670], fill='#fef9c3')
        d.rounded_rectangle([420, 1180, 1080, 1440], 30, fill='#f9a8d4', outline='#1f1235', width=8)  # bed
        d.rounded_rectangle([470, 1130, 640, 1220], 30, fill='#ffffff', outline='#1f1235', width=6)
    return f


SUB_Y = 1690


def subtitle(f, text):
    sz = fit_size(text, 960, 70, 44)
    place(f, text_cached(text, sz, '#ffffff'), W / 2, SUB_Y)


def sauced(img):
    """Copy of a critter image with tomato-sauce smears around the mouth (offsets from image centre)."""
    img = img.copy()
    d = ImageDraw.Draw(img)
    cx, cy = img.width / 2, img.height / 2
    s = img.width / 440
    red, dark = '#dc2626', '#991b1b'
    def blob(x, y, rx, ry, c=red):
        d.ellipse([cx + (x - rx) * s, cy + (y - ry) * s, cx + (x + rx) * s, cy + (y + ry) * s], fill=c)
    # smear across beak corner (left) + drip
    blob(-92, 62, 34, 20); blob(-70, 78, 22, 16); blob(-98, 92, 9, 22, dark); blob(-98, 112, 10, 10, dark)
    # right corner splat
    blob(78, 92, 24, 15); blob(96, 80, 10, 8)
    # cheek dot + forehead fleck
    blob(104, 20, 13, 11); blob(-40, -110, 8, 7)
    blob(-100, 56, 7, 5, '#fecaca'); blob(72, 88, 5, 4, '#fecaca')  # glints
    return img


def skit(name, bold, kind, cast, lines, items, header, header_line, chords, bpm, owner, end_word=None, end_color='#ef4444', sauce=()):
    """cast: {'A': cid, 'B': cid}. lines: (who, text, spoken, shot) with who in A/B, or ('CARD', text, None, None)."""
    voices, t, timeline, HUD = {}, 0.35, [], {}
    for ln in lines:
        who, text, spoken, shot = ln[:4]
        if len(ln) > 4:
            HUD[len(timeline)] = ln[4]
        if who == 'CARD':
            timeline.append((t, t + 1.0, who, text, shot))
            t += 1.0
            continue
        cid = cast[who]
        v = A.say(spoken or text, CRITTERS[cid]['pitch'])
        if cid == 'ghost':
            v = A.echo(v, 0.11, 0.25)
        dur = len(v) / A.SR
        voices[len(timeline)] = v
        timeline.append((t, t + dur, who, text, shot))
        t += dur + GAP
    T_SLAM = t if end_word else None
    global LAST_STARTS
    LAST_STARTS = [a for a, *_ in timeline] + ([t] if end_word else [])
    T_P = t + (1.3 if end_word else 0.5)

    def speaking(tt):
        for i, (a, b, who, text, shot) in enumerate(timeline):
            if a <= tt < b + (GAP if who != 'CARD' else 0):
                return i, who, text, shot
        return None, None, None, None

    def scene(f, tt, song):
        i, who, text, shot = speaking(tt)
        if who == 'CARD':
            f.paste(Image.new('RGBA', f.size, '#1f1235'), (0, 0))
            k = pop_in(tt, timeline[i][0], 0.25)
            place(f, text_cached(text, fit_size(text, 900, 110, 60), '#fde047'), W / 2, H / 2, k, k, -2)
            return f
        f.paste(room(kind), (0, 0))
        for w in ('A', 'B'):
            cid = cast[w]
            x, y = POS[w]
            talk = (w == who) and i is not None and tt < timeline[i][1] and math.sin(tt * 22) > -0.2
            eyes = 'closed' if (cid == 'blorbo' and (w != who or (text or '').startswith('zzz'))) or blink(tt, ord(w)) else 'open'
            dy = -18 * abs(math.sin(tt * 9)) if talk else 4 * math.sin(tt * 2 + ord(w))
            if cid == 'ghost':
                dy -= 30 + 15 * math.sin(tt * 3)
            im = critter(cid, 440, eyes, 'open' if talk else 'closed')
            if cid in sauce:
                im = sauced(im)
            place(f, im, x, y + dy, 1, 1, (6 if w == 'A' else -6) if talk else 0)
        if end_word and tt >= T_SLAM:
            slam(f, (tt - T_SLAM - 0.05) / 0.25, text_cached(end_word, fit_size(end_word, 960, 170, 80), end_color), W / 2, 640, -3)
            flash(f, tt, T_SLAM, 0.15, 0.5)
            return shake(f, tt, T_SLAM, 20)
        # camera: close-up crop on the speaker
        if shot == 'cu' and who in POS:
            cx, cy = POS[who]
            z = 1.55
            w2, h2 = W / z, H / z
            x0 = min(max(cx - w2 / 2, 0), W - w2)
            y0 = min(max(cy - h2 * 0.5, 0), H - h2)
            f = f.crop((int(x0), int(y0), int(x0 + w2), int(y0 + h2))).resize((W, H), Image.LANCZOS)
        if text:
            subtitle(f, text)
        if HUD and i is not None:
            hk = max([k for k in HUD if k <= i], default=None)
            if hk is not None:
                hs = HUD[hk]
                place(f, text_cached(hs, fit_size(hs, 860, 96, 50), '#fde047'), W / 2, 250, 1, 1, -2)
        return f

    def scene_audio(mix):
        for i, (a, b, who, text, shot) in enumerate(timeline):
            if who == 'CARD':
                mix.add(a, A.whoosh(0.5), 0.4)
            else:
                mix.add(a, voices[i], 0.95, voice=True)
        if end_word:
            mix.add(T_SLAM, A.kick(), 0.9)
            mix.add(T_SLAM, A.boing(200), 0.3)

    bgc = ('#111827', '#374151') if bold else ('#ede9fe', '#fbcfe8')
    return tail(name, bold, owner, T_P, items, header, header_line, bgc, chords, bpm, scene, scene_audio)


SKITS = {
    'k1': lambda: skit('b4_k1_family_party', False, 'living', {'A': 'ghost', 'B': 'rock'}, [
        ('A', 'so... what are you doing with your life?', 'So, what are you doing with your life?', 'wide'),
        ('B', '...', 'Hmm.', 'cu'),
        ('B', "I'm wearing sweatpants.", "I'm wearing sweatpants.", 'cu'),
        ('A', 'ooh, those are nice. where are they from?', 'Ooh, those are nice. Where are they from?', 'wide'),
    ], ['rock-sweats', 'ghost-hoodie'], 'holiday survival kit', 'Holiday survival kit.', ['C', 'G', 'Am', 'F'], 118, 'rock',
        'NAILED IT.', '#16a34a'),
    'k2': lambda: skit('b4_k2_leftovers', False, 'kitchen', {'A': 'toast', 'B': 'duck'}, [
        ('A', 'who ate my leftovers?', 'Who ate my leftovers?', 'wide'),
        ('B', 'what leftovers?', 'What leftovers?', 'cu'),
        ('A', "you have sauce on your face.", 'You have sauce on your face.', 'cu'),
        ('B', "it's a design choice.", "It's a design choice.", 'cu'),
    ], ['duck-tee', 'toast-tee'], 'roommate drama fits', 'Roommate drama fits.', ['F', 'C', 'Am', 'G'], 120, 'duck', sauce=('duck',)),
    'k3': lambda: skit('b4_k3_spot_me', True, 'gym', {'A': 'fish', 'B': 'rock'}, [
        ('A', 'bro. spot me.', 'Bro. Spot me.', 'wide'),
        ('B', "there's no weight on the bar.", "There's no weight on the bar.", 'cu'),
        ('A', 'baby steps, bro.', 'Baby steps, bro.', 'cu'),
    ], ['fish-hoodie', 'rock-sweats'], 'gym fits. results not included.', 'Gym fits. Results not included.', ['Am', 'F', 'C', 'G'], 126,
        'fish', 'PERSONAL BEST.', '#a3e635'),
    'k4': lambda: skit('b4_k4_work_call', True, 'office', {'A': 'ghost', 'B': 'blorbo'}, [
        ('A', 'blorbo, can you share your screen?', 'Blorbo, can you share your screen?', 'wide'),
        ('B', 'zzz...', 'Zzz.', 'cu'),
        ('A', "blorbo, you're not on mute.", "Blorbo, you're not on mute.", 'wide'),
        ('B', '...I was thinking.', 'I was thinking.', 'cu'),
    ], ['nap-hoodie', 'ghost-sweats'], 'dress code: do not disturb', 'Dress code: do not disturb.', ['Am', 'F', 'C', 'G'], 124, 'blorbo'),
    'k5': lambda: skit('b4_k5_five_more_minutes', False, 'bedroom', {'A': 'toast', 'B': 'blorbo'}, [
        ('A', "get up! it's noon!", "Get up! It's noon!", 'wide'),
        ('B', 'five more minutes...', 'Five more minutes.', 'cu'),
        ('CARD', '3 hours later', None, None),
        ('A', 'IT IS 3 PM.', 'It is three P M!', 'cu'),
        ('B', 'five more minutes...', 'Five more minutes.', 'cu'),
    ], ['nap-tee', 'nap-hoodie'], 'certified 5-more-minutes fit', 'Certified five more minutes fit.', ['F', 'C', 'G', 'Am'], 116, 'blorbo'),
    'k6': lambda: skit('b4_k6_secret_santa', False, 'living', {'A': 'duck', 'B': 'toast'}, [
        ('A', 'I got you something for secret santa!', 'I got you something for secret Santa!', 'wide'),
        ('B', 'is it... a candle?', 'Is it a candle?', 'cu'),
        ('A', "it's a hoodie with ME on it.", "It's a hoodie with me on it.", 'cu'),
        ('B', '...I love it.', 'I love it.', 'cu'),
    ], ['jan27-year-hoodie', 'duck-tee'], 'gift idea: unlocked', 'Gift idea, unlocked.', ['C', 'Am', 'F', 'G'], 120, 'duck',
        'BEST GIFT EVER.', '#ff4fa3'),
}
SKITS.update({'w': clip_wrapped, 's': clip_shelf})

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(SKITS)
    for nm in names:
        name, D, audio, frame = SKITS[nm]()
        if '--still' in sys.argv:
            ts = [0.5, 1.6, 2.6, 3.6, 4.6, 5.6, 6.8, 8.0]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, x in enumerate(ts):
                sheet.paste(frame(x).convert('RGB').resize((270, 480)), (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1))
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
