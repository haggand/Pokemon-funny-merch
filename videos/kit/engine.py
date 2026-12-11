"""Song timing, arrangement, karaoke lyrics and the frame -> mp4 pipeline."""
import os, sys, math, subprocess, time
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
import audio as A
from gfx import *


class Song:
    def __init__(self, bpm, chords, lines, transpose=0, style='pop', end_beat=None):
        """chords: list of chord names, one per 2 beats from beat 0.
        lines: list of dict(beat=start, notes=[(syllable, 'E4' or None, beats)], show=True, instr=False)."""
        self.bpm, self.chords, self.transpose, self.style = bpm, chords, transpose, style
        self.spb = 60.0 / bpm
        self.lead_gain = 0.55
        self.lines = []
        self.notes = []  # (t0, t1, midi, syl, line_idx, instr)
        for li, L in enumerate(lines):
            b = L['beat']
            toks = []
            for syl, nm, beats in L['notes']:
                if nm is not None:
                    m = A.n(nm) + transpose
                    self.notes.append((b * self.spb, (b + beats) * self.spb, m, syl, li, L.get('instr', False)))
                    toks.append((syl, b * self.spb, (b + beats) * self.spb))
                b += beats
            self.lines.append(dict(t0=L['beat'] * self.spb, t1=b * self.spb, toks=toks,
                                   show=L.get('show', not L.get('instr', False)), instr=L.get('instr', False), pre=L.get('pre', 0.45)))
        self.end_beat = end_beat or len(chords) * 2
        self.duration = self.end_beat * self.spb

    def beat(self, t):
        return t / self.spb

    def singing(self, t, who=None):
        for (t0, t1, m, syl, li, instr) in self.notes:
            if not instr and t0 <= t < t0 + (t1 - t0) * 0.85:
                return True
        return False

    # ---------------- music ----------------
    def render_music(self, mix, drums=True, drums_from=0, drums_to=None, quiet_bars=()):
        spb, tr = self.spb, self.transpose
        style = self.style
        drums_to = drums_to if drums_to is not None else self.end_beat
        # melody
        for (t0, t1, m, syl, li, instr) in self.notes:
            f = A.mtof(m)
            dur = t1 - t0
            g = self.lead_gain if instr else 0.7
            mix.add(t0, A.lead(f, dur), g, 0.0)
            mix.add(t0, A.glock(f * 2), 0.16 if style != 'lullaby' else 0.22, 0.3)
        # chords + bass
        for i, ch in enumerate(self.chords):
            if ch is None:
                continue
            t = i * 2 * spb
            root = 48 + tr + A.CHORDS[ch][0]
            tones = [60 + tr + x for x in A.CHORDS[ch]]
            if style == 'lullaby':
                mix.add(t, A.pad([A.mtof(x) for x in tones], 2 * spb), 0.10, 0)
                for k, x in enumerate(tones + [tones[0] + 12]):  # gentle arpeggio
                    mix.add(t + k * spb / 2, A.marimba(A.mtof(x + 12), 0.5, 0.6), 0.10, -0.4 + 0.25 * k)
                mix.add(t, A.bass(A.mtof(root - 12), 1.6 * spb), 0.32, 0)
            else:
                # ukulele strum: down on beat, down-up on the and
                for off, up in ((0, False), (spb, False), (1.5 * spb, True)):
                    order = tones[::-1] if up else tones
                    for k, x in enumerate(order):
                        mix.add(t + off + k * 0.012, A.ks_pluck(A.mtof(x), 0.6, 0.7 if not up else 0.4), 0.11, -0.35)
                if style == 'dance':
                    for k in range(4):  # octave bounce bass on 8ths
                        mix.add(t + k * spb / 2, A.bass(A.mtof(root - 12 + (12 if k % 2 else 0)), spb * 0.42), 0.36, 0)
                else:
                    mix.add(t, A.bass(A.mtof(root - 12), spb * 0.9), 0.4, 0)
                    mix.add(t + spb, A.bass(A.mtof(root - 12 + 7), spb * 0.8), 0.32, 0)
        # drums
        if drums:
            for b in range(int(drums_from), int(drums_to)):
                t = b * spb
                if style == 'lullaby':
                    if b % 2 == 0:
                        mix.add(t, A.kick(), 0.35)
                    else:
                        mix.add(t, A.clap(), 0.16, 0.1)
                    mix.add(t + spb / 2, A.shaker(), 0.12, 0.4)
                    mix.add(t, A.shaker(), 0.08, 0.4)
                elif style == 'dance':
                    mix.add(t, A.kick(), 0.6)
                    if b % 2 == 1:
                        mix.add(t, A.clap(), 0.38, 0.05)
                    mix.add(t + spb / 2, A.hat(True), 0.13, 0.3)
                    mix.add(t, A.hat(), 0.08, -0.3)
                else:
                    if b % 2 == 0:
                        mix.add(t, A.kick(), 0.5)
                    else:
                        mix.add(t, A.clap(), 0.3, 0.05)
                        mix.add(t, A.tamb(), 0.12, 0.4)
                    mix.add(t + spb / 2, A.shaker(), 0.12, 0.4)


