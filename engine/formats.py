import sys
sys.argv = [sys.argv[0], "noop"]
from render import *

BRAND = "FUSSBALL-REKORDE"
DARK = (10, 30, 20)
RED = (255, 90, 90)

def base(tag):
    img = BG.copy()
    text_layer(img, BRAND, F(34, "ExtraBold"), W / 2, 120, (255, 255, 255, 200), shadow=False)
    pill(img, tag, F(30, "ExtraBold"), W / 2, 200, (255, 255, 255), DARK, padx=24, pady=12)
    return img

def card(img, box, a=110):
    rrect(img, box, 30, (0, 0, 0, a))

# ---------- Format A: TOP 5 countdown ----------
TOP = [("1", "Mbappé", "FRA", 22), ("2", "Messi", "ARG", 21), ("3", "Klose", "GER", 16), ("4", "Ronaldo", "BRA", 15), ("5", "G. Müller / Kane", "GER / ENG", 14)]
def A1():
    img = base("FORMAT: TOP 5")
    text_layer(img, "DIE 5 BESTEN", F(120), W / 2, 700, WHITE)
    text_layer(img, "WM-TORJÄGER", F(130), W / 2, 850, YEL)
    text_layer(img, "aller Zeiten", F(70, "Bold"), W / 2, 980, GREY)
    text_layer(img, "Platz 1 hat erst 22 Spiele gemacht.", F(46, "Bold"), W / 2, 1200, WHITE)
    return img
def A2():
    img = base("FORMAT: TOP 5")
    text_layer(img, "WM-TORE GESAMT", F(70), W / 2, 330, WHITE)
    for i, (r, n, c, g) in enumerate(reversed(TOP)):
        y = 520 + i * 200
        gold = r == "1"
        card(img, [70, y - 80, W - 70, y + 80], 140 if gold else 95)
        text_layer(img, r, F(90), 150, y, YEL if gold else GREY, shadow=False)
        text_layer(img, n, F(56, "ExtraBold"), 230, y - 18, WHITE, anchor="lm", shadow=False)
        text_layer(img, c, F(34, "Bold"), 230, y + 38, GREY, anchor="lm", shadow=False)
        text_layer(img, str(g), F(96), W - 140, y, YEL if gold else WHITE, anchor="rm", shadow=False)
    text_layer(img, "Wer knackt Mbappé?", F(60), W / 2, 1600, YEL)
    return img

# ---------- Format B: WER BIN ICH? ----------
CLUES = ["Ich habe 4 WM-Turniere gespielt.", "Ich bin in Polen geboren.", "Mein Jubel: ein Salto.", "2014 wurde ich Weltmeister."]
def B1():
    img = base("FORMAT: QUIZ")
    text_layer(img, "WER", F(200), W / 2, 620, WHITE)
    text_layer(img, "BIN ICH?", F(170), W / 2, 820, YEL)
    # silhouette placeholder
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([W/2-110, 1000, W/2+110, 1220], fill=(0, 0, 0, 170))
    d.rounded_rectangle([W/2-220, 1230, W/2+220, 1520], 120, fill=(0, 0, 0, 170))
    img.alpha_composite(lay)
    text_layer(img, "?", F(200), W / 2, 1110, YEL, shadow=False)
    text_layer(img, "4 Hinweise. Errätst du's vorher?", F(46, "Bold"), W / 2, 1640, WHITE)
    return img
def B2():
    img = base("FORMAT: QUIZ")
    text_layer(img, "HINWEIS 4 / 4", F(50, "ExtraBold"), W / 2, 330, GREY)
    for i, c in enumerate(CLUES):
        y = 500 + i * 190
        card(img, [70, y - 70, W - 70, y + 70])
        pill(img, str(i + 1), F(40, "Black"), 150, y, YEL, DARK, padx=18, pady=10)
        text_layer(img, c, F(44, "ExtraBold"), 210, y, WHITE, anchor="lm", shadow=False)
    # timer
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.arc([W/2-110, 1300, W/2+110, 1520], -90, 180, fill=YEL + (255,), width=18)
    img.alpha_composite(lay)
    text_layer(img, "3", F(130), W / 2, 1410, WHITE)
    text_layer(img, "Schreib's in die Kommentare!", F(50), W / 2, 1640, YEL)
    return img

