"""Batch 4: more joke-led clips + two trend takes (Wrapped, Elf-on-the-Shelf style) with our own critters."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from variants3 import *  # noqa  (tail, top_text, dizzy, hook_clip, PASTEL, DARK, flash ...)
from PIL import ImageDraw

J = {
    'j1': lambda: hook_clip('b4_j1_family_party', critter_id='rock', line1='me at the family Christmas party', line2='when they ask about my life:',
                            slam_word="IT'S FINE.", slam_color='#ef4444', narr_hook='Me at the family Christmas party when they ask about my life.',
                            critter_line="It's fine. Everything's fine.", items=['rock-tee', 'rock-sweats'], header='fits for surviving the holidays',
                            header_line='Fits for surviving the holidays.', bgc=('#dcfce7', '#fecaca'), **PASTEL),
    'j2': lambda: hook_clip('b4_j2_group_project', critter_id='duck', line1='me reading the', line2='group project instructions:',
                            slam_word='HUH???', slam_color='#ff4fa3', narr_hook='Me reading the group project instructions.',
                            critter_line='Huh?', items=['duck-tee', 'duck-shorts'], header='certified confused',
                            header_line='Certified confused.', bgc=('#fef9c3', '#bae6fd'), **PASTEL),
    'j3': lambda: hook_clip('b4_j3_barista_name', critter_id='toast', line1='when the barista', line2='spells your name right:',
                            slam_word='SHOOK.', slam_color='#fb923c', narr_hook='When the barista spells your name right.',
                            critter_line='They know me!', items=['toast-tee', 'toast-sweats'], header='main character fits',
                            header_line='Main character fits.', bgc=('#ffedd5', '#fde68a'), effect='zap', **PASTEL),
    'j4': lambda: hook_clip('b4_j4_new_year_motivation', critter_id='ghost', line1='my motivation', line2='on January 2nd:',
                            slam_word='GONE.', slam_color='#e9d5ff', narr_hook='My motivation on January second.',
                            critter_line='Boo. Bye.', items=['ghost-hoodie', 'ghost-sweats'], header='goals: stay in',
                            header_line='Goals: stay in.', bgc=('#1e1b4b', '#0f172a'), **DARK),
    'j5': lambda: hook_clip('b4_j5_parallel_park', critter_id='fish', line1='me trying to', line2='parallel park:',
                            slam_word='FLOPPED.', slam_color='#38bdf8', narr_hook='Me trying to parallel park.',
                            critter_line='Nailed it.', items=['fish-hoodie', 'fish-shorts'], header='peak performance (not driving)',
                            header_line='Peak performance. Not driving.', bgc=('#0c4a6e', '#111827'), effect='flop', **DARK),
    'j6': lambda: hook_clip('b4_j6_you_look_tired', critter_id='rock', line1='when someone says', line2='"you look tired":',
                            slam_word='I AM.', slam_color='#ef4444', narr_hook='When someone says, you look tired.',
                            critter_line='I am.', items=['rock-sweats', 'nap-hoodie'], header='dressed for it at least',
                            header_line='Dressed for it, at least.', bgc=('#18181b', '#3f3f46'), **DARK),
}


# ---------------- Critter Wrapped (year-in-review trend) ----------------
WRAP = [('top genre', 'naps', '#a3e635'), ('minutes napped', '525,600', '#f472b6'), ('top song', '"zzz (remix)"', '#38bdf8')]


def clip_wrapped():
    T0, STEP = 1.5, 1.2
    T_SLAM = T0 + STEP * 3
    T_P = T_SLAM + 1.3

    def scene(f, t, song):
        f.paste(vgrad('#3b0764', '#052e16'), (0, 0))
        k = pop_in(t, -0.1, 0.3)
        place(f, text_cached('your 2026', 96, '#ffffff'), W / 2, 330, k, k, -2)
        place(f, text_cached('CRITTER WRAPPED', fit_size('CRITTER WRAPPED', 960, 120, 70), '#a3e635'), W / 2, 460, k, k, 2)
        if t < T0:
            place(f, critter('blorbo', 460, 'closed', 'closed'), W / 2, 1050 + 10 * math.sin(t * 2))
            return f
        if t < T_SLAM:
            i = int((t - T0) / STEP)
            lab, val, col = WRAP[i]
            s = ease_out_back(min(1, (t - T0 - i * STEP) / 0.25))
            d = ImageDraw.Draw(f)
            place(f, disc(760, col), W / 2, 1000, s, s)
            place(f, text_cached(lab, 70, '#ffffff'), W / 2, 820, s, s)
            place(f, text_cached(val, fit_size(val, 700, 150, 70), '#1f1235', '#ffffff'), W / 2, 1000, s, s, -3)
            place(f, critter('blorbo', 200, 'closed', 'closed'), W / 2, 1220, s, s)
            return f
        place(f, critter('blorbo', 420, 'closed', 'open'), W / 2, 980)
        slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached('top 0.01% napper.', fit_size('top 0.01% napper.', 960, 110, 60), '#ffffff'), W / 2, 1320, 0)
        confetti_layer(f, t, seed=8, count=45, t0=T_SLAM)
        flash(f, t, T_SLAM)
        return shake(f, t, T_SLAM, 20)

    def sa(mix):
        mix.add(0.05, A.say('Your twenty twenty six Critter Wrapped.', NARR), 0.9, voice=True)
        lines = ['Top genre. Naps.', 'Minutes napped. All.', 'Top song. Snoring.']
        for i in range(3):
            mix.add(T0 + i * STEP, A.whoosh(0.3), 0.4)
            mix.add(T0 + i * STEP + 0.1, A.say(lines[i], NARR), 0.85, voice=True)
        mix.add(T_SLAM, A.kick(), 0.9)
        mix.add(T_SLAM + 0.15, A.say("You're in the top point zero one percent of nappers.", CRITTERS['blorbo']['pitch']), 0.85, voice=True)

    return tail('b4_w_critter_wrapped', False, 'blorbo', T_P + 1.2, ['nap-hoodie', 'jan27-nap-tee'], 'gift it to your top napper',
                'Gift it to your top napper.', ('#ede9fe', '#c7d2fe'), ['F', 'C', 'G', 'Am'], 124, scene, sa)


# ---------------- Critter on the Shelf (Elf on the Shelf trend) ----------------
def prop(d, kind):
    if kind == 'fridge':
        d.rounded_rectangle([290, 640, 790, 1440], 30, fill='#f1f5f9', outline='#1f1235', width=8)
        d.line([290, 900, 790, 900], fill='#1f1235', width=8)
        d.rectangle([700, 700, 730, 850], fill='#94a3b8')
    elif kind == 'dryer':
        d.rounded_rectangle([260, 700, 820, 1440], 30, fill='#e2e8f0', outline='#1f1235', width=8)
        d.ellipse([340, 860, 740, 1260], fill='#bae6fd', outline='#1f1235', width=10)
    elif kind == 'cereal':
        d.rectangle([330, 640, 750, 1440], fill='#f59e0b', outline='#1f1235', width=8)
        d.ellipse([420, 760, 660, 1000], fill='#fde047', outline='#1f1235', width=6)
    else:  # tree
        d.polygon([(540, 600), (220, 1380), (860, 1380)], fill='#16a34a', outline='#1f1235')
        d.rectangle([500, 1380, 580, 1460], fill='#78350f')
        for i, (x, y) in enumerate([(470, 900), (620, 1050), (420, 1200), (650, 1260), (540, 780)]):
            d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=['#ef4444', '#fde047', '#38bdf8', '#ff4fa3', '#fde047'][i])


NIGHTS = [('fridge', 'night 1: in the fridge', (540, 760)), ('dryer', 'night 2: in the dryer', (540, 1060)),
          ('cereal', 'night 3: in the cereal', (540, 1150)), ('tree', 'night 4: ate the ornaments', (540, 1180))]


def clip_shelf():
    T0, STEP = 1.5, 0.85
    T_SLAM = T0 + STEP * 4
    T_P = T_SLAM + 1.3

    def scene(f, t, song):
        top_text(f, t, 'our Critter on the Shelf', 'is out of control', '#ef4444')
        if t < T0:
            d = ImageDraw.Draw(f)
            d.rectangle([240, 1100, 840, 1140], fill='#a16207', outline='#1f1235', width=6)
            place(f, critter('duck', 300, 'open', 'closed'), 540, 960 + 6 * math.sin(t * 3))
            return f
        if t < T_SLAM:
            i = int((t - T0) / STEP)
            kind, label, (x, y) = NIGHTS[i]
            d = ImageDraw.Draw(f)
            prop(d, kind)
            s = ease_out_back(min(1, (t - T0 - i * STEP) / 0.2))
            place(f, critter('duck', 230, 'open', 'open' if i == 3 else 'closed'), x, y, s, s, 8 * math.sin(t * 9))
            place(f, pill(label, 54, '#ffffff', '#1f1235'), W / 2, 1600, s, s, -2)
            return f
        place(f, critter('duck', 440, 'open', 'open'), W / 2, 1020, 1, 1, 6 * math.sin(t * 20))
        slam(f, (t - T_SLAM - 0.05) / 0.25, text_cached('NO REGRETS.', 170, '#ef4444'), W / 2, 1400, 0)
        flash(f, t, T_SLAM)
        return shake(f, t, T_SLAM, 24)

    def sa(mix):
        mix.add(0.05, A.say('Our critter on the shelf is out of control.', NARR), 0.9, voice=True)
        lines = ['The fridge.', 'The dryer.', 'The cereal.', 'He ate the ornaments!']
        for i in range(4):
            mix.add(T0 + i * STEP, A.pop(), 0.5)
            mix.add(T0 + i * STEP + 0.05, A.say(lines[i], NARR), 0.8, voice=True)
        mix.add(T_SLAM, A.kick(), 0.9)
        mix.add(T_SLAM + 0.2, A.say('No regrets!', CRITTERS['duck']['pitch']), 0.9, voice=True)

    return tail('b4_s_critter_on_the_shelf', False, 'duck', T_P, ['duck-tee', 'duck-shorts'], 'chaos, but make it a fit',
                'Chaos, but make it a fit.', ('#dcfce7', '#fef9c3'), ['C', 'G', 'Am', 'F'], 122, scene, sa)


J.update({'w': clip_wrapped, 's': clip_shelf})

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = [a for a in sys.argv[2:] if not a.startswith('--')] or list(J)
    for nm in names:
        name, D, audio, frame = J[nm]()
        if '--still' in sys.argv:
            ts = [0.3, 1.3, 1.9, 2.6, 3.4, 4.3, 5.2, 7.0]
            sheet = Image.new('RGB', (270 * 8, 480))
            for i, x in enumerate(ts):
                sheet.paste(frame(x).convert('RGB').resize((270, 480)), (i * 270, 0))
            sheet.save(f'{out}/{name}_sheet.png')
            print(name, round(D, 1))
            continue
        audio(f'{out}/{name}.wav')
        render_video(frame, D, f'{out}/{name}.wav', f'{out}/{name}.mp4')
