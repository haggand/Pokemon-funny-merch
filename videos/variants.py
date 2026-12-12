"""Batch 2: twelve promo clips, four per audience (cute pastel / bold dark / everyone)."""
import os, sys, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from promo_bold import *  # noqa  (promo + bold helpers: narr, dark_end, glitch_critter, lightning ...)

AMY = None  # default voice


def say_n(text, bold):
    return narr(text) if bold else A.say(text, NARR)


def flash(f, t, t0, dur=0.18, peak=0.85):
    if t0 <= t < t0 + dur:
        a = int(255 * peak * (1 - (t - t0) / dur))
        f.alpha_composite(Image.new('RGBA', f.size, (255, 255, 255, a)))


def hook_clip(name, bold, critter_id, line1, line2, slam_word, slam_color, narr_hook, critter_line, items, header,
              header_line, bgc, chords, bpm, effect='drop'):
    """Generic meme hook -> critter reaction -> 2 products -> game -> end card."""
    hook_len = len(say_n(narr_hook, bold)) / A.SR
    T_SLAM = round(min(2.4, max(1.6, hook_len - 0.1)), 2)
    T_P = T_SLAM + 1.2
    T_P2, T_GAME = T_P + 3.0, T_P + 6.0
    T_END = T_GAME + 3.5
    riff = RIFF_DARK if bold else RIFF_A
    song = make_song(bpm, math.ceil((T_END + 3.3) * bpm / 240), chords, riff, style='dance' if bold else 'pop',
                     lead_gain=0.3)
    D = T_END + 3.4

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, say_n(narr_hook, bold), 0.9, voice=True)
        mix.add(T_SLAM, A.kick(), 0.8)
        if effect == 'zap':
            mix.add(T_SLAM, A.slide_whistle(200, 1800, 0.5) * 0.5, 0.5)
        elif effect == 'flop':
            mix.add(T_SLAM, A.flop_sfx(), 0.6)
        elif effect == 'glitch':
            mix.add(T_SLAM, beep(), 0.6)
            mix.add(T_SLAM + 0.2, beep(), 0.6)
        else:
            mix.add(T_SLAM, A.boing(240), 0.35)
        v = A.say(critter_line, CRITTERS[critter_id]['pitch'])
        if critter_id == 'ghost':
            v = A.echo(v, 0.11, 0.3)
        mix.add(T_SLAM + 0.15, v, 0.9, voice=True)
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
            (dark_end if bold else promo_end)(f, song, t, T_END, critter_id)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        if t < T_P:
            k1 = pop_in(t, -0.1, 0.3)
            place(f, text_cached(line1, fit_size(line1, 900, 84, 50), '#ffffff'), W / 2, 340, k1, k1)
            k2 = pop_in(t, 0.2, 0.3)
            place(f, text_cached(line2, fit_size(line2, 940, 100, 56), '#a3e635' if bold else '#fde047'), W / 2, 470, k2, k2)
            hit = t >= T_SLAM
            mouth = 'open' if T_SLAM + 0.1 < t < T_SLAM + 0.8 else 'closed'
            if effect == 'glitch' and hit:
                glitch_critter(f, critter_id, W / 2, 940, 560, t, mouth=mouth, amount=1.4)
            else:
                b = song.beat(t)
                if effect == 'zap' and hit:
                    lightning(f, t, 5)
                    j = 16
                    place(f, critter(critter_id, 560, 'open', mouth), W / 2 + j * math.sin(t * 61), 950 + j * math.cos(t * 47))
                elif effect == 'flop' and hit:
                    fl = abs(math.sin(math.pi * b * 2))
                    place(f, critter(critter_id, 540, 'closed', 'open'), W / 2, 1000 - 140 * fl, 1 + 0.12 * (1 - fl), 1 - 0.12 * (1 - fl), 20 * math.sin(b * math.pi))
                else:
                    sq = math.exp(-(t - T_SLAM) * 8) if hit else 0
                    bob = 12 * math.sin(t * 3)
                    eyes = 'closed' if (critter_id == 'blorbo' or blink(t, 1)) else 'open'
                    place(f, critter(critter_id, 560, eyes, mouth), W / 2, 950 + bob, 1 + 0.18 * sq, 1 - 0.14 * sq)
            if hit:
                slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached(slam_word, fit_size(slam_word, 940, 190, 90), slam_color),
                     W / 2, 1380, 0)
                if not bold:
                    confetti_layer(f, t, seed=len(name), count=40, t0=T_SLAM)
                flash(f, t, T_SLAM)
            else:
                wk = 1 + 0.06 * math.sin(t * 10)
                place(f, pill('wait for it...', 54, INK if not bold else '#ffffff', '#ffffff' if not bold else '#ef4444'),
                      W / 2, 1420, wk, wk, -3)
            return finish(shake(f, t, T_SLAM, 26))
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


