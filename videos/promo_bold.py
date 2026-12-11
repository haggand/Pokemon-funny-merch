"""Bolder, guy-leaning promo clips: dark colors, louder beat, gamer/gym humor, male narrator."""
import os, sys, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from promo import *  # noqa: shared pieces (make_song, show_product, price_tag, game_hook, slam, shake, PRICES...)

RYAN = os.environ.get('NARRATOR_VOICE', os.path.join(os.path.dirname(A.VOICE_MODEL), 'en_US-ryan-medium.onnx'))
if not os.path.exists(RYAN):
    RYAN = '/tmp/voices/en_US-ryan-medium.onnx'


def narr(text):
    return A.say(text, 1.0, model=RYAN)


def beep():
    t = A.tt(0.12)
    x = np.sign(np.sin(2 * np.pi * 880 * t)) * 0.4
    return A.lp(x, 4000) * A.env_adsr(len(t), 0.005, 0.05, 0.9, 0.02)


RIFF_DARK = [('', 'A4', .5), (None, None, .5), ('', 'A4', .25), ('', 'A4', .25), ('', 'C5', .5), ('', 'E5', .5), (None, None, .5),
             ('', 'D5', .5), ('', 'C5', .5), ('', 'A4', 1), (None, None, 3)]


def dark_end(f, song, t, t0, hero=None):
    bg = rays(t * 25, '#111827', '#1e1b4b', 18, W / 2, 820)
    f.alpha_composite(bg)
    k = pop_in(t, t0, 0.35)
    place(f, text_cached('MEME', 140, '#a3e635'), W / 2, 360, k, k, -3)
    place(f, text_cached('CRITTER MART', 112, '#ffffff'), W / 2, 500, k, k, 2)
    for i, cid in enumerate(END_ROW):
        s = pop_in(t, t0 + 0.1 + 0.06 * i, 0.3)
        row, col = divmod(i, 3)
        big = 1.2 if cid == hero else 1.0
        draw_critter(f, song, cid, t, 230 + col * 310, 760 + row * 260, 220, amp=30, phase=i * 0.5,
                     scale=s * big, seed=i, floaty=(cid == 'ghost'))
    ck = pop_in(t, t0 + 0.35, 0.3)
    place(f, pill('link in bio', 64, INK, '#a3e635'), W / 2, 1150, ck, ck, -2)
    place(f, text_cached(URL, 76, '#ffffff'), W / 2, 1265, ck, ck)
    gk = pop_in(t, t0 + 0.6, 0.3)
    place(f, pill('Beat Critter Catch: win 10% off', 46, '#ffffff', '#7c3aed'), W / 2, 1375, gk, gk, 2)


@functools.lru_cache(1)
def error_window():
    s = 3
    w, h = 820, 330
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * s - 1, h * s - 1], radius=24 * s, fill=INK)
    d.rounded_rectangle([8 * s, 8 * s, (w - 8) * s, (h - 8) * s], radius=18 * s, fill='#f1f5f9')
    d.rounded_rectangle([8 * s, 8 * s, (w - 8) * s, 80 * s], radius=18 * s, fill='#ef4444')
    d.rectangle([8 * s, 50 * s, (w - 8) * s, 80 * s], fill='#ef4444')
    f1, f2 = font(46 * s), font(60 * s)
    d.text((34 * s, 18 * s), 'headache.exe', font=f1, fill='#ffffff')
    d.text((w * s / 2, 150 * s), 'has stopped responding', font=f2, fill=INK, anchor='mm')
    d.rounded_rectangle([(w / 2 - 90) * s, 225 * s, (w / 2 + 90) * s, 300 * s], radius=14 * s, fill=INK)
    d.text((w * s / 2, 262 * s), 'OK', font=f1, fill='#ffffff', anchor='mm')
    return im.resize((w, h), Image.LANCZOS)


def glitch_critter(f, cid, x, y, size, t, eyes='open', mouth='closed', amount=1.0):
    img = critter(cid, size, eyes, mouth)
    j = int(14 * amount * math.sin(t * 53))
    place(f, silhouette(img, (34, 211, 238, 170)), x - 12 * amount + j, y)
    place(f, silhouette(img, (236, 72, 153, 170)), x + 12 * amount - j, y)
    place(f, img, x + j * 0.3, y)


