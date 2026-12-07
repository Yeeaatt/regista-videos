import sys, os, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts/opentype/inter/"
def F(sz, w="Black"):
    return ImageFont.truetype(FD + f"InterDisplay-{w}.otf", sz)

GREEN_D = (6, 38, 24)
GREEN_L = (12, 66, 40)
LINE = (255, 255, 255, 38)
YEL = (255, 204, 0)
WHITE = (255, 255, 255)
GREY = (190, 205, 195)
BLUE = (70, 140, 255)
SKY = (120, 200, 255)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, d): return clamp((t - a) / d)

# ---------- background (pre-rendered) ----------
def make_bg():
    bg = Image.new("RGB", (W, H), GREEN_D)
    d = ImageDraw.Draw(bg)
    # mowing stripes
    sh = 160
    for i in range(0, H // sh + 1):
        if i % 2 == 0:
            d.rectangle([0, i * sh, W, (i + 1) * sh], fill=(8, 46, 29))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    o = ImageDraw.Draw(ov)
    o.line([0, H // 2, W, H // 2], fill=LINE, width=6)
    o.ellipse([W / 2 - 260, H / 2 - 260, W / 2 + 260, H / 2 + 260], outline=LINE, width=6)
    o.ellipse([W / 2 - 14, H / 2 - 14, W / 2 + 14, H / 2 + 14], fill=LINE)
    o.rectangle([W / 2 - 330, -10, W / 2 + 330, 300], outline=LINE, width=6)
    o.rectangle([W / 2 - 330, H - 300, W / 2 + 330, H + 10], outline=LINE, width=6)
    bg = Image.alpha_composite(bg.convert("RGBA"), ov)
    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    for r in range(0, 60):
        a = int(r * 2.6)
        vd.rectangle([r * 9, r * 16, W - r * 9, H - r * 16], outline=None, fill=None)
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for i in range(40):
        a = int(170 * (1 - i / 40) ** 2)
        sd.rectangle([i * 6, i * 10, W - i * 6, H - i * 10], outline=(0, 0, 0, a), width=6)
    bg = Image.alpha_composite(bg, shade)
    return bg

BG = make_bg()

# ---------- text helpers ----------
def text_layer(img, txt, font, cx, cy, fill, alpha=1.0, scale=1.0, anchor="mm", shadow=True):
    if alpha <= 0.001: return
    l, t_, r, b = font.getbbox(txt, anchor=anchor)
    pad = 40
    w, h = r - l + pad * 2, b - t_ + pad * 2
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ox, oy = pad - l, pad - t_
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((ox, oy + 8), txt, font=font, fill=(0, 0, 0, 150), anchor=anchor)
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        lay = Image.alpha_composite(lay, sh); ld = ImageDraw.Draw(lay)
    ld.text((ox, oy), txt, font=font, fill=fill, anchor=anchor)
    if scale != 1.0:
        lay = lay.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if alpha < 1:
        a = lay.getchannel("A").point(lambda v: int(v * alpha)); lay.putalpha(a)
    # position: anchor point (ox,oy) maps to (cx,cy)
    px = int(cx - ox * scale); py = int(cy - oy * scale)
    img.alpha_composite(lay, (px, py)) if 0 <= px and 0 <= py and px + lay.width <= W and py + lay.height <= H else paste_clip(img, lay, px, py)

def paste_clip(img, lay, px, py):
    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tmp.paste(lay, (px, py), lay)
    img.alpha_composite(tmp)

def rrect(img, box, r, fill):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill)
    img.alpha_composite(lay)

def pill(img, txt, font, cx, cy, bg, fg, alpha=1.0, padx=34, pady=18):
    if alpha <= 0: return
    l, t_, r, b = font.getbbox(txt, anchor="mm")
    box = [cx + l - padx, cy + t_ - pady, cx + r + padx, cy + b + pady]
    rrect(img, box, (b - t_) // 2 + pady, bg[:3] + (int(255 * alpha),))
    text_layer(img, txt, font, cx, cy, fg, alpha=alpha, shadow=False)

def brand(img, alpha=1.0):
    text_layer(img, "FUTBOL REKORLARI", F(34, "ExtraBold"), W / 2, 120, (255, 255, 255, 200), alpha=alpha * 0.9, shadow=False)

def progress_bar(img, gt, total):
    rrect(img, [80, H - 90, W - 80, H - 78], 6, (255, 255, 255, 50))
    x = 80 + (W - 160) * clamp(gt / total)
    if x > 92: rrect(img, [80, H - 90, x, H - 78], 6, YEL + (255,))

# ---------- scenes ----------
TOTAL = 36.0

def s1(t):  # hook 0-4.5
    img = BG.copy()
    brand(img, ease(prog(t, 0, .4)))
    p = back(prog(t, 0.0, .55))
    text_layer(img, "68 YILDIR", F(130), W / 2, 640, WHITE, alpha=ease(prog(t, 0, .35)), scale=0.6 + 0.4 * p)
    p2 = back(prog(t, 0.35, .55))
    text_layer(img, "KIRILAMAYAN", F(118), W / 2, 790, YEL, alpha=ease(prog(t, .35, .35)), scale=0.6 + 0.4 * p2)
    p3 = back(prog(t, 0.7, .55))
    text_layer(img, "REKOR", F(250), W / 2, 990, WHITE, alpha=ease(prog(t, .7, .35)), scale=0.5 + 0.5 * p3)
    a4 = ease(prog(t, 2.75, .5))
    text_layer(img, "Messi de Mbappé de denedi.", F(54, "Bold"), W / 2, 1230 + 30 * (1 - a4), GREY, alpha=a4)
    a5 = ease(prog(t, 4.95, .4))
    text_layer(img, "Olmadı.", F(84, "Black"), W / 2, 1340 + 30 * (1 - a5), WHITE, alpha=a5)
    # exit flash
    fo = prog(t, 5.35, .25)
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img

def s2(t):  # who 0-6
    img = BG.copy()
    brand(img)
    fi = 1 - prog(t, 0, .25)
    pill(img, "1958 DÜNYA KUPASI · İSVEÇ", F(44, "ExtraBold"), W / 2, 520, YEL, (10, 30, 20), alpha=ease(prog(t, .1, .4)))
    p = back(prog(t, 1.0, .6))
    text_layer(img, "JUST", F(150), W / 2, 760, WHITE, alpha=ease(prog(t, 1.0, .3)), scale=.7 + .3 * p)
    p = back(prog(t, 1.2, .6))
    text_layer(img, "FONTAINE", F(170), W / 2, 930, WHITE, alpha=ease(prog(t, 1.2, .3)), scale=.7 + .3 * p)
    a = ease(prog(t, 3.3, .4))
    text_layer(img, "Fransa", F(64, "Bold"), W / 2, 1080, SKY, alpha=a)
    # stat cards
    cards = [("6", "MAÇ"), ("13", "GOL"), ("2+", "MAÇ BAŞI GOL")]
    for i, (n, lab) in enumerate(cards):
        st = [5.6, 6.5, 7.0][i]
        a = ease(prog(t, st, .4)); dy = 60 * (1 - back(prog(t, st, .5)))
        cx = 210 + i * 330
        if a > 0:
            rrect(img, [cx - 145, 1250 + dy, cx + 145, 1530 + dy], 32, (0, 0, 0, int(110 * a)))
            text_layer(img, n, F(130), cx, 1360 + dy, YEL if n == "13" else WHITE, alpha=a, shadow=False)
            text_layer(img, lab, F(30 if len(lab) > 6 else 40, "ExtraBold"), cx, 1470 + dy, GREY, alpha=a, shadow=False)
    if fi > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fi))))
    fo = prog(t, 7.45, .25)
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img

