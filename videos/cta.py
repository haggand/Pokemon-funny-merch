"""End-of-video call to action: a critter asks viewers to follow / like / send (no shop, no ad)."""
import sys, math, functools
sys.path.insert(0, '/tmp/vid')
from variants4 import *  # noqa  (A, critter, place, text_cached, fit_size, vgrad, pop_in, CRITTERS, W, H)
from PIL import Image, ImageDraw
from kit.engine import render_video

LINE = "Follow for tomorrow's skit! And send this to a friend."

@functools.lru_cache(4)
def bg():
    return vgrad('#1f1235', '#4c1d95')

def pill(text, fill, size=70):
    t = text_cached(text, size, '#ffffff')
    w, h = t.size[0] + 80, t.size[1] + 36
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fill, outline='#ffffff', width=6)
    im.alpha_composite(t, ((w - t.size[0]) // 2, (h - t.size[1]) // 2))
    return im

def make(cid, out, question=None):
    line = (question + " Comment below! And follow, or you'll miss what I do tomorrow!") if question else LINE
    v = A.say(line, CRITTERS[cid]['pitch'], length_scale=0.82)
    if cid == 'ghost':
        v = A.echo(v, 0.11, 0.25)
    vd = len(v) / A.SR
    D = vd + 0.7
    if question:
        qd = len(A.say(question, CRITTERS[cid]['pitch'], length_scale=0.82)) / A.SR
        pills = [('COMMENT', '#f59e0b', qd + 0.3), ('FOLLOW', '#16a34a', qd + 1.3), ('SEND TO A FRIEND', '#2563eb', qd + 3.2)]
        words = question.split(); half = (len(words) + 1) // 2
        l1, l2 = ' '.join(words[:half]), ' '.join(words[half:])
    else:
        pills = [('LIKE', '#ef4444', 0.25), ('FOLLOW', '#16a34a', 0.55), ('SEND TO A FRIEND', '#2563eb', 0.85)]
        l1, l2 = "DON'T MISS", "TOMORROW'S SKIT"
    head1 = text_cached(l1.upper(), fit_size(l1.upper(), 960, 110, 60), '#fde047')
    head2 = text_cached(l2.upper(), fit_size(l2.upper(), 960, 110, 60), '#fde047')
    pims = [pill(p[0], p[1]) for p in pills]
    fomo1 = text_cached("DON'T MISS WHAT", 120, '#fde047')
    fomo2 = text_cached("I DO TOMORROW", 120, '#ffffff')

    def frame(t):
        f = bg().copy()
        if question and t >= pills[1][2]:
            k = pop_in(t, pills[1][2], 0.3)
            place(f, fomo1, W / 2, 300, k, k, -3)
            place(f, fomo2, W / 2, 430, k, k, -3)
        else:
            k = pop_in(t, 0.0, 0.3)
            place(f, head1, W / 2, 300, k, k, -3)
            place(f, head2, W / 2, 430, k, k, -3)
        for (txt, col, t0), im in zip(pills, pims):
            if t >= t0:
                kk = pop_in(t, t0, 0.25)
                place(f, im, W / 2, 600 + pills.index((txt, col, t0)) * 150, kk, kk)
        talk = 0.15 < t < 0.15 + vd and math.sin(t * 22) > -0.2
        dy = -20 * abs(math.sin(t * 9)) if talk else 0
        place(f, critter(cid, 520, 'open', 'open' if talk else 'closed'), W / 2, 1180 + dy, 1, 1, 5 * math.sin(t * 6) if talk else 0)
        return f

    wav = out.replace('.mp4', '.wav')
    mix = A.Mix(D)
    mix.add(0.15, v, 0.95, voice=True)
    for _, _, t0 in pills:
        mix.add(t0, A.pop(), 0.5)
    mix.render(wav)
    render_video(frame, D, wav, out)
    print(out, D)

if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