PASTEL = dict(bold=False, chords=['F', 'C', 'Am', 'G'], bpm=120)
DARK = dict(bold=True, chords=['Am', 'F', 'C', 'G'], bpm=126)

CLIPS = {
    # ---- cute / pastel ----
    'c1': lambda: hook_clip('b2_c1_plans_cancelled', critter_id='ghost', line1='POV: your plans', line2='just got cancelled',
                            slam_word='YAY.', slam_color='#ff4fa3', narr_hook='Point of view: your plans just got cancelled.',
                            critter_line='Yay! Staying in!', items=['ghost-hoodie', 'ghost-sweats'], header='stay in. boo.',
                            header_line='Dressed for staying in.', bgc=('#ede9fe', '#c6dcef'), **PASTEL),
    'c2': lambda: hook_clip('b2_c2_trying_my_best', critter_id='fish', line1='me trying my', line2='absolute best:',
                            slam_word='SPLASH.', slam_color='#38bdf8', narr_hook='Me, trying my absolute best.',
                            critter_line='Splash!', items=['fish-shorts', 'fish-hoodie'], header='peak performance',
                            header_line='Peak performance. Probably.', bgc=('#cffafe', '#a5f3fc'), effect='flop', **PASTEL),
    'c3': lambda: hook_clip('b2_c3_group_chat', critter_id='duck', line1='me opening the group chat', line2='after 3 hours:',
                            slam_word='???', slam_color='#ff4fa3', narr_hook='Me opening the group chat after three hours.',
                            critter_line='Wait, what?', items=['duck-tee', 'duck-shorts'], header='confused but cute',
                            header_line='Confused, but cute.', bgc=('#fef9c3', '#fde68a'), **PASTEL),
    'c4': lambda: hook_clip('b2_c4_one_coffee', critter_id='toast', line1='me after ONE', line2='sip of coffee:',
                            slam_word='TOASTED.', slam_color='#fb923c', narr_hook='Me after one sip of coffee.',
                            critter_line="I'm awake! I'm awake!", items=['toast-tee', 'toast-sweats'], header='warm & toasty fits',
                            header_line='Warm and toasty fits.', bgc=('#ffedd5', '#fbcfe8'), effect='zap', **PASTEL),
    # ---- bold / dark ----
    'b1': lambda: hook_clip('b2_b1_6am_alarm', critter_id='rock', line1='me when the alarm', line2='goes off at 6AM:',
                            slam_word='NO.', slam_color='#ef4444', narr_hook='Me when the alarm goes off at six A M.',
                            critter_line='No.', items=['rock-tee', 'rock-sweats'], header='unbothered fits',
                            header_line='Unbothered fits.', bgc=('#111827', '#374151'), **DARK),
    'b2': lambda: hook_clip('b2_b2_left_on_read', critter_id='ghost', line1='me leaving the', line2='group chat on read:',
                            slam_word='GHOSTED.', slam_color='#e9d5ff', narr_hook='Me leaving the group chat on read.',
                            critter_line='Boo.', items=['ghost-hoodie', 'ghost-sweats'], header='certified ghost behavior',
                            header_line='Certified ghost behavior.', bgc=('#1e1b4b', '#0f172a'), **DARK),
    'b3': lambda: hook_clip('b2_b3_rest_day', critter_id='blorbo', line1='my gym schedule:', line2='rest day. every day.',
                            slam_word='RECOVERY.', slam_color='#c084fc', narr_hook='My gym schedule. Rest day. Every day.',
                            critter_line='Recovering.', items=['nap-hoodie', 'nap-tee'], header='recovery fits',
                            header_line='Recovery fits.', bgc=('#0f172a', '#3b0764'), **DARK),
    'b4': lambda: hook_clip('b2_b4_pc_overheated', critter_id='toast', line1='my PC after 9 hours', line2='of gaming:',
                            slam_word='OVERHEATED.', slam_color='#fde047', narr_hook='My P C after nine hours of gaming.',
                            critter_line="I'm cooked.", items=['toast-tee', 'toast-sweats'], header='built for long sessions',
                            header_line='Built for long sessions.', bgc=('#18181b', '#450a0a'), effect='glitch', **DARK),
}


