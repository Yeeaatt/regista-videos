"""The Regista video engine.

A video = a spec (JSON) with a list of scenes. Each scene has a type, data, and a
duration that comes from the narration (one narration chunk per scene).
Usage:  python3 regista.py render spec.json narration.wav out.mp4
        python3 regista.py still spec.json scene_index t out.png
"""
import sys, os, json, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(sz, w="Black"):
    k = (sz, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FD + f"InterDisplay-{w}.otf", int(sz))
    return _fc[k]

THEMES = {
    "de": dict(bg=(10, 10, 10), stripe=(20, 20, 20), line=(255, 255, 255, 30), accent=(255, 206, 0),
               accent2=(221, 0, 0), text=(255, 255, 255), grey=(190, 190, 190), ink=(10, 10, 10),
               bars=[(255, 206, 0), (221, 0, 0), (170, 170, 170)], brand="THE REGISTA"),
    "en": dict(bg=(11, 27, 51), stripe=(14, 34, 63), line=(255, 255, 255, 30), accent=(184, 242, 58),
               accent2=(70, 180, 255), text=(255, 255, 255), grey=(185, 200, 220), ink=(8, 22, 42),
               bars=[(184, 242, 58), (70, 180, 255), (170, 185, 205)], brand="THE REGISTA"),
}

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

_bg = {}
def background(th):
    key = th["bg"]
    if key in _bg: return _bg[key]
    bg = Image.new("RGB", (W, H), th["bg"])
    d = ImageDraw.Draw(bg)
    for i in range(0, H // 160 + 1):
        if i % 2 == 0: d.rectangle([0, i * 160, W, (i + 1) * 160], fill=th["stripe"])
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    L = th["line"]
    o.line([0, H // 2, W, H // 2], fill=L, width=6)
    o.ellipse([W / 2 - 260, H / 2 - 260, W / 2 + 260, H / 2 + 260], outline=L, width=6)
    o.rectangle([W / 2 - 330, -10, W / 2 + 330, 300], outline=L, width=6)
    o.rectangle([W / 2 - 330, H - 300, W / 2 + 330, H + 10], outline=L, width=6)
    bg = Image.alpha_composite(bg.convert("RGBA"), ov)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for i in range(40):
        a = int(160 * (1 - i / 40) ** 2)
        sd.rectangle([i * 6, i * 10, W - i * 6, H - i * 10], outline=(0, 0, 0, a), width=6)
    bg = Image.alpha_composite(bg, sh)
    _bg[key] = bg
    return bg

def fit_font(txt, size, w, maxw):
    f = F(size, w)
    while size > 20:
        l, t, r, b = f.getbbox(txt)
        if r - l <= maxw: return f
        size -= 4; f = F(size, w)
    return f

def text(img, txt, font, cx, cy, fill, alpha=1.0, scale=1.0, anchor="mm", shadow=True):
    if alpha <= 0.001 or not txt: return
    l, t_, r, b = font.getbbox(txt, anchor=anchor)
    pad = 40; w, h = r - l + pad * 2, b - t_ + pad * 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ox, oy = pad - l, pad - t_
    if shadow:
        s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(s).text((ox, oy + 8), txt, font=font, fill=(0, 0, 0, 150), anchor=anchor)
        lay = Image.alpha_composite(lay, s.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(lay).text((ox, oy), txt, font=font, fill=fill, anchor=anchor)
    if scale != 1.0:
        lay = lay.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    px = int(cx - ox * scale); py = int(cy - oy * scale)
    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0)); tmp.paste(lay, (px, py), lay)
    img.alpha_composite(tmp)

def rrect(img, box, r, fill):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([int(v) for v in box], int(r), fill=fill)
    img.alpha_composite(lay)

def pill(img, txt, font, cx, cy, bg, fg, alpha=1.0, padx=34, pady=18):
    if alpha <= 0: return
    l, t_, r, b = font.getbbox(txt, anchor="mm")
    rrect(img, [cx + l - padx, cy + t_ - pady, cx + r + padx, cy + b + pady], (b - t_) // 2 + pady, tuple(bg[:3]) + (int(255 * alpha),))
    text(img, txt, font, cx, cy, fg, alpha=alpha, shadow=False)

def fade(img, a):
    if a > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * clamp(a)))))