@functools.lru_cache(1)
def barbell():
    s = 3
    w, h = 900, 200
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60 * s, 88 * s, (w - 60) * s, 112 * s], radius=10 * s, fill='#94a3b8', outline=INK, width=5 * s)
    for x in (110, 170, w - 170 - 50, w - 110 - 50):
        d.rounded_rectangle([x * s, 10 * s, (x + 50) * s, 190 * s], radius=12 * s, fill='#334155', outline=INK, width=5 * s)
    return im.resize((w, h), Image.LANCZOS)


def lightning(f, t, seed):
    r = np.random.default_rng(seed + int(t * 12))
    d = ImageDraw.Draw(f)
    for _ in range(2):
        x = r.uniform(100, 980)
        y = 250
        pts = [(x, y)]
        while y < 900:
            x += r.uniform(-70, 70)
            y += r.uniform(60, 120)
            pts.append((x, y))
        d.line(pts, fill='#fde047', width=12, joint='curve')
        d.line(pts, fill='#ffffff', width=4)


def bold_clip(name, bpm, hook_fn, hook_audio, items, critter_id, header, header_line, chords, bgc):
    T_P, T_P2, T_GAME = 3.4, 6.4, 9.4
    T_END = T_GAME + 3.5
    song = make_song(bpm, math.ceil((T_END + 3.3) * bpm / 240), chords, RIFF_DARK, style='dance', lead_gain=0.3)
    D = song.duration

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        hook_audio(mix)
        mix.add(T_P, A.whoosh(0.4), 0.3)
        mix.add(T_P + 0.25, narr(header_line), 0.9, voice=True)
        mix.add(T_P2, A.whoosh(0.4), 0.3)
        mix.add(T_GAME + 0.05, narr('Beat our mini game, get ten percent off.'), 0.9, voice=True)
        mix.add(T_END + 0.3, narr('Meme Critter Mart. Link in bio.'), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg(*bgc)
        if t >= T_END:
            dark_end(f, song, t, T_END, critter_id)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < T_P:
            return finish(hook_fn(f, song, t))
        if t < T_P2:
            show_product(f, t, T_P, items[0], critter_id, song, out=T_P2)
            price_tag(f, t, T_P + 0.2, *PRICES[items[0]])
        else:
            show_product(f, t, T_P2, items[1], critter_id, song, critter_side=-1)
            price_tag(f, t, T_P2 + 0.2, *PRICES[items[1]])
        place(f, text_cached(header, fit_size(header, 820, 80, 46), '#a3e635'), W / 2, 370, 1, 1, -2)
        return finish(f)

    return name, D, audio, frame


# ---------------- B1: ranked ----------------

def clip_ranked():
    def hook(f, song, t):
        place(f, text_cached('my brain after', 84, '#ffffff'), W / 2, 340)
        place(f, text_cached('6 HOURS OF RANKED:', 96, '#22d3ee'), W / 2, 470)
        glitch_critter(f, 'duck', W / 2, 930, 560, t, mouth='open' if 2.3 < t < 2.8 else 'closed',
                       amount=0.4 + (1.2 if t > 1.7 else 0))
        if t > 1.7:
            k = pop_in(t, 1.7, 0.2)
            place(f, error_window(), W / 2, 1330, k, k, -2)
        return shake(f, t, 1.7, 22)

    def hook_audio(mix):
        mix.add(0.05, narr('My brain after six hours of ranked.'), 0.9, voice=True)
        mix.add(1.7, beep(), 0.6)
        mix.add(1.9, beep(), 0.6)
        mix.add(2.3, A.say('Quack?', CRITTERS['duck']['pitch']), 0.9, voice=True)

    return bold_clip('promo6_ranked_brain', 128, hook, hook_audio, ['duck-tee', 'duck-shorts'], 'duck',
                     'official merch of losing streaks', 'The official merch of losing streaks.',
                     ['Am', 'F', 'C', 'G'], ('#0f172a', '#312e81'))


# ---------------- B2: pre-workout ----------------

def clip_preworkout():
    def hook(f, song, t):
        if t > 1.5 and int(t * 8) % 2 == 0:
            f.alpha_composite(Image.new('RGBA', (W, H), (253, 224, 71, 70)))
        place(f, text_cached('me after ONE scoop', 84, '#ffffff'), W / 2, 340)
        place(f, text_cached('of pre-workout:', 96, '#fde047'), W / 2, 470)
        amt = 0 if t < 1.5 else 1
        j = 18 * amt
        if amt:
            lightning(f, t, 3)
        place(f, critter('toast', 560, 'open', 'open' if t > 1.5 else 'closed'),
              W / 2 + j * math.sin(t * 61), 950 + j * math.cos(t * 47), 1 + 0.05 * amt * math.sin(t * 30), 1)
        if t > 1.6:
            slam(f, (t - 1.6) / 0.25, text_cached('I CAN SEE SOUNDS', 104, '#fde047'), W / 2, 1360, 0)
        return shake(f, t, 1.5, 30, 0.6)

    def hook_audio(mix):
        mix.add(0.05, narr('Me after one scoop of pre-workout.'), 0.9, voice=True)
        zap = A.slide_whistle(200, 1800, 0.5) * 0.5 + A.lp(A.rng.uniform(-1, 1, int(0.5 * A.SR)), 3000) * 0.3
        mix.add(1.5, zap, 0.5)
        mix.add(1.7, A.say('I can see sounds!', CRITTERS['toast']['pitch']), 0.9, voice=True)

    return bold_clip('promo7_preworkout_toast', 132, hook, hook_audio, ['toast-tee', 'toast-sweats'], 'toast',
                     'fully charged fits', 'Fully charged fits.', ['Em', 'C', 'G', 'D'], ('#18181b', '#3f3f46'))


# ---------------- B3: gym ----------------

def clip_gym():
    def hook(f, song, t):
        place(f, text_cached('me at the gym', 96, '#ffffff'), W / 2, 340)
        place(f, text_cached('on leg day:', 96, '#a3e635'), W / 2, 470)
        place(f, barbell(), W / 2, 760, 1, 1, 2 * math.sin(t * 3))
        b = song.beat(t)
        flop = abs(math.sin(math.pi * b))
        place(f, disc(420, (0, 0, 0, 80)), W / 2, 1180, 1.1, 0.2)
        place(f, critter('fish', 520, 'closed' if t > 1.8 else 'open', 'open'), W / 2, 1060 - 120 * flop,
              1 + 0.12 * (1 - flop), 1 - 0.12 * (1 - flop), 90 * (1 if int(b) % 2 else -1) * 0.25)
        if t > 1.8:
            slam(f, (t - 1.8) / 0.25, text_cached('PEAK PERFORMANCE.', 100, '#a3e635'), W / 2, 1360, 0)
        return f

    def hook_audio(mix):
        mix.add(0.05, narr('Me at the gym on leg day.'), 0.9, voice=True)
        for k in range(5):
            mix.add(0.5 + k * 60 / 120, A.flop_sfx(), 0.5)
        mix.add(1.9, A.say('Splash!', CRITTERS['fish']['pitch']), 0.9, voice=True)

    return bold_clip('promo8_leg_day_fish', 120, hook, hook_audio, ['fish-hoodie', 'fish-shorts'], 'fish',
                     'gym fits (results not included)', 'Gym fits. Results not included.', ['Dm', 'Bb', 'F', 'C'],
                     ('#052e16', '#0f172a'))


BOLD = {'ranked': clip_ranked, 'preworkout': clip_preworkout, 'gym': clip_gym}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(BOLD)
    for nm in names:
        name, D, audio, frame = BOLD[nm]()
        if '--still' in sys.argv:
            ts = [0.3, 2.0, 3.0, 4.5, 7.5, 10.5, 12.0, 14.5]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, x in enumerate(ts):
                sheet.paste(frame(x).convert('RGB').resize((270, 480)), (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1))
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