# ---------- Format C: STORY ----------
def C1():
    img = base("FORMAT: STORY")
    pill(img, "WM-FINALE · BERN · 1954", F(44, "ExtraBold"), W / 2, 480, YEL, DARK)
    text_layer(img, "DAS WUNDER", F(140), W / 2, 680, WHITE)
    text_layer(img, "VON BERN", F(160), W / 2, 840, YEL)
    text_layer(img, "Ungarn hatte Deutschland", F(54, "Bold"), W / 2, 1060, GREY)
    text_layer(img, "kurz vorher 8:3 geschlagen.", F(54, "Bold"), W / 2, 1130, GREY)
    return img
def C2():
    img = base("FORMAT: STORY")
    text_layer(img, "DAS FINALE", F(70), W / 2, 330, WHITE)
    # scoreboard
    card(img, [90, 450, W - 90, 760], 150)
    text_layer(img, "GER", F(70, "ExtraBold"), 250, 540, WHITE, shadow=False)
    text_layer(img, "HUN", F(70, "ExtraBold"), W - 250, 540, WHITE, shadow=False)
    text_layer(img, "3 : 2", F(180), W / 2, 620, YEL, shadow=False)
    # timeline
    events = [("8'", "Ungarn führt 2:0", RED), ("18'", "Deutschland gleicht aus: 2:2", WHITE), ("84'", "Rahn trifft zum 3:2", YEL)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).line([180, 900, 180, 1420], fill=(255, 255, 255, 90), width=6)
    img.alpha_composite(lay)
    for i, (m, t, col) in enumerate(events):
        y = 920 + i * 240
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([160, y - 20, 200, y + 20], fill=col + (255,))
        img.alpha_composite(lay)
        text_layer(img, m, F(64), 250, y - 10, col, anchor="lm", shadow=False)
        text_layer(img, t, F(46, "Bold"), 250, y + 60, WHITE, anchor="lm", shadow=False)
    text_layer(img, "Der erste WM-Titel.", F(64), W / 2, 1640, YEL)
    return img

# ---------- Format D: WUSSTEST DU? ----------
def D1():
    img = base("FORMAT: WUSSTEST DU?")
    text_layer(img, "WUSSTEST", F(150), W / 2, 640, WHITE)
    text_layer(img, "DU?", F(220), W / 2, 830, YEL)
    text_layer(img, "Das schnellste Tor der", F(58, "Bold"), W / 2, 1080, GREY)
    text_layer(img, "WM-Geschichte fiel nach…", F(58, "Bold"), W / 2, 1155, GREY)
    return img
def D2():
    img = base("FORMAT: WUSSTEST DU?")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([W/2-300, 420, W/2+300, 1020], outline=(255, 255, 255, 60), width=22)
    d.arc([W/2-300, 420, W/2+300, 1020], -90, -90 + 360 * 11 / 60, fill=YEL + (255,), width=22)
    img.alpha_composite(lay)
    text_layer(img, "11", F(300), W / 2, 690, YEL, shadow=False)
    text_layer(img, "SEKUNDEN", F(70, "ExtraBold"), W / 2, 860, WHITE, shadow=False)
    text_layer(img, "Hakan Şükür · Türkei", F(64), W / 2, 1140, WHITE)
    text_layer(img, "vs. Südkorea · WM 2002", F(50, "Bold"), W / 2, 1220, GREY)
    text_layer(img, "Seit 24 Jahren ungebrochen.", F(56), W / 2, 1420, YEL)
    return img

frames = [A1(), A2(), B1(), B2(), C1(), C2(), D1(), D2()]
for i, f in enumerate(frames):
    f.convert("RGB").save(f"fmt{i}.png")
th = [f.convert("RGB").resize((360, 640)) for f in frames]
sheet = Image.new("RGB", (360 * 4 + 50, 640 * 2 + 10), (20, 20, 20))
for i, t in enumerate(th):
    pair, half = divmod(i, 2)
    col = pair % 2 * 2 + half; row = pair // 2
    sheet.paste(t, (col * 360 + (pair % 2) * 50, row * 650))
sheet.save("formatlar.png")