def col(th, c):
    if isinstance(c, (list, tuple)): return tuple(c)
    return th.get(c, th["text"])

# ---------------- scene types ----------------
# every scene: fn(img, t, d, s, th); s = scene data; d = duration

def sc_hook(img, t, d, s, th):
    lines = s["lines"]  # [{text,size,color}]
    y = s.get("y", 640)
    for i, ln in enumerate(lines):
        st = i * s.get("stagger", 0.35)
        p = back(prog(t, st, .55))
        f = fit_font(ln["text"], ln.get("size", 130), ln.get("w", "Black"), 960)
        text(img, ln["text"], f, W / 2, y, col(th, ln.get("color", "text")), alpha=ease(prog(t, st, .3)), scale=.6 + .4 * p)
        y += ln.get("gap", int(f.size * 1.12))
    for j, sub in enumerate(s.get("subs", [])):
        st = max(0.8, d * sub.get("at", .45))
        a = ease(prog(t, st, .4))
        f = fit_font(sub["text"], sub.get("size", 56), sub.get("w", "Bold"), 940)
        text(img, sub["text"], f, W / 2, y + 100 + j * 110 + 30 * (1 - a), col(th, sub.get("color", "grey")), alpha=a)

def sc_title(img, t, d, s, th):
    if s.get("pill"):
        pill(img, s["pill"], F(44, "ExtraBold"), W / 2, 520, th["accent"], th["ink"], alpha=ease(prog(t, .1, .4)))
    y = 760
    for i, nm in enumerate(s["name"]):
        p = back(prog(t, .3 + i * .2, .6))
        f = fit_font(nm, 170 if len(s["name"]) > 1 else 150, "Black", 980)
        text(img, nm, f, W / 2, y, th["text"], alpha=ease(prog(t, .3 + i * .2, .3)), scale=.7 + .3 * p)
        y += int(f.size * 1.0)
    if s.get("sub"):
        text(img, s["sub"], F(64, "Bold"), W / 2, y + 10, th["accent2"], alpha=ease(prog(t, .8, .4)))
    cards = s.get("cards", [])
    n = len(cards)
    for i, (num, lab) in enumerate(cards):
        st = d * .35 + i * min(.5, d * .12)
        a = ease(prog(t, st, .4)); dy = 60 * (1 - back(prog(t, st, .5)))
        cw = 290; gap = 40; x0 = W / 2 - (n * cw + (n - 1) * gap) / 2
        cx = x0 + i * (cw + gap) + cw / 2
        if a > 0:
            rrect(img, [cx - cw / 2, 1250 + dy, cx + cw / 2, 1530 + dy], 32, (0, 0, 0, int(120 * a)))
            text(img, num, fit_font(num, 130, "Black", cw - 30), cx, 1360 + dy, th["accent"] if i == s.get("hi", 1) else th["text"], alpha=a, shadow=False)
            text(img, lab, fit_font(lab, 40, "ExtraBold", cw - 30), cx, 1470 + dy, th["grey"], alpha=a, shadow=False)

