"""Batch 3: trend-format clips (Dec 2026 hooks) recreated with our own critters. No outside footage or audio."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from variants import *  # noqa  (hook_clip helpers, flash, say_n, promo + bold helpers)
from PIL import ImageDraw


def tail(name, bold, critter_id, T_P, items, header, header_line, bgc, chords, bpm, scene, scene_audio, end_hero=None):
    """Shared back half: 2 products -> game -> end card. scene(f, t) draws t < T_P and returns f."""
    T_P2, T_GAME = T_P + 3.0, T_P + 6.0
    T_END = T_GAME + 3.5
    D = T_END + 3.4
    riff = RIFF_DARK if bold else RIFF_A
    song = make_song(bpm, math.ceil((D + 1) * bpm / 240), chords, riff, style='dance' if bold else 'pop', lead_gain=0.3)

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        scene_audio(mix)
        mix.add(T_P, A.whoosh(0.4), 0.3)
        mix.add(T_P + 0.25, say_n(header_line, bold), 0.9, voice=True)
        mix.add(T_P2, A.whoosh(0.4), 0.3)
        mix.add(T_GAME + 0.05, say_n('Beat our mini game, get ten percent off.' if bold else
                                     'Play the game on our site and win ten percent off.', bold), 0.9, voice=True)
        mix.add(T_END + 0.35, say_n('Meme Critter Mart. Link in bio.', bold), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg(*bgc)
        if t >= T_END:
            (dark_end if bold else promo_end)(f, song, t, T_END, end_hero or critter_id)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < T_P:
            return finish(scene(f, t, song))
        if t < T_P2:
            show_product(f, t, T_P, items[0], critter_id, song, out=T_P2)
            price_tag(f, t, T_P + 0.2, *PRICES[items[0]])
        else:
            show_product(f, t, T_P2, items[1], critter_id, song, critter_side=-1)
            price_tag(f, t, T_P2 + 0.2, *PRICES[items[1]])
        place(f, text_cached(header, fit_size(header, 820, 80, 46), '#a3e635' if bold else '#ffffff'), W / 2, 370, 1, 1, -2)
        t0 = T_P if t < T_P2 else T_P2
        sk = pop_in(t, t0 + 0.35, 0.3)
        place(f, star(230, '#ef4444' if bold else '#ff4fa3', 12, 0.78), 820, 560, sk, sk, (t * 40) % 360)
        place(f, text_cached('NEW', 58, '#ffffff'), 820, 562, sk, sk, -12)
        ck = pop_in(t, T_P + 0.6, 0.3) * (1 + 0.05 * math.sin(t * 8))
        place(f, pill('tap link in bio to shop', 52, '#ffffff', '#ef4444' if bold else '#7c3aed'), W / 2, 1620, ck, ck)
        flash(f, t, t0, 0.15, 0.6)
        return finish(f)

    return name, D, audio, frame


def top_text(f, t, l1, l2, c2='#fde047', y=340):
    k1 = pop_in(t, -0.1, 0.3)
    place(f, text_cached(l1, fit_size(l1, 900, 88, 50), '#ffffff'), W / 2, y, k1, k1)
    if l2:
        k2 = pop_in(t, 0.15, 0.3)
        place(f, text_cached(l2, fit_size(l2, 940, 100, 56), c2), W / 2, y + 125, k2, k2)


def dizzy(f, t, x, y, r=110):
    for i in range(3):
        a = t * 6 + i * 2.09
        place(f, star(70, '#fde047'), x + r * math.cos(a), y + 0.35 * r * math.sin(a), 1, 1, a * 40)


# ---------------- 1. don't be like this guy (ladder fail) ----------------
def clip_ladder():
    T_FALL, T_HIT, T_P = 1.7, 2.25, 3.9
    LX, LTOP, LBOT = 600, 760, 1560

    def lights(d, x1, y1, x2, y2, t, sag=60):
        pts = [(x1 + (x2 - x1) * i / 20, y1 + (y2 - y1) * i / 20 + sag * math.sin(math.pi * i / 20)) for i in range(21)]
        d.line(pts, fill='#1f1235', width=5)
        cols = ['#ef4444', '#fde047', '#22c55e', '#38bdf8', '#ff4fa3']
        for i, (x, y) in enumerate(pts[1::2]):
            on = int(t * 6 + i) % 2 == 0
            d.ellipse([x - 13, y, x + 13, y + 30], fill=cols[i % 5] if on else '#64748b', outline='#1f1235', width=3)

    def scene(f, t, song):
        d = ImageDraw.Draw(f)
        # house wall + roof edge
        d.rectangle([0, 620, 420, 1560], fill='#fca5a5', outline='#1f1235', width=6)
        d.polygon([(-20, 640), (440, 640), (420, 560), (0, 560)], fill='#7c2d12', outline='#1f1235')
        d.rectangle([0, 1560, W, H], fill='#e2e8f0')
        tilt = 0 if t < T_FALL else min(1, (t - T_FALL) / (T_HIT - T_FALL))
        ang = tilt ** 2 * 75
        # ladder rotates about its foot
        foot = (LX + 150, LBOT)
        def rot(x, y):
            a = math.radians(ang)
            dx, dy = x - foot[0], y - foot[1]
            return (foot[0] + dx * math.cos(a) - dy * math.sin(a), foot[1] + dx * math.sin(a) + dy * math.cos(a))
        for rx in (LX, LX + 150):
            d.line([rot(rx - (LX + 75 - rx) * 0.1, LTOP), rot(rx, LBOT)], fill='#a16207', width=18)
        for i in range(7):
            y = LTOP + 60 + i * 110
            d.line([rot(LX, y), rot(LX + 150, y)], fill='#ca8a04', width=12)
        if t < T_HIT:
            lights(d, 0, 640, *rot(LX + 40, LTOP + 40), t)
        else:
            lights(d, 0, 640, 520, 1540, t, 30)
        wob = 6 * math.sin(t * 14) * min(1, t / 1.5)
        if t < T_FALL:
            place(f, critter('rock', 300, 'open', 'closed'), LX + 75 + wob * 3, LTOP - 90, 1, 1, wob)
        elif t < T_HIT:
            p = (t - T_FALL) / (T_HIT - T_FALL)
            x = LX + 75 + p * 260
            y = LTOP - 90 + (p ** 2) * (1430 - (LTOP - 90))
            place(f, critter('rock', 300, 'open', 'open'), x, y, 1, 1, -p * 200)
        else:
            sq = math.exp(-(t - T_HIT) * 9)
            place(f, critter('rock', 300, 'closed', 'open'), 860, 1450, 1 + 0.3 * sq, 1 - 0.3 * sq, 180 if t < T_HIT + 0.5 else 12)
            dizzy(f, t, 860, 1320)
            slam(f, (t - T_HIT - 0.05) / 0.25, text_cached('BONK.', 190, '#ef4444'), W / 2, 1050, 0)
            flash(f, t, T_HIT)
        top_text(f, t, "don't be like this guy", 'hanging the Christmas lights' if t < T_HIT + 0.6 else 'be cozy instead.',
                 '#fde047' if t < T_HIT + 0.6 else '#a3e635')
        if t < T_HIT:
            wk = 1 + 0.06 * math.sin(t * 10)
            place(f, pill('wait for it...', 54, INK, '#ffffff'), W / 2, 1700, wk, wk, -3)
        return shake(f, t, T_HIT, 34)

    def sa(mix):
        mix.add(0.05, A.say("Don't be like this guy.", NARR), 0.9, voice=True)
        mix.add(1.0, A.say('Whoa, whoa, whoa!', CRITTERS['rock']['pitch']), 0.85, voice=True)
        mix.add(T_FALL, A.slide_whistle(1400, 200, 0.55) * 0.5, 0.5)
        mix.add(T_HIT, A.kick(), 1.0)
        mix.add(T_HIT, A.boing(160), 0.5)
        mix.add(T_HIT + 0.7, A.say('Be cozy instead.', NARR), 0.9, voice=True)

    return tail('b3_t1_ladder_fail', False, 'rock', T_P, ['rock-sweats', 'ghost-hoodie'], 'stay inside. be cozy.',
                'Stay inside. Be cozy.', ('#bae6fd', '#e0f2fe'), ['C', 'G', 'Am', 'F'], 122, scene, sa)


# ---------------- 2. 5 stages of waking up ----------------
STAGES = [('blorbo', 'closed', 'denial'), ('blorbo', 'closed', 'snooze x7'), ('toast', 'open', 'PANIC'),
          ('toast', 'open', 'coffee'), ('blorbo', 'closed', 'cozy fit')]


def clip_stages():
    T0, STEP, T_P = 1.15, 0.62, 4.6

    def scene(f, t, song):
        top_text(f, t, '5 stages of', 'waking up:', '#ff4fa3', y=330)
        for i, (cid, eyes, label) in enumerate(STAGES):
            s = pop_in(t, T0 + i * STEP, 0.3)
            y = 660 + i * 215
            place(f, disc(130, '#ffffff', INK, 5), 150, y, s, s)
            place(f, text_cached(str(i + 1), 64, '#7c3aed', INK), 150, y + 2, s, s)
            if i == 4:
                place(f, product('nap-hoodie', 200), 330, y, s, s, 4 * math.sin(t * 6))
            else:
                j = 10 * math.sin(t * 50) if label == 'PANIC' and t > T0 + i * STEP else 0
                place(f, critter(cid, 185, eyes, 'open' if label in ('PANIC', 'coffee') else 'closed'), 330 + j, y, s, s)
            col = '#ef4444' if label == 'PANIC' else ('#ff4fa3' if i == 4 else '#ffffff')
            place(f, text_cached(label, 100 if i == 4 else 90, col), 680, y, s, s, -3 if i == 4 else 0)
        if t >= T0 + 4 * STEP:
            confetti_layer(f, t, seed=5, count=40, t0=T0 + 4 * STEP)
            flash(f, t, T0 + 4 * STEP, 0.15, 0.5)
        return f

    def sa(mix):
        mix.add(0.05, A.say('Five stages of waking up.', NARR), 0.9, voice=True)
        lines = ['Denial.', 'Snooze.', 'Panic!', 'Coffee.', 'Cozy fit!']
        for i, (cid, _, _) in enumerate(STAGES):
            mix.add(T0 + i * STEP, A.pop(), 0.5)
            mix.add(T0 + i * STEP + 0.05, A.say(lines[i], CRITTERS[cid]['pitch']), 0.85, voice=True)
        mix.add(T0 + 4 * STEP, A.sparkle(A.n('C6'), 8), 0.4)

    return tail('b3_t2_five_stages', False, 'blorbo', T_P, ['nap-hoodie', 'toast-sweats'], 'stage 5 starts here',
                'Stage five starts here.', ('#fbcfe8', '#ede9fe'), ['F', 'C', 'Am', 'G'], 120, scene, sa)


# ---------------- 3. Dear Santa, I'm a size... + wrapping-paper reveal ----------------
def clip_santa():
    T_SLAM, T_GIFT, T_P = 1.9, 2.7, 4.1

    def gift(f, t, shake_amt):
        im = Image.new('RGBA', (520, 460), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 80, 510, 450], 24, fill='#ef4444', outline='#1f1235', width=8)
        d.rounded_rectangle([0, 40, 520, 150], 20, fill='#dc2626', outline='#1f1235', width=8)
        d.rectangle([230, 40, 290, 450], fill='#fde047', outline='#1f1235', width=6)
        d.ellipse([170, 0, 260, 60], fill='#fde047', outline='#1f1235', width=6)
        d.ellipse([260, 0, 350, 60], fill='#fde047', outline='#1f1235', width=6)
        place(f, im, W / 2 + shake_amt * math.sin(t * 40), 1080, 1, 1, shake_amt * 0.4 * math.sin(t * 33))

    def scene(f, t, song):
        top_text(f, t, 'Dear Santa,', "I'm a size...", '#fde047')
        if t < T_GIFT:
            # letter + ghost writing it
            d = ImageDraw.Draw(f)
            d.rounded_rectangle([200, 640, 880, 1180], 20, fill='#fffbeb', outline='#1f1235', width=6)
            for i in range(5):
                n = min(1, max(0, (t - 0.3 - i * 0.25) / 0.25))
                d.line([260, 720 + i * 90, 260 + 560 * n * (0.6 + 0.4 * ((i * 7) % 3) / 2), 720 + i * 90], fill='#94a3b8', width=8)
            place(f, critter('ghost', 300, 'open', 'open' if t > T_SLAM else 'closed'), 820, 1250 - 20 * math.sin(t * 3))
            if t >= T_SLAM:
                slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached('COZY.', 200, '#ff4fa3'), W / 2, 1450, -4)
                flash(f, t, T_SLAM)
                confetti_layer(f, t, seed=7, count=40, t0=T_SLAM)
        else:
            k = pop_in(t, T_GIFT, 0.3)
            if k > 0:
                gift(f, t, 14 * min(1, (t - T_GIFT) / 1.0))
            place(f, pill('for you?', 62, '#ffffff', '#16a34a'), W / 2, 1450, k, k, -3)
            place(f, critter('ghost', 240, 'open', 'closed'), 860, 1420 - 20 * math.sin(t * 3))
        return shake(f, t, T_SLAM, 20)

    def sa(mix):
        mix.add(0.05, A.say("Dear Santa, I'm a size...", NARR), 0.9, voice=True)
        mix.add(T_SLAM, A.kick(), 0.8)
        mix.add(T_SLAM + 0.1, A.echo(A.say('Cozy.', CRITTERS['ghost']['pitch']), 0.11, 0.3), 0.9, voice=True)
        mix.add(T_GIFT, A.say('Ooh, for me?', CRITTERS['ghost']['pitch']), 0.85, voice=True)
        mix.add(T_P - 0.05, A.whoosh(0.5), 0.5)
        mix.add(T_P, A.sparkle(A.n('E6'), 10), 0.4)

    return tail('b3_t3_dear_santa', False, 'ghost', T_P, ['ghost-hoodie', 'ghost-sweats'], 'santa: this one pls',
                'Santa, this one please.', ('#dcfce7', '#fecaca'), ['C', 'Am', 'F', 'G'], 118, scene, sa)


# ---------------- 4. I feel like I haven't done much this year ----------------
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
MCOL = ['#bfdbfe', '#fbcfe8', '#bbf7d0', '#fef08a', '#fed7aa', '#a5f3fc', '#fde68a', '#fecdd3', '#ddd6fe', '#fdba74',
        '#d9f99d', '#c7d2fe']


def clip_year():
    T0, STEP = 1.9, 0.24
    T_SLAM = T0 + STEP * 12
    T_P = T_SLAM + 1.3

    def scene(f, t, song):
        if T0 <= t < T_SLAM:
            i = int((t - T0) / STEP)
            f.paste(Image.new('RGBA', f.size, MCOL[i]), (0, 0))
            place(f, text_cached(MONTHS[i], 220, '#ffffff'), W / 2, 760, 1, 1, (-1) ** i * 4)
            place(f, critter('blorbo', 420, 'closed', 'closed'), W / 2 + ((i * 97) % 300) - 150, 1180, 1, 1, (-1) ** i * 12)
            place(f, text_cached('z', 90, '#7c3aed'), W / 2 + 230, 980 - 30 * ((t * 4) % 1))
        elif t < T0:
            place(f, critter('blorbo', 460, 'closed', 'closed'), W / 2, 1080 + 10 * math.sin(t * 2))
        else:
            place(f, critter('blorbo', 460, 'closed', 'open'), W / 2, 1000)
            slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached('12 months. 1 hobby.', fit_size('12 months. 1 hobby.', 940, 110, 60), '#ffffff'),
                 W / 2, 1360, 0)
            k = pop_in(t, T_SLAM + 0.35, 0.3)
            place(f, text_cached('NAPS.', 200, '#7c3aed'), W / 2, 1530, k, k, -4)
            flash(f, t, T_SLAM)
            confetti_layer(f, t, seed=3, count=40, t0=T_SLAM)
        top_text(f, t, "I feel like I haven't done", 'much this year...', '#7c3aed', y=330)
        return shake(f, t, T_SLAM, 20)

    def sa(mix):
        mix.add(0.05, A.say("I feel like I haven't done much this year.", NARR), 0.9, voice=True)
        for i in range(12):
            mix.add(T0 + i * STEP, A.pop(), 0.35)
        mix.add(T_SLAM, A.kick(), 0.9)
        mix.add(T_SLAM + 0.3, A.say('Naps. So many naps.', CRITTERS['blorbo']['pitch']), 0.9, voice=True)

    return tail('b3_t4_this_year', False, 'blorbo', T_P, ['nap-tee', 'jan27-nap-hoodie'], 'new year, same nap',
                'New year, same nap. The drop lands January first.', ('#ede9fe', '#c7d2fe'), ['F', 'C', 'G', 'Am'], 120,
                scene, sa)


# ---------------- 5. do this when you get paid (bold) ----------------
PAY = [('1. pay bills', '#ffffff'), ('2. pay rent', '#ffffff'), ('3. $3.47 left', '#ef4444'), ('4. new hoodie anyway', '#a3e635')]


def clip_payday():
    T0, STEP = 1.4, 0.75
    T_P = T0 + STEP * 4 + 0.9

    def scene(f, t, song):
        top_text(f, t, 'do this when', 'you get paid:', '#a3e635')
        for i, (txt, col) in enumerate(PAY):
            s = pop_in(t, T0 + i * STEP, 0.25)
            y = 720 + i * 160
            if i == 3:
                slam(f, (t - T0 - i * STEP) / 0.25, text_cached(txt, fit_size(txt, 940, 96, 60), col), W / 2, y + 40, -3)
            else:
                place(f, text_cached(txt, 80, col), W / 2, y, s, s)
                if i < 2:
                    place(f, text_cached('ok', 50, '#22c55e'), 900, y, s, s, 10)
        zap = t >= T0 + 3 * STEP
        if zap:
            lightning(f, t, 4)
            flash(f, t, T0 + 3 * STEP)
        j = 14 * math.sin(t * 60) if zap else 0
        place(f, critter('toast', 360, 'open', 'open' if zap else 'closed'), W / 2 + j, 1470)
        return shake(f, t, T0 + 3 * STEP, 26)

    def sa(mix):
        mix.add(0.05, narr('Do this when you get paid.'), 0.9, voice=True)
        lines = ['Pay bills.', 'Pay rent.', 'Three forty seven left.', 'New hoodie anyway.']
        for i in range(4):
            mix.add(T0 + i * STEP, beep() if i < 3 else A.kick(), 0.6)
            mix.add(T0 + i * STEP + 0.05, narr(lines[i]), 0.9, voice=True)

    return tail('b3_t5_payday', True, 'toast', T_P, ['nap-hoodie', 'toast-sweats'], 'worth every cent',
                'Worth every cent.', ('#052e16', '#111827'), ['Am', 'F', 'C', 'G'], 126, scene, sa)


# ---------------- 6. bottle-chop challenge fail (bold) ----------------
def clip_chop():
    T_JUMP, T_MISS, T_P = 1.9, 2.5, 4.0

    def bottles(d, cx, base):
        for i in range(3):
            x = cx + (i - 1) * 90
            d.rounded_rectangle([x - 30, base - 200, x + 30, base], 14, fill='#7dd3fc', outline='#1f1235', width=5)
            d.rectangle([x - 14, base - 240, x + 14, base - 196], fill='#0ea5e9', outline='#1f1235', width=5)

    def scene(f, t, song):
        d = ImageDraw.Draw(f)
        d.rectangle([0, 1480, W, H], fill='#27272a')
        d.rectangle([640, 1260, 940, 1480], fill='#78350f', outline='#1f1235', width=6)
        bottles(d, 790, 1260)
        top_text(f, t, 'bottle chop challenge', 'attempt #47', '#a3e635')
        if t < T_JUMP:
            wob = 3 * math.sin(t * 8)
            place(f, critter('duck', 340, 'open', 'closed'), 300, 1320, 1, 1, -10 + wob)
            place(f, pill('focus...', 50, '#ffffff', '#ef4444'), 300, 1080)
        elif t < T_MISS:
            p = (t - T_JUMP) / (T_MISS - T_JUMP)
            place(f, critter('duck', 340, 'open', 'open'), 300 + p * 650, 1320 - 420 * math.sin(math.pi * p), 1, 1, -p * 720)
        else:
            sq = math.exp(-(t - T_MISS) * 9)
            place(f, critter('duck', 340, 'closed', 'open'), 860, 1560, 1 + 0.3 * sq, 1 - 0.3 * sq, 150)
            dizzy(f, t, 860, 1440)
            slam(f, (t - T_MISS - 0.05) / 0.25, text_cached('MISSED.', 190, '#ef4444'), W / 2, 820, 0)
            k = pop_in(t, T_MISS + 0.6, 0.3)
            place(f, text_cached("don't be like duck.", 76, '#ffffff'), W / 2, 980, k, k, -2)
            flash(f, t, T_MISS)
        return shake(f, t, T_MISS, 30)

    def sa(mix):
        mix.add(0.05, narr('Bottle chop challenge. Attempt forty seven.'), 0.9, voice=True)
        mix.add(T_JUMP, A.say('Hi-yah!', CRITTERS['duck']['pitch']), 0.9, voice=True)
        mix.add(T_JUMP + 0.1, A.whoosh(0.5), 0.5)
        mix.add(T_MISS, A.kick(), 1.0)
        mix.add(T_MISS, A.boing(150), 0.5)
        mix.add(T_MISS + 0.6, narr("Don't be like duck."), 0.9, voice=True)

    return tail('b3_t6_bottle_chop_fail', True, 'duck', T_P, ['duck-tee', 'duck-shorts'], 'nailed the fit at least',
                'Nailed the fit, at least.', ('#18181b', '#3f3f46'), ['Am', 'F', 'C', 'G'], 128, scene, sa)



def stitch_clip(name, cid, line_txt, line_say, slam_word, slam_color, pid, bold, bgc):
    """Stitch reply (goes after another creator's clip in TikTok's Stitch flow): reaction, product, link in bio."""
    T_SLAM, T_P, T_END = 0.9, 2.3, 5.6
    D = T_END + 2.6
    song = make_song(124, math.ceil((D + 1) * 124 / 240), ['Am', 'F', 'C', 'G'] if bold else ['C', 'G', 'Am', 'F'],
                     RIFF_DARK if bold else RIFF_A, style='dance', lead_gain=0.3)

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        v = A.say(line_say, CRITTERS[cid]['pitch'])
        if cid == 'ghost':
            v = A.echo(v, 0.11, 0.3)
        mix.add(0.05, v, 0.95, voice=True)
        mix.add(T_SLAM, A.kick(), 0.9)
        mix.add(T_P, A.whoosh(0.4), 0.35)
        mix.add(T_P + 0.2, say_n('Get the fit. Link in bio.', bold), 0.9, voice=True)
        mix.add(T_END + 0.2, say_n('Meme Critter Mart.', bold), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg(*bgc)
        if t >= T_END:
            (dark_end if bold else promo_end)(f, song, t, T_END, cid)
            return finish(f)
        if t < T_P:
            k = pop_in(t, -0.1, 0.25)
            place(f, text_cached(line_txt, fit_size(line_txt, 940, 96, 56), '#ffffff'), W / 2, 420, k, k, -2)
            sq = math.exp(-(t - T_SLAM) * 8) if t >= T_SLAM else 0
            place(f, critter(cid, 600, 'open', 'open' if t < 1.6 else 'closed'), W / 2, 960, (1 + 0.2 * sq) * k, (1 - 0.15 * sq) * k)
            if t >= T_SLAM:
                slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached(slam_word, fit_size(slam_word, 940, 180, 90), slam_color), W / 2, 1420, 0)
                flash(f, t, T_SLAM)
            return finish(shake(f, t, T_SLAM, 22))
        show_product(f, t, T_P, pid, cid, song, out=T_END)
        price_tag(f, t, T_P + 0.2, *PRICES[pid])
        sk = pop_in(t, T_P + 0.35, 0.3)
        place(f, star(230, '#ef4444' if bold else '#ff4fa3', 12, 0.78), 820, 560, sk, sk, (t * 40) % 360)
        place(f, text_cached('NEW', 58, '#ffffff'), 820, 562, sk, sk, -12)
        ck = pop_in(t, T_P + 0.4, 0.3) * (1 + 0.05 * math.sin(t * 8))
        place(f, pill('tap link in bio to shop', 52, '#ffffff', '#ef4444' if bold else '#7c3aed'), W / 2, 1620, ck, ck)
        place(f, pill('play the game on our site: 10% off', 44, INK, '#fde047'), W / 2, 1740, ck, ck)
        flash(f, t, T_P, 0.15, 0.6)
        return finish(f)

    return name, D, audio, frame


CLIPS3 = {
    's1': lambda: stitch_clip('stitch1_dont_be_like_this_guy', 'rock', "don't be like this guy.", "Don't be like this guy.",
                              'BE UNBOTHERED.', '#a3e635', 'rock-sweats', True, ('#111827', '#374151')),
    's2': lambda: stitch_clip('stitch2_me_watching_this', 'duck', 'me watching this like:', 'Wait, what?',
                              '???', '#ff4fa3', 'duck-tee', False, ('#fef9c3', '#fde68a')),
    's3': lambda: stitch_clip('stitch3_shouldve_stayed_in', 'blorbo', "should've stayed in bed.", "Should've stayed in bed.",
                              'NAP INSTEAD.', '#c084fc', 'nap-hoodie', False, ('#ede9fe', '#c7d2fe')),
    't1': clip_ladder, 't2': clip_stages, 't3': clip_santa, 't4': clip_year, 't5': clip_payday, 't6': clip_chop}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(CLIPS3)
    for nm in names:
        name, D, audio, frame = CLIPS3[nm]()
        if '--still' in sys.argv:
            ts = [0.3, 1.2, 1.9, 2.3, 2.8, 3.5, 4.3, 6.0]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, x in enumerate(ts):
                sheet.paste(frame(x).convert('RGB').resize((270, 480)), (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1))
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