# ---------------- karaoke lyrics ----------------

def draw_lyrics(frame, song, t, y=1270, maxw=900, hl='#fde047', base='#ffffff', ball=True):
    """Bouncing-ball sing-along line. Returns nothing."""
    cur = None
    for i, L in enumerate(song.lines):
        if not L['show']:
            continue
        nxt = next((M for M in song.lines[i + 1:] if M['show']), None)
        nxt_t0 = nxt['t0'] - nxt['pre'] if nxt else 1e9
        if L['t0'] - L['pre'] <= t < min(nxt_t0, L['t1'] + 0.8):
            cur = L
    if cur is None:
        return
    toks = cur['toks']
    words = []  # (display text, tok index)
    for i, (syl, t0, t1) in enumerate(toks):
        glue = syl.endswith('-')
        words.append((syl.rstrip('-') + ('' if glue else ' '), i))
    full = ''.join(w for w, _ in words).strip()
    size = 100
    rows = [words]
    if font(size).getlength(full) > maxw:
        # split into two rows at the word boundary nearest the middle
        best, bi = 1e9, 1
        acc = 0
        tot = font(size).getlength(full)
        for j, (w, i) in enumerate(words[:-1]):
            acc += font(size).getlength(w)
            if w.endswith(' ') and abs(acc - tot / 2) < best:
                best, bi = abs(acc - tot / 2), j + 1
        rows = [words[:bi], words[bi:]]
        longest = max(''.join(w for w, _ in r).strip() for r in rows)
        size = min(100, fit_size(max((''.join(w for w, _ in r).strip() for r in rows), key=lambda s: font(100).getlength(s)), maxw, 100, 56))
    f = font(size)
    k = ease_out_back((t - (cur['t0'] - cur['pre'])) / 0.3)
    centers, times = [], []
    row_y = []
    for ri, r in enumerate(rows):
        ry = y + (ri - (len(rows) - 1) / 2) * size * 1.42
        rtxt = ''.join(w for w, _ in r).strip()
        x = W / 2 - f.getlength(rtxt) / 2
        ndone = sum(1 for w, i in r if t >= toks[i][1])
        im = row_img(tuple(w for w, _ in r), size, ndone, hl, base)
        place(frame, im, W / 2, ry, k, k)
        for w, i in r:
            centers.append((x + f.getlength(w.strip()) / 2, ry))
            times.append(toks[i][1])
            x += f.getlength(w)

    if ball:
        if t < times[0]:
            bx, by0, hop = centers[0][0] - 120 * (times[0] - t) / max(0.1, cur['pre']), centers[0][1], 0
        else:
            j = max(jj for jj in range(len(times)) if times[jj] <= t)
            if j + 1 < len(times):
                p = min(1, (t - times[j]) / max(0.05, times[j + 1] - times[j]))
                bx = centers[j][0] + (centers[j + 1][0] - centers[j][0]) * p
                by0 = centers[j][1] + (centers[j + 1][1] - centers[j][1]) * p
                hop = math.sin(math.pi * p) * (45 if centers[j + 1][1] == centers[j][1] else 0)
            else:
                bx, by0, hop = centers[j][0], centers[j][1], 0
        r = int(size * 0.24)
        place(frame, disc(r * 2, '#ff4fa3', INK, 5), bx, by0 - size * 0.74 - hop)


import functools
@functools.lru_cache(256)
def row_img(chunks, size, ndone, hl, base):
    f = font(size)
    sw = max(4, size // 9)
    txt = ''.join(chunks).strip()
    tw = f.getlength(txt)
    pad = sw + 14
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (int(tw) + pad * 2, asc + desc + pad * 2 + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    off = max(6, size // 14)
    d.text((pad, pad + off), txt, font=f, fill=INK, stroke_width=sw, stroke_fill=INK)
    d.text((pad, pad), txt, font=f, fill=base, stroke_width=sw, stroke_fill=INK)
    x = pad
    for j, c in enumerate(chunks):
        if j < ndone:
            d.text((x, pad), c.strip(), font=f, fill=hl)
        x += f.getlength(c)
    return im


# ---------------- pipeline ----------------
_FRAME_FN = None


def _work(i):
    im = _FRAME_FN(i / FPS)
    return im.convert('RGB').tobytes()


def render_video(frame_fn, duration, audio_path, out_path, procs=4):
    global _FRAME_FN
    _FRAME_FN = frame_fn
    nframes = int(round(duration * FPS))
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-i', audio_path, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
           '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-shortest',
           '-movflags', '+faststart', out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t = time.time()
    with Pool(procs) as pool:
        for k, buf in enumerate(pool.imap(_work, range(nframes), chunksize=6)):
            p.stdin.write(buf)
            if k % 150 == 0:
                print(f'  frame {k}/{nframes}  {time.time() - t:.0f}s', flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', out_path, f'{time.time() - t:.0f}s')