ROWST = [.4, 1.5, 2.9, 4.0, 5.4, 6.6]
BD = [.15, .15, .15, .15, .15, 1.7]
GOALS = [("Paraguay", 3), ("Yugoslavya", 2), ("İskoçya", 1), ("Kuzey İrlanda", 2), ("Brezilya", 1), ("Batı Almanya", 4)]

def ball(img, cx, cy, r, alpha=1.0):
    lay = Image.new("RGBA", (int(r * 2 + 4), int(r * 2 + 4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = r + 2
    d.ellipse([2, 2, 2 + 2 * r, 2 + 2 * r], fill=(255, 255, 255, 255))
    pr = r * 0.38
    pts = [(c + pr * math.cos(math.radians(-90 + 72 * k)), c + pr * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    d.polygon(pts, fill=(20, 20, 20, 255))
    for k in range(5):
        ang = math.radians(-90 + 72 * k)
        x0, y0 = c + pr * math.cos(ang), c + pr * math.sin(ang)
        x1, y1 = c + r * 0.95 * math.cos(ang), c + r * 0.95 * math.sin(ang)
        d.line([x0, y0, x1, y1], fill=(20, 20, 20, 255), width=max(2, int(r * .08)))
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay, (int(cx - c), int(cy - c)))

def s3(t):  # goal breakdown 0-10
    img = BG.copy()
    brand(img)
    fi = 1 - prog(t, 0, .25)
    text_layer(img, "13 GOLÜN DÖKÜMÜ", F(76), W / 2, 330, WHITE, alpha=ease(prog(t, .1, .4)))
    # rows
    count = 0.0
    top = 470; rowh = 160
    per = 1.05
    for i, (team, g) in enumerate(GOALS):
        st = ROWST[i]
        a = ease(prog(t, st, .35))
        y = top + i * rowh
        if a <= 0: continue
        dx = -80 * (1 - ease(prog(t, st, .4)))
        rrect(img, [70 + dx, y - 62, W - 70 + dx, y + 62], 28, (0, 0, 0, int(95 * a)))
        text_layer(img, team, F(54, "ExtraBold"), 120 + dx, y, WHITE, alpha=a, anchor="lm", shadow=False)
        for k in range(g):
            bt = st + BD[i] + k * .15
            bp = back(prog(t, bt, .3))
            if bp > 0:
                ball(img, 640 + dx + k * 92, y, 36 * bp, alpha=clamp(bp))
                count += clamp((t - bt) / .15)
        if i == 5 and g == 4:
            ha = ease(prog(t, st + .25, .4))
            if ha > 0:
                pill(img, "3. LİK MAÇI", F(28, "ExtraBold"), W - 200, y - 80, YEL, (10, 30, 20), alpha=ha, padx=18, pady=10)
    n = min(13, int(round(sum(min(1, max(0, (t - (ROWST[i] + BD[i] + k * .15)) / .1)) for i, (_, g) in enumerate(GOALS) for k in range(g)))))
    # counter
    pop = 1.0
    text_layer(img, f"{n}", F(260), W / 2, 1480, YEL if n == 13 else WHITE, alpha=ease(prog(t, .5, .4)), scale=pop)
    text_layer(img, "GOL", F(60, "ExtraBold"), W / 2, 1625, GREY, alpha=ease(prog(t, .5, .4)))
    if fi > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fi))))
    fo = prog(t, 9.45, .25)
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img