def sc_rows(img, t, d, s, th):
    """label + horizontal bar with number, revealed one by one; running total at bottom."""
    text(img, s["title"], fit_font(s["title"], 76, "Black", 980), W / 2, 330, th["text"], alpha=ease(prog(t, .1, .4)))
    rows = s["rows"]; mx = max(v for _, v in rows)
    n = len(rows); rowh = min(170, 900 // n); top = 520
    span = max(.5, (d - 1.2) / n)
    total = 0
    for i, (lab, v) in enumerate(rows):
        st = .4 + i * span
        a = ease(prog(t, st, .35)); p = ease(prog(t, st + .15, .7))
        y = top + i * rowh
        if a <= 0: continue
        rrect(img, [70, y - rowh * .4, W - 70, y + rowh * .4], 26, (0, 0, 0, int(100 * a)))
        text(img, lab, fit_font(lab, 52, "ExtraBold", 300), 110, y, th["text"], alpha=a, anchor="lm", shadow=False)
        bw = 440 * v / mx * p
        if bw > 4: rrect(img, [440, y - 24, 440 + bw, y + 24], 24, th["accent"] + (255,))
        text(img, str(int(round(v * p))), F(64, "Black"), W - 110, y, th["text"], alpha=a, anchor="rm", shadow=False)
        total += v * p
    if s.get("total_label"):
        text(img, str(int(round(total))), F(240, "Black"), W / 2, 1520, th["accent"], alpha=ease(prog(t, .4, .4)))
        text(img, s["total_label"], F(60, "ExtraBold"), W / 2, 1665, th["grey"], alpha=ease(prog(t, .4, .4)))

def sc_compare(img, t, d, s, th):
    if s.get("pill"): pill(img, s["pill"], F(42, "ExtraBold"), W / 2, 330, th["text"], th["ink"], alpha=ease(prog(t, .1, .4)))
    if s.get("head"): text(img, s["head"], fit_font(s["head"], 80, "Black", 980), W / 2, 470, th["text"], alpha=ease(prog(t, .4, .4)))
    bars = s["bars"]; mx = max(b[2] for b in bars); n = len(bars)
    base, maxh, bw = 1400, 720, 230
    span = max(.4, (d * .7) / n)
    for i, (nm, sub, v) in enumerate(bars):
        st = .6 + i * span
        p = ease(prog(t, st, 1.0)); a = ease(prog(t, st, .3))
        cx = W / 2 + (i - (n - 1) / 2) * 310
        h = maxh * v / mx * p
        if a <= 0: continue
        c = th["bars"][i % 3]
        rrect(img, [cx - bw / 2, base - h, cx + bw / 2, base], 24, c + (255,))
        text(img, str(int(round(v * p))), F(110, "Black"), cx, base - h - 80, th["text"], alpha=a)
        text(img, nm, fit_font(nm, 52, "ExtraBold", 300), cx, base + 70, th["text"], alpha=a, shadow=False)
        if sub: text(img, sub, F(40, "Bold"), cx, base + 130, th["grey"], alpha=a, shadow=False)
    if s.get("foot"):
        text(img, s["foot"], fit_font(s["foot"], 64, "Black", 980), W / 2, 1660, th["accent"], alpha=ease(prog(t, d * .8, .4)))

def sc_ranking(img, t, d, s, th):
    """items listed best-first; revealed from last to first, evenly over the scene."""
    text(img, s["title"], fit_font(s["title"], 70, "Black", 980), W / 2, 330, th["text"], alpha=ease(prog(t, .1, .4)))
    items = s["items"]  # [rank, name, sub, value]
    n = len(items); span = max(.5, (d - .6) / n)
    for k, (r, nm, sub, v) in enumerate(reversed(items)):
        i = n - 1 - k
        st = .3 + k * span
        a = ease(prog(t, st, .35)); dx = -80 * (1 - ease(prog(t, st, .4)))
        if a <= 0: continue
        y = 520 + i * 200
        gold = i == 0
        rrect(img, [70 + dx, y - 80, W - 70 + dx, y + 80], 30, (0, 0, 0, int((150 if gold else 100) * a)))
        text(img, str(r), F(90, "Black"), 150 + dx, y, th["accent"] if gold else th["grey"], alpha=a, shadow=False)
        text(img, nm, fit_font(nm, 56, "ExtraBold", 560), 230 + dx, y - (18 if sub else 0), th["text"], alpha=a, anchor="lm", shadow=False)
        if sub: text(img, sub, F(34, "Bold"), 230 + dx, y + 38, th["grey"], alpha=a, anchor="lm", shadow=False)
        text(img, str(v), F(96, "Black"), W - 130 + dx, y, th["accent"] if gold else th["text"], alpha=a, anchor="rm", shadow=False)
    if s.get("foot"):
        text(img, s["foot"], fit_font(s["foot"], 60, "Black", 980), W / 2, 1600, th["accent"], alpha=ease(prog(t, d - .9, .4)))

def sc_clues(img, t, d, s, th):
    clues = s["clues"]; n = len(clues)
    span = (d - 1.6) / n
    shown = sum(1 for i in range(n) if t >= .2 + i * span)
    text(img, s.get("head", "") .replace("{n}", str(max(1, shown))), F(50, "ExtraBold"), W / 2, 330, th["grey"], alpha=ease(prog(t, .1, .3)))
    for i, c in enumerate(clues):
        st = .2 + i * span
        a = ease(prog(t, st, .35)); dy = 40 * (1 - ease(prog(t, st, .4)))
        if a <= 0: continue
        y = 500 + i * 190 + dy
        rrect(img, [70, y - 70, W - 70, y + 70], 30, (0, 0, 0, int(110 * a)))
        pill(img, str(i + 1), F(40, "Black"), 150, y, th["accent"], th["ink"], alpha=a, padx=18, pady=10)
        text(img, c, fit_font(c, 46, "ExtraBold", 760), 210, y, th["text"], alpha=a, anchor="lm", shadow=False)
    # countdown in last ~1.5 s
    tc = t - (d - 1.5)
    if tc > 0:
        k = 3 - int(tc / .5)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
        frac = (tc % .5) / .5
        dd.arc([W / 2 - 110, 1300, W / 2 + 110, 1520], -90, -90 + 360 * (1 - frac), fill=th["accent"] + (255,), width=18)
        img.alpha_composite(lay)
        text(img, str(max(1, k)), F(130, "Black"), W / 2, 1410, th["text"])

def sc_reveal(img, t, d, s, th):
    fl = 1 - prog(t, 0, .35)
    p = back(prog(t, .05, .6))
    y = 760
    for i, nm in enumerate(s["name"]):
        f = fit_font(nm, 170, "Black", 980)
        text(img, nm, f, W / 2, y, th["accent"] if i == len(s["name"]) - 1 else th["text"], alpha=ease(prog(t, .05 + i * .15, .3)), scale=.6 + .4 * p)
        y += int(f.size * 1.0)
    if s.get("sub"): text(img, s["sub"], fit_font(s["sub"], 60, "Bold", 960), W / 2, y + 30, th["grey"], alpha=ease(prog(t, .6, .4)))
    for j, ln in enumerate(s.get("facts", [])):
        a = ease(prog(t, 1.0 + j * .35, .4))
        rrect(img, [120, 1230 + j * 140 - 50, W - 120, 1230 + j * 140 + 50], 26, (0, 0, 0, int(100 * a)))
        text(img, ln, fit_font(ln, 44, "ExtraBold", 800), W / 2, 1230 + j * 140, th["text"], alpha=a, shadow=False)
    if fl > 0: img.alpha_composite(Image.new("RGBA", (W, H), th["accent"] + (int(120 * fl),)))

def sc_bignum(img, t, d, s, th):
    frac = s.get("ring", 1.0)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    p = ease(prog(t, .1, 1.0))
    dd.ellipse([W / 2 - 300, 420, W / 2 + 300, 1020], outline=(255, 255, 255, 50), width=22)
    if p > 0: dd.arc([W / 2 - 300, 420, W / 2 + 300, 1020], -90, -90 + 360 * frac * p, fill=th["accent"] + (255,), width=22)
    img.alpha_composite(lay)
    num = s["num"]
    shown = num
    if num.isdigit(): shown = str(int(round(int(num) * p)))
    text(img, shown, fit_font(num, 280, "Black", 520), W / 2, 690, th["accent"], shadow=False)
    text(img, s["unit"], fit_font(s["unit"], 70, "ExtraBold", 520), W / 2, 860, th["text"], shadow=False)
    for j, ln in enumerate(s.get("lines", [])):
        a = ease(prog(t, d * .25 + j * .4, .4))
        f = fit_font(ln["text"], ln.get("size", 60), ln.get("w", "Black"), 960)
        text(img, ln["text"], f, W / 2, 1140 + j * 95 + 20 * (1 - a), col(th, ln.get("color", "text")), alpha=a)

def sc_timeline(img, t, d, s, th):
    if s.get("head"): text(img, s["head"], fit_font(s["head"], 70, "Black", 980), W / 2, 330, th["text"], alpha=ease(prog(t, .1, .3)))
    ev = s["events"]  # [minute, text, score_after or None, colorkey]
    n = len(ev); span = (d - .8) / n
    score = s.get("start", "0 : 0")
    for i, e in enumerate(ev):
        if t >= .4 + i * span and e[2]: score = e[2]
    rrect(img, [90, 450, W - 90, 760], 40, (0, 0, 0, 150))
    text(img, s["teams"][0], F(66, "ExtraBold"), 250, 540, th["text"], shadow=False)
    text(img, s["teams"][1], F(66, "ExtraBold"), W - 250, 540, th["text"], shadow=False)
    text(img, score, F(170, "Black"), W / 2, 625, th["accent"], shadow=False)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([180, 900, 180, 900 + (n - 1) * 200], fill=(255, 255, 255, 90), width=6)
    img.alpha_composite(lay)
    for i, (m, txt, sc, ck) in enumerate(ev):
        st = .4 + i * span
        a = ease(prog(t, st, .35))
        if a <= 0: continue
        y = 900 + i * 200
        c = col(th, ck)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([160, y - 20, 200, y + 20], fill=c + (int(255 * a),))
        img.alpha_composite(lay)
        text(img, m, F(60, "Black"), 250, y - 12, c, alpha=a, anchor="lm", shadow=False)
        text(img, txt, fit_font(txt, 44, "Bold", 760), 250, y + 52, th["text"], alpha=a, anchor="lm", shadow=False)

def sc_cta(img, t, d, s, th):
    y = 700
    for i, ln in enumerate(s["lines"]):
        p = back(prog(t, .2 + i * .25, .6))
        f = fit_font(ln, 150 if i else 120, "Black", 980)
        text(img, ln, f, W / 2, y, th["accent"] if i == len(s["lines"]) - 1 else th["text"], alpha=ease(prog(t, .2 + i * .25, .3)), scale=.7 + .3 * p)
        y += int(f.size * 1.15)
    if s.get("sub"): text(img, s["sub"], fit_font(s["sub"], 52, "Bold", 960), W / 2, y + 40, th["grey"], alpha=ease(prog(t, 1.0, .5)))
    a = ease(prog(t, 1.5, .4)); bob = 12 * math.sin(t * 5)
    pill(img, s["button"], fit_font(s["button"], 58, "Black", 860), W / 2, y + 260 + bob * a, th["accent"], th["ink"], alpha=a, padx=50, pady=28)
    if s.get("follow"): text(img, s["follow"], F(44, "Bold"), W / 2, y + 430, th["text"], alpha=ease(prog(t, 2.2, .4)))

SCENES = dict(hook=sc_hook, title=sc_title, rows=sc_rows, compare=sc_compare, ranking=sc_ranking,
              clues=sc_clues, reveal=sc_reveal, bignum=sc_bignum, timeline=sc_timeline, cta=sc_cta)

def frame(spec, durs, i, t, total, offs):
    th = THEMES[spec["lang"]]
    img = background(th).copy()
    text(img, th["brand"], F(36, "ExtraBold"), W / 2, 120, th["text"] + (210,), shadow=False)
    sc = spec["scenes"][i]; d = durs[i]
    SCENES[sc["type"]](img, t, d, sc, th)
    fade(img, 1 - prog(t, 0, .2))
    fade(img, prog(t, d - .2, .2) if i < len(durs) - 1 else prog(t, d - .5, .5))
    rrect(img, [80, H - 90, W - 80, H - 78], 6, (255, 255, 255, 50))
    x = 80 + (W - 160) * clamp((offs[i] + t) / total)
    if x > 92: rrect(img, [80, H - 90, x, H - 78], 6, th["accent"] + (255,))
    return img.convert("RGB")

def render_scene(spec, durs, i, out):
    total = sum(durs); offs = [sum(durs[:k]) for k in range(len(durs))]
    n = int(round(durs[i] * FPS)); tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for k in range(n): p.stdin.write(frame(spec, durs, i, k / FPS, total, offs).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)

# ---------------- audio ----------------
def music(T, seed, out):
    rng = np.random.default_rng(seed); SR = 44100; bpm = 118 + (seed % 5) * 2; beat = 60 / bpm
    n = int(SR * T); t = np.arange(n) / SR; o = np.zeros(n)
    def add(sig, st):
        i = int(st * SR); j = min(n, i + len(sig))
        if i < n: o[i:j] += sig[:j - i]
    def kick():
        tt = np.arange(int(SR * .35)) / SR; f = 50 + 90 * np.exp(-tt * 30)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) * .9
    def hat():
        tt = np.arange(int(SR * .06)) / SR; x = np.diff(rng.standard_normal(len(tt)), prepend=0)
        return x * np.exp(-tt * 70) * .1
    def clap():
        tt = np.arange(int(SR * .2)) / SR; return rng.standard_normal(len(tt)) * np.exp(-tt * 25) * .2
    def bass(fr, d):
        tt = np.arange(int(SR * d)) / SR
        return (np.sign(np.sin(2 * np.pi * fr * tt)) * .5 + np.sin(2 * np.pi * fr * tt) * .5) * np.minimum(1, tt * 80) * np.exp(-tt * 3) * .2
    def pad(fs, d):
        tt = np.arange(int(SR * d)) / SR
        s = sum(np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.001 * tt) for f in fs)
        return s * np.minimum(1, tt / .3) * np.minimum(1, (d - tt) / .3) * .035
    progs = [[(55, [220, 261.6, 329.6]), (43.65, [174.6, 220, 261.6]), (65.4, [196, 261.6, 329.6]), (49, [196, 246.9, 293.7])],
             [(41.2, [164.8, 196, 246.9]), (49, [196, 246.9, 293.7]), (55, [220, 261.6, 329.6]), (36.7, [146.8, 185, 220])]]
    pr = progs[seed % 2]; bar = 4 * beat
    for b in range(int(T / bar) + 1):
        root, ch = pr[b % 4]; s = b * bar
        add(pad(ch, bar), s)
        for k in range(8): add(bass(root, beat / 2), s + k * beat / 2)
        for k in range(4):
            add(kick(), s + k * beat)
            if k % 2: add(clap(), s + k * beat)
        for k in range(8): add(hat(), s + k * beat / 2 + beat / 4)
    o *= np.minimum(1, t / .3) * np.minimum(1, (T - t) / 1.2)
    o = np.tanh(o * 1.2); o /= np.max(np.abs(o)) * 1.12
    data = (np.stack([o, o], 1) * 32767).astype(np.int16)
    w = wave.open(out, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes()); w.close()

def render(spec, narration, scene_starts, out, workdir):
    """narration: wav of this video's voice; scene_starts: start time (s) of each scene's speech."""
    os.makedirs(workdir, exist_ok=True)
    nd = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", narration]))
    lead = 0.35
    bounds = [0.0] + [s + lead - 0.15 for s in scene_starts[1:]] + [nd + lead + 1.6]
    durs = [round(bounds[k + 1] - bounds[k], 3) for k in range(len(spec["scenes"]))]
    parts = []
    for i in range(len(durs)):
        p = os.path.join(workdir, f"s{i}.mp4"); render_scene(spec, durs, i, p); parts.append(p)
    lst = os.path.join(workdir, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    silent = os.path.join(workdir, "silent.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent])
    T = sum(durs); mus = os.path.join(workdir, "music.wav"); music(T, spec.get("seed", 1), mus)
    ms = int(lead * 1000)
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", mus, "-i", narration, "-filter_complex",
                           f"[2:a]adelay={ms}|{ms},aresample=44100,volume=1.5[v];[1:a]volume=0.20[m];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
    return durs