# ---------------- everyone ----------------
QUIZ = [('blorbo', 'sleepy'), ('toast', 'dramatic'), ('duck', 'confused'), ('rock', 'grumpy'), ('fish', 'tries hard'),
        ('ghost', 'introvert')]


def clip_quiz():
    song = make_song(124, 9, ['C', 'G', 'Am', 'F'], RIFF_A, style='dance')
    D = song.duration
    T0, STEP = 1.3, 1.0
    T_CTA = T0 + STEP * 6
    T_GAME = T_CTA + 1.6
    T_END = T_GAME + 3.4
    D = T_END + 3.4

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('Which critter are you?', NARR), 0.9, voice=True)
        for i, (cid, trait) in enumerate(QUIZ):
            mix.add(T0 + i * STEP, A.pop(), 0.5)
            mix.add(T0 + i * STEP + 0.1, A.say(trait.capitalize() + '.', CRITTERS[cid]['pitch']), 0.8, voice=True)
        mix.add(T_CTA + 0.1, A.say('Tell us in the comments.', NARR), 0.9, voice=True)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.9, voice=True)
        mix.add(T_END + 0.3, A.say('Meme Critter Mart. Link in bio.', NARR), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = rays(t * 20, '#fde68a', '#fbcfe8', 16, W / 2, 900)
        if t >= T_END:
            promo_end(f, song, t, T_END)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        k = pop_in(t, -0.1, 0.3)
        place(f, text_cached('WHICH CRITTER', 120, '#ffffff'), W / 2, 330, k, k, -2)
        place(f, text_cached('ARE YOU?', 140, '#ff4fa3'), W / 2, 470, k, k, 2)
        for i, (cid, trait) in enumerate(QUIZ):
            s = pop_in(t, T0 + i * STEP, 0.35)
            row, col = divmod(i, 3)
            x, y = 230 + col * 310, 700 + row * 360
            draw_critter(f, song, cid, t, x, y, 230, amp=26, scale=s, seed=i, floaty=(cid == 'ghost'))
            place(f, pill(trait, 46, '#ffffff', INK), x, y + 150, s, s)
        if t >= T_CTA:
            ck = pop_in(t, T_CTA, 0.3)
            place(f, pill('comment yours!', 64, '#ffffff', '#ff4fa3'), W / 2, 1420, ck, ck, -3)
        return finish(f)

    return 'b2_e1_which_critter', D, audio, frame


def clip_this_or_that():
    song = make_song(124, 9, ['F', 'C', 'G', 'Am'], RIFF_A, style='pop')
    D = song.duration
    ROUNDS = [('nap-tee', 'rock-tee'), ('ghost-hoodie', 'fish-hoodie')]
    T0, RL = 1.3, 3.4
    T_GAME = T0 + RL * len(ROUNDS)
    T_END = T_GAME + 3.4
    D = T_END + 3.4

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('This or that? Comment one or two.', NARR), 0.9, voice=True)
        for r in range(len(ROUNDS)):
            mix.add(T0 + r * RL, A.whoosh(0.4), 0.35)
            mix.add(T0 + r * RL + 1.4, A.clap(), 0.4)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.9, voice=True)
        mix.add(T_END + 0.3, A.say('Meme Critter Mart. Link in bio.', NARR), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = base_bg('#e0f2fe', '#fbcfe8')
        if t >= T_END:
            promo_end(f, song, t, T_END)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        k = pop_in(t, -0.1, 0.3)
        place(f, text_cached('THIS or THAT?', 130, '#ffffff'), W / 2, 340, k, k, -2)
        if t < T0:
            draw_critter(f, song, 'duck', t, W / 2, 900, 460, amp=30, seed=1)
            place(f, text_cached('comment 1 or 2', 80, '#ff4fa3'), W / 2, 1300, k, k)
            return finish(f)
        r = min(len(ROUNDS) - 1, int((t - T0) / RL))
        t0 = T0 + r * RL
        for side, pid in enumerate(ROUNDS[r]):
            s = pop_in(t, t0 + side * 0.25, 0.35)
            x = 290 + side * 500
            place(f, product(pid, 460), x, 820, s, s, 3 * math.sin(t * 4 + side))
            place(f, pill(PRICES[pid][1], 54, INK, '#fde047'), x, 1080, s, s)
            place(f, disc(110, '#ff4fa3' if side == 0 else '#7c3aed', INK, 5), x, 560, s, s)
            place(f, text_cached(str(side + 1), 70, '#ffffff', INK), x, 562, s, s)
        vk = pop_in(t, t0 + 0.6, 0.3)
        place(f, text_cached('VS', 120, '#ef4444'), W / 2, 820, vk, vk, -8)
        place(f, pill('comment 1 or 2!', 56, '#ffffff', INK), W / 2, 1300, vk, vk)
        return finish(f)

    return 'b2_e2_this_or_that', D, audio, frame


def clip_collection():
    song = make_song(128, 9, ['C', 'Am', 'F', 'G'], RIFF_A, style='dance')
    D = song.duration
    ITEMS = ['nap-tee', 'toast-tee', 'duck-tee', 'rock-tee', 'ghost-hoodie', 'fish-hoodie', 'nap-hoodie',
             'toast-sweats', 'ghost-sweats', 'rock-sweats', 'fish-shorts', 'duck-shorts']
    T0, STEP = 1.2, 0.62
    T_GAME = T0 + STEP * len(ITEMS) + 0.3
    T_END = T_GAME + 3.4
    D = T_END + 3.4

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('The whole collection in ten seconds.', NARR), 0.9, voice=True)
        for i in range(len(ITEMS)):
            mix.add(T0 + i * STEP, A.pop(), 0.35)
        mix.add(T_GAME + 0.05, A.say('Play the game on our site and win ten percent off.', NARR), 0.9, voice=True)
        mix.add(T_END + 0.3, A.say('Meme Critter Mart. Link in bio.', NARR), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = rays(t * 30, '#c7d2fe', '#a5b4fc', 18, W / 2, 900)
        if t >= T_END:
            promo_end(f, song, t, T_END)
            return finish(f)
        if t >= T_GAME:
            game_hook(f, song, t, T_GAME, T_END - T_GAME)
            return finish(f)
        k = pop_in(t, -0.1, 0.3)
        place(f, text_cached('THE WHOLE DROP', 116, '#ffffff'), W / 2, 330, k, k, -2)
        place(f, text_cached('in 10 seconds', 90, '#fde047'), W / 2, 460, k, k, 2)
        if t < T0:
            draw_critter(f, song, 'fish', t, W / 2, 950, 460, amp=34, seed=2)
            return finish(f)
        i = min(len(ITEMS) - 1, int((t - T0) / STEP))
        pid = ITEMS[i]
        s = ease_out_back((t - T0 - i * STEP) / 0.2)
        place(f, disc(720, (255, 255, 255, 150)), W / 2, 880)
        place(f, product(pid, 640), W / 2, 880, s, s, 4 * math.sin(t * 7))
        name, price = PRICES[pid]
        place(f, pill(f'{name}  {price}', 52, '#ffffff', INK), W / 2, 1290)
        place(f, text_cached(f'{i + 1}/{len(ITEMS)}', 64, '#ffffff'), W / 2, 1400)
        return finish(f)

    return 'b2_e3_whole_collection', D, audio, frame


def clip_challenge():
    """Everyone: game-first challenge with a different hook than promo3."""
    song = make_song(132, 9, ['Am', 'F', 'C', 'G'], RIFF_B, style='dance')
    D = song.duration
    T_GAME, T_SHOP, T_END = 1.8, 9.0, 12.4
    D = T_END + 3.4

    def audio(path):
        mix = A.Mix(D)
        song.render_music(mix)
        mix.add(0.05, A.say('Twenty seconds. Fifteen critters. Ten percent off. Go!', NARR), 0.9, voice=True)
        for i in range(14):
            mix.add(T_GAME + 0.3 + i * 0.45, A.pop(), 0.3)
        mix.add(T_SHOP - 0.9, A.sparkle(A.n('C6'), 10), 0.4)
        mix.add(T_SHOP + 0.1, A.say('Your turn. Link in bio.', NARR), 0.9, voice=True)
        mix.add(T_END + 0.3, A.say('Meme Critter Mart.', NARR), 0.9, voice=True)
        mix.render(path)

    def frame(t):
        f = rays(t * 22, '#bbf7d0', '#86efac', 16, W / 2, 900)
        if t >= T_END:
            promo_end(f, song, t, T_END, 'fish')
            return finish(f)
        if t >= T_SHOP:
            k = pop_in(t, T_SHOP, 0.3)
            place(f, text_cached('YOUR TURN', 140, '#ffffff'), W / 2, 380, k, k, -3)
            place(f, pill('Critter Catch on memecrittermart.com', 46, INK, '#fde047'), W / 2, 520, k, k)
            for i, cid in enumerate(END_ROW):
                s = pop_in(t, T_SHOP + 0.1 + i * 0.07, 0.3)
                row, col = divmod(i, 3)
                draw_critter(f, song, cid, t, 230 + col * 310, 800 + row * 300, 240, amp=40, scale=s, seed=i,
                             floaty=(cid == 'ghost'))
            return finish(f)
        k = pop_in(t, -0.1, 0.3)
        place(f, text_cached('20 SEC. 15 CRITTERS.', 96, '#ffffff'), W / 2, 330, k, k, -2)
        place(f, text_cached('10% OFF.', 140, '#fde047'), W / 2, 470, k, k, 2)
        if t < T_GAME:
            draw_critter(f, song, 'duck', t, W / 2, 980, 460, amp=40, seed=1)
            return finish(f)
        lt = t - T_GAME
        place(f, game_card(), W / 2, 960)
        caught = min(15, int(lt / 0.45) + 1)
        for i in range(17):
            p = (lt - (i * 0.45 - 0.5)) / 0.5
            if 0 <= p < 1:
                x = 330 + ((i * 263) % 420)
                place(f, critter(END_ROW[i % 6], 120), x, 700 + p * 420, 1, 1, 100 * p)
        nxt = min(16, int((lt + 0.5) / 0.45))
        place(f, basket(), 330 + ((nxt * 263) % 420), 1180)
        place(f, text_cached(f'{caught}/15', 90, '#ffffff'), W / 2, 660)
        if caught >= 15:
            sk = pop_in(t, T_GAME + 6.3, 0.3)
            place(f, pill('10% OFF UNLOCKED!', 74, '#ffffff', '#ff4fa3'), W / 2, 960, sk, sk, -6)
            confetti_layer(f, t, seed=9, count=45, t0=T_GAME + 6.3)
        return finish(f)

    return 'b2_e4_beat_the_game', D, audio, frame


CLIPS.update({'e1': clip_quiz, 'e2': clip_this_or_that, 'e3': clip_collection, 'e4': clip_challenge})

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(CLIPS)
    for nm in names:
        name, D, audio, frame = CLIPS[nm]()
        if '--still' in sys.argv:
            ts = [0.3, 1.5, 3.0, 4.6, 7.8, 10.5, 12.2, D - 1.2]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, x in enumerate(ts):
                sheet.paste(frame(x).convert('RGB').resize((270, 480)), (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1))
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