BARS = [("Fontaine", "1958", 13, YEL), ("Mbappé", "2026", 10, BLUE), ("Messi", "2026", 8, SKY)]

def s4(t):  # 2026 comparison 0-9
    img = BG.copy()
    brand(img)
    fi = 1 - prog(t, 0, .25)
    pill(img, "2026: 48 TAKIM, DAHA ÇOK MAÇ", F(42, "ExtraBold"), W / 2, 330, WHITE, (10, 30, 20), alpha=ease(prog(t, .1, .4)))
    text_layer(img, "Yine de yetmedi.", F(80), W / 2, 470, WHITE, alpha=ease(prog(t, 3.3, .4)))
    base = 1400; maxh = 720; bw = 230
    for i, (nm, yr, g, col) in enumerate(BARS):
        st = [1.0, 3.6, 5.0][i]
        p = ease(prog(t, st, 1.2))
        cx = 230 + i * 310
        h = maxh * g / 13 * p
        a = ease(prog(t, st, .3))
        if a <= 0: continue
        rrect(img, [cx - bw / 2, base - h, cx + bw / 2, base], 24, col + (255,))
        val = int(round(g * p))
        text_layer(img, str(val), F(110), cx, base - h - 80, WHITE, alpha=a)
        text_layer(img, nm, F(52, "ExtraBold"), cx, base + 70, WHITE, alpha=a, shadow=False)
        text_layer(img, yr, F(40, "Bold"), cx, base + 130, GREY, alpha=a, shadow=False)
    # record line
    la = ease(prog(t, 5.9, .5))
    if la > 0:
        y = base - maxh
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for x in range(70, int(70 + (W - 140) * la), 40):
            ld.line([x, y, x + 22, y], fill=YEL + (230,), width=6)
        img.alpha_composite(lay)
    a = ease(prog(t, 6.6, .4))
    text_layer(img, "Rekor hâlâ ayakta.", F(66), W / 2, 1650, YEL, alpha=a)
    if fi > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fi))))
    fo = prog(t, 7.75, .25)
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img

def s5(t):  # CTA 0-6.5
    img = BG.copy()
    brand(img)
    fi = 1 - prog(t, 0, .25)
    p = back(prog(t, .3, .6))
    text_layer(img, "SENCE", F(120), W / 2, 700, WHITE, alpha=ease(prog(t, .3, .3)), scale=.7 + .3 * p)
    p = back(prog(t, .55, .6))
    text_layer(img, "KİM KIRAR?", F(150), W / 2, 870, YEL, alpha=ease(prog(t, .55, .3)), scale=.7 + .3 * p)
    a = ease(prog(t, 1.3, .5))
    text_layer(img, "Haaland? Mbappé? Başka biri?", F(52, "Bold"), W / 2, 1060, GREY, alpha=a)
    a = ease(prog(t, 1.8, .4))
    bob = 12 * math.sin(t * 5)
    pill(img, "YORUMLARA YAZ", F(60, "Black"), W / 2, 1300 + bob * a, YEL, (10, 30, 20), alpha=a, padx=50, pady=28)
    a = ease(prog(t, 2.65, .4))
    text_layer(img, "Daha fazla rekor için takip et", F(44, "Bold"), W / 2, 1480, WHITE, alpha=a)
    fo = prog(t, 5.6, .4)
    if fi > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fi))))
    if fo > 0: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fo))))
    return img

SCENES = [(s1, 5.6), (s2, 7.7), (s3, 9.7), (s4, 8.0), (s5, 6.0)]
OFFS = [sum(d for _, d in SCENES[:i]) for i in range(len(SCENES))]
TOTAL = sum(d for _, d in SCENES)

def frame(i, t):
    fn, _ = SCENES[i]
    img = fn(t)
    progress_bar(img, OFFS[i] + t, TOTAL)
    return img.convert("RGB")

def render_scene(i, out):
    fn, dur = SCENES[i]
    n = int(round(dur * FPS))
    tmp = out.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(frame(i, k / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        i, t = int(sys.argv[2]), float(sys.argv[3])
        frame(i, t).save(sys.argv[4])
    else:
        render_scene(int(sys.argv[2]), sys.argv[3])
