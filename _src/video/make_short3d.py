import math, subprocess, sys, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BG = (10, 51, 38); BG2 = (20, 92, 69); GOLD = (214, 178, 101); GOLD_D = (150, 112, 44); IVORY = (246, 240, 225); MUTED = (190, 210, 198); CARD = (17, 74, 56)
FD = "/usr/share/fonts/truetype/google-fonts/"
SERIF = FD + "Lora-Variable.ttf"; SB = FD + "ofl/firasans/FiraSans-Bold.ttf"; SR = FD + "ofl/firasans/FiraSans-SemiBold.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pace
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SEED = sum(map(ord, SPEC.get("product", "x")))
RNG = np.random.default_rng(SEED)

def serif(sz):
    f = ImageFont.truetype(SERIF, sz)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    return f
def sans(sz, b=True): return ImageFont.truetype(SB if b else SR, sz)
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def inout(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x, s=1.70158):
    x = clamp(x); c3 = s + 1; return 1 + c3 * (x - 1) ** 3 + s * (x - 1) ** 2
def prog(t, a, b): return clamp((t - a) / (b - a))

def coeffs(dst, src):
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

FOC = 1500.0
def project(pts, cx, cy):
    return [(cx + FOC * x / (FOC + z), cy + FOC * y / (FOC + z)) for x, y, z in pts]
def rot(p, rx, ry, rz=0.0):
    x, y, z = p
    if rz: x, y = x * math.cos(rz) - y * math.sin(rz), x * math.sin(rz) + y * math.cos(rz)
    y, z = y * math.cos(rx) - z * math.sin(rx), y * math.sin(rx) + z * math.cos(rx)
    x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry)
    return (x, y, z)

def warp(img, cx, cy, rx=0.0, ry=0.0, rz=0.0, z=0.0, scale=1.0, shade=True):
    w, h = img.size; hw, hh = w * scale / 2, h * scale / 2
    corners = [(-hw, -hh, 0), (hw, -hh, 0), (hw, hh, 0), (-hw, hh, 0)]
    pts3 = [rot(p, rx, ry, rz) for p in corners]
    pts3 = [(x, y, zz + z) for x, y, zz in pts3]
    if min(FOC + p[2] for p in pts3) < 50: return None
    q = project(pts3, cx, cy)
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    x0, y0, x1, y1 = int(math.floor(min(xs))), int(math.floor(min(ys))), int(math.ceil(max(xs))), int(math.ceil(max(ys)))
    if x1 - x0 < 2 or y1 - y0 < 2: return None
    dst = [(px - x0, py - y0) for px, py in q]
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    out = img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coeffs(dst, src), Image.BICUBIC)
    if shade:
        n = rot((0, 0, 1), rx, ry, rz); f = 0.55 + 0.45 * abs(n[2])
        if f < 0.999:
            a = out.getchannel("A").point(lambda v: int(v * (1 - f)))
            dark = Image.new("RGBA", out.size, (0, 0, 0, 255)); dark.putalpha(a)
            out = Image.alpha_composite(out, dark)
    return out, x0, y0

def paste(canvas, res, alpha=1.0):
    if not res or alpha <= 0: return
    im, x, y = res
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(im, (x, y)) if x >= 0 and y >= 0 and x + im.width <= W and y + im.height <= H else canvas.paste(im, (x, y), im)

def layer(fn, size):
    L = Image.new("RGBA", size, (0, 0, 0, 0)); fn(ImageDraw.Draw(L)); return L
def text3d(text, font, fill, depth=14, side=GOLD_D, pad=24):
    bb = font.getbbox(text); w, h = bb[2] + depth + pad * 2, bb[3] + depth + pad * 2
    def f(d):
        for i in range(depth, 0, -1):
            k = i / depth; col = tuple(int(c * (0.55 + 0.25 * (1 - k))) for c in side)
            d.text((pad + i, pad + i), text, font=font, fill=col)
        d.text((pad, pad), text, font=font, fill=fill)
    return layer(f, (w, h))
def flat(text, font, fill):
    bb = font.getbbox(text); return layer(lambda d: d.text((0, 0), text, font=font, fill=fill), (bb[2] + 6, bb[3] + 12))
def wrap(text, font, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines
def fit(text, maker, sizes, maxw):
    for s in sizes:
        f = maker(s)
        if f.getbbox(text)[2] <= maxw: return f
    return maker(sizes[-1])

# ---------- background: gradient, moving 3D grid floor, particles, light sweep ----------
def make_base():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W * 0.7) / W) ** 2 + ((yy - H * 0.18) / H) ** 2)
    k = np.clip(1 - d * 1.6, 0, 1)[..., None]
    arr = np.array(BG, float) * (1 - k) + np.array(BG2, float) * k
    vig = np.clip(1 - (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 0.9, 0.55, 1)[..., None]
    return Image.fromarray((arr * vig).clip(0, 255).astype(np.uint8)).convert("RGBA")
BASE = make_base()
HOR = 1330
DOTS = [layer(lambda d, r=r: d.ellipse((0, 0, r * 2, r * 2), fill=(240, 215, 150, 255)), (r * 2, r * 2)).filter(ImageFilter.GaussianBlur(max(1, r // 2))) for r in (2, 3, 5, 8)]
PARTS = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(0.2, 1.0), RNG.uniform(10, 40)) for _ in range(46)]
def background(tg):
    c = BASE.copy()
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    vx = W / 2
    for i in range(-12, 13):
        xb = vx + i * 260
        d.line((vx + (xb - vx) * 0.02, HOR, xb, H), fill=(214, 178, 101, 34), width=2)
    camh, sp = 420.0, 260.0; off = (tg * 220) % sp
    for j in range(1, 40):
        zz = j * sp - off
        if zz <= 30: continue
        y = HOR + camh * 900 / (zz + 120)
        if y > H: continue
        a = int(70 * clamp((y - HOR) / 400))
        d.line((0, y, W, y), fill=(214, 178, 101, a), width=2)
    d.line((0, HOR, W, HOR), fill=(214, 178, 101, 50), width=2)
    c.alpha_composite(g)
    for x, y, z, sp in PARTS:
        yy = (y - tg * sp * z) % H; xx = (x + 18 * math.sin(tg * 0.5 + y)) % W
        dot = DOTS[min(3, int(z * 4))]; a = 0.25 + 0.55 * z
        dd = dot.copy(); dd.putalpha(dd.getchannel("A").point(lambda v: int(v * a)))
        if 0 <= xx < W - 20 and 0 <= yy < H - 20: c.alpha_composite(dd, (int(xx), int(yy)))
    sweep = (tg % 7.0) / 7.0
    if sweep < 0.35:
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(s)
        x = -600 + sweep / 0.35 * (W + 1200)
        sd.polygon([(x, 0), (x + 180, 0), (x - 420, H), (x - 600, H)], fill=(255, 240, 200, 18))
        c.alpha_composite(s.filter(ImageFilter.GaussianBlur(40)))
    return c

def logo():
    def f(d):
        d.ellipse((80, 120, 160, 200), fill=GOLD); d.ellipse((86, 126, 154, 194), outline=GOLD_D, width=3)
        d.text((120, 160), "₹", font=sans(46), fill=BG, anchor="mm")
        d.text((180, 160), "Kanakku ", font=serif(50), fill=IVORY, anchor="lm")
        w = d.textlength("Kanakku ", font=serif(50)); d.text((180 + w, 160), "Sheets", font=serif(50), fill=GOLD, anchor="lm")
    return layer(f, (W, 240))
LOGO = logo()
def frame(tg):
    c = background(tg); c.alpha_composite(LOGO)
    lw = int((W - 160) * ease(tg / 0.8)) if tg < 1 else W - 160
    ImageDraw.Draw(c).rectangle((80, 240, 80 + lw, 243), fill=GOLD)
    return c
def fadeout(t, dur, d=0.35): return 1 - prog(t, dur - d, dur)

# ---------- scene 1: hook with extruded 3D text flipping up ----------
S1 = 3.5
H1 = flat(SPEC["hook_top"], sans(54), GOLD)
H2 = [text3d(s, fit(s, serif, [140, 124, 108, 96], W - 200), IVORY) for s in SPEC["hook_lines"][:2]]
H3 = [flat(s, sans(52, False), MUTED) for s in wrap(SPEC["hook_sub"], sans(52, False), W - 160)[:2]]
def scene1(t, tg):
    c = frame(tg); o = fadeout(t, S1)
    p = ease(prog(t, .1, .5)); paste(c, (H1, 80, int(620 + 40 * (1 - p))), p * o)
    for i, L in enumerate(H2):
        p = prog(t, .35 + i * .25, 1.05 + i * .25)
        if p <= 0: continue
        rx = (1 - back(p, 1.2)) * 1.35
        paste(c, warp(L, 80 + L.width / 2 - 24, 790 + i * 165, rx=rx, z=(1 - ease(p)) * 400), clamp(p * 3) * o)
    for i, L in enumerate(H3):
        p = ease(prog(t, 1.4 + i * .12, 1.9 + i * .12)); paste(c, (L, 80, int(1130 + i * 66 + 30 * (1 - p))), p * o)
    if t > 1.9:
        u = ease(prog(t, 1.9, 2.4)); ImageDraw.Draw(c).rectangle((80, 1100, 80 + int(560 * u), 1106), fill=GOLD + (int(255 * o),))
    return c

# ---------- scene 2: screenshot card swinging in 3D ----------
S2 = 7.0
shot = Image.open(os.path.join(ROOT, SPEC["screenshot"])).convert("RGB")
if SPEC.get("crop"): shot = shot.crop(tuple(SPEC["crop"]))
CW = 900; CS = CW / shot.width; CH = int(shot.height * CS)
if CH > 600: CS = 600 / shot.height; CH = 600; CW = int(shot.width * CS)
def card_tex(hl=None, q=1.0):
    im = Image.new("RGBA", (CW + 28, CH + 28), (255, 255, 255, 255)); im.paste(shot.resize((CW, CH), Image.LANCZOS), (14, 14))
    d = ImageDraw.Draw(im); d.rectangle((0, 0, CW + 27, CH + 27), outline=GOLD, width=5)
    if hl is not None:
        x1, y1, x2, y2 = [v * CS + 14 for v in hl]; cx, cy = (x1 + x2) / 2, (y1 + y2) / 2; hw, hh = (x2 - x1) / 2 * q, (y2 - y1) / 2 * q
        d.rounded_rectangle((cx - hw - 6, cy - hh - 6, cx + hw + 6, cy + hh + 6), 10, outline=(200, 140, 30, 255), width=7)
    return im
CARD0 = card_tex()
HLS = SPEC.get("highlights", [])[:2]
T2 = [text3d(SPEC["title1"], fit(SPEC["title1"], serif, [96, 86, 78, 70], W - 190), IVORY, depth=10), text3d(SPEC["title2"], fit(SPEC["title2"], serif, [84, 76, 68, 62], W - 190), GOLD, depth=10, side=(110, 80, 30))]
CHIP = layer(lambda d: (d.rounded_rectangle((0, 0, 580, 96), 48, fill=GOLD), d.text((290, 48), SPEC["chip"], font=ImageFont.truetype(DJB, 42), fill=BG, anchor="mm")), (581, 97))
PILL = layer(lambda d: (d.rounded_rectangle((0, 0, 560, 72), 36, fill=CARD, outline=GOLD, width=3), d.text((280, 36), "Real template · sample data", font=sans(38, False), fill=GOLD, anchor="mm")), (561, 73))
CCY = 1010
def scene2(t, tg):
    c = frame(tg); o = fadeout(t, S2)
    for i, L in enumerate(T2):
        p = prog(t, .05 + i * .2, .65 + i * .2)
        paste(c, warp(L, 70 + L.width / 2, 400 + i * 120, ry=(1 - ease(p)) * -1.2, z=(1 - ease(p)) * 300), clamp(p * 2.5) * o)
    p = prog(t, .6, 1.6)
    ry = (1 - ease(p)) * 1.3 - 0.16 + 0.22 * inout(prog(t, 1.6, 6.8))
    rx = 0.10 + 0.04 * math.sin(t * 1.3); z = (1 - ease(p)) * 1600 - 40 * math.sin(t * 0.9)
    tex = CARD0
    k = 0 if t < 4.1 else 1
    if len(HLS) > k and t >= 2.2:
        st = 2.2 if k == 0 else 4.1; tex = card_tex(HLS[k], back(prog(t, st, st + .4)))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = int(130 * ease(p) * o)
    ImageDraw.Draw(sh).ellipse((W / 2 - 420, CCY + CH / 2 + 90, W / 2 + 420, CCY + CH / 2 + 170), fill=(0, 0, 0, a))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
    paste(c, warp(tex, W / 2, CCY, rx=rx, ry=ry, z=z), clamp(p * 2) * o)
    pc = prog(t, 2.6, 3.0)
    if pc > 0: paste(c, warp(CHIP, W - 80 - 290, CCY - CH / 2 - 70, rz=-0.05, scale=max(.02, back(pc))), o)
    pp = ease(prog(t, 1.6, 2.0)); paste(c, (PILL, int((W - 561) / 2), int(CCY + CH / 2 + 200 + 30 * (1 - pp))), pp * o)
    return c

# ---------- scene 3: step cards flipping in ----------
S3 = 7.0
STEPS = SPEC["steps"][:3]
def step_card(n, a, b, hi):
    fa = fit(a, sans, [58, 52, 46, 42], W - 380)
    def f(d):
        d.rounded_rectangle((0, 0, W - 160, 240), 34, fill=CARD, outline=GOLD if hi else (52, 112, 90), width=5 if hi else 3)
        d.ellipse((38, 60, 158, 180), fill=GOLD); d.ellipse((46, 68, 150, 172), outline=GOLD_D, width=3)
        d.text((98, 120), n, font=sans(62), fill=BG, anchor="mm")
        d.text((196, 52), a, font=fa, fill=IVORY); d.text((196, 140), b, font=sans(38, False), fill=MUTED)
    return layer(f, (W - 159, 241))
SC = [step_card(str(i + 1), a, b, False) for i, (a, b) in enumerate(STEPS)]
SCH = [step_card(str(i + 1), a, b, True) for i, (a, b) in enumerate(STEPS)]
T3 = text3d(SPEC.get("steps_title", "3 steps. That's it."), fit(SPEC.get("steps_title", "3 steps. That's it."), serif, [104, 92, 80], W - 200), IVORY, depth=12)
ST = [0.5, 1.8, 3.1]
def scene3(t, tg):
    c = frame(tg); o = fadeout(t, S3)
    p = prog(t, 0, .6); paste(c, warp(T3, 80 + T3.width / 2 - 24, 420, rx=(1 - back(p, 1.2)) * 1.3), clamp(p * 3) * o)
    for i, st in enumerate(ST[:len(STEPS)]):
        p = prog(t, st, st + .6)
        if p <= 0: continue
        nxt = ST[i + 1] if i + 1 < len(STEPS) else 99
        L = SCH[i] if st <= t < nxt else SC[i]
        rx = -(1 - back(p, 1.4)) * 1.5 + 0.06 * math.sin(t * 1.5 + i)
        paste(c, warp(L, W / 2, 760 + i * 290, rx=rx, ry=0.05 * math.sin(t + i), z=(1 - ease(p)) * 500), clamp(p * 3) * o)
    return c

# ---------- scene 4: checklist sliding in on a tilted plane ----------
S4 = 5.0
T4 = [text3d(SPEC["list_title1"], fit(SPEC["list_title1"], serif, [100, 90, 80], W - 200), IVORY, depth=11), text3d(SPEC["list_title2"], fit(SPEC["list_title2"], serif, [100, 90, 80], W - 200), GOLD, depth=11, side=(110, 80, 30))]
def row(txt):
    f = fit(txt, sans, [52, 48, 44, 40], W - 330)
    def g(d):
        d.rounded_rectangle((0, 0, W - 160, 118), 28, fill=(14, 64, 48), outline=(52, 112, 90), width=2)
        d.ellipse((26, 22, 100, 96), fill=GOLD); d.text((63, 60), "✓", font=ImageFont.truetype(DJB, 44), fill=BG, anchor="mm")
        d.text((128, 59), txt, font=f, fill=IVORY, anchor="lm")
    return layer(g, (W - 159, 119))
ROWS = [row(s) for s in SPEC["list"][:4]]
RT = [0.7, 1.3, 1.9, 2.5]
def scene4(t, tg):
    c = frame(tg); o = fadeout(t, S4)
    for i, L in enumerate(T4):
        p = prog(t, i * .15, .55 + i * .15); paste(c, warp(L, 70 + L.width / 2, 430 + i * 125, ry=(1 - ease(p)) * 1.2, z=(1 - ease(p)) * 300), clamp(p * 2.5) * o)
    for i, st in enumerate(RT[:len(ROWS)]):
        p = prog(t, st, st + .5)
        if p <= 0: continue
        paste(c, warp(ROWS[i], W / 2 + (1 - ease(p)) * 700, 800 + i * 150, ry=-(1 - back(p, 1.3)) * 1.2 + 0.08, rx=0.06), clamp(p * 3) * o)
    return c

# ---------- scene 5: rotating 3D product box, price, URL ----------
S5 = 6.0
FACE = 340
front = Image.new("RGBA", (FACE, FACE), (255, 255, 255, 255))
th = shot.copy(); th.thumbnail((FACE - 40, FACE - 140)); front.paste(th, ((FACE - th.width) // 2, 110))
fd = ImageDraw.Draw(front); fd.rectangle((0, 0, FACE, 90), fill=BG); fd.text((FACE / 2, 45), "Kanakku Sheets", font=serif(40), fill=GOLD, anchor="mm")
fd.rectangle((0, 0, FACE - 1, FACE - 1), outline=GOLD, width=6)
side = Image.new("RGBA", (FACE, FACE), BG2 + (255,)); sd = ImageDraw.Draw(side)
sd.rectangle((0, 0, FACE - 1, FACE - 1), outline=GOLD, width=6); sd.text((FACE / 2, FACE / 2), ".xlsx", font=sans(90), fill=GOLD, anchor="mm")
top = Image.new("RGBA", (FACE, FACE), GOLD + (255,)); ImageDraw.Draw(top).rectangle((0, 0, FACE - 1, FACE - 1), outline=GOLD_D, width=6)
def cube(c, cx, cy, ry, rx):
    s = FACE / 2
    faces = [(front, [(-s, -s, -s), (s, -s, -s), (s, s, -s), (-s, s, -s)]), (side, [(s, -s, -s), (s, -s, s), (s, s, s), (s, s, -s)]),
             (side, [(-s, -s, s), (-s, -s, -s), (-s, s, -s), (-s, s, s)]), (top, [(-s, -s, s), (s, -s, s), (s, -s, -s), (-s, -s, -s)])]
    drawn = []
    for img, pts in faces:
        p3 = [rot(p, rx, ry) for p in pts]
        n = np.cross(np.subtract(p3[1], p3[0]), np.subtract(p3[3], p3[0]))
        if n[2] <= 0: continue
        depth = sum(p[2] for p in p3) / 4
        drawn.append((depth, img, p3, abs(n[2]) / (np.linalg.norm(n) + 1e-9)))
    for depth, img, p3, lit in sorted(drawn, key=lambda x: -x[0]):
        q = project(p3, cx, cy); xs = [p[0] for p in q]; ys = [p[1] for p in q]
        x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        out = img.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coeffs([(px - x0, py - y0) for px, py in q], [(0, 0), (FACE, 0), (FACE, FACE), (0, FACE)]), Image.BICUBIC)
        f = 0.5 + 0.5 * lit
        if f < .999:
            dark = Image.new("RGBA", out.size, (0, 0, 0, 255)); dark.putalpha(out.getchannel("A").point(lambda v: int(v * (1 - f)))); out = Image.alpha_composite(out, dark)
        c.alpha_composite(out, (x0, y0))
PL = wrap(SPEC["product"], serif(92), W - 200)[:2]
T5 = [text3d(s, serif(92), IVORY, depth=10) for s in PL]
PRICE = text3d(SPEC["price"], ImageFont.truetype(DJB, 150), GOLD, depth=16, side=(110, 80, 30))
SUB = flat("one-time · pay by UPI · file on WhatsApp", sans(40, False), MUTED)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from site_cfg import DOMAIN as URL_TEXT
URLB = layer(lambda d: (d.rounded_rectangle((0, 0, W - 160, 136), 68, fill=GOLD), d.text(((W - 160) / 2, 68), URL_TEXT, font=sans(50 if len(URL_TEXT) > 28 else 56), fill=BG, anchor="mm")), (W - 159, 137))
FREE = flat("Free GST invoice template on the site", sans(40, False), IVORY)
LINK = flat("Link in description", sans(40, False), MUTED)
def scene5(t, tg):
    c = frame(tg); o = 1 - prog(t, S5 - .5, S5)
    for i, L in enumerate(T5):
        p = prog(t, i * .15, .6 + i * .15); paste(c, warp(L, 70 + L.width / 2, 380 + i * 112, rx=(1 - back(p, 1.2)) * 1.3), clamp(p * 3) * o)
    pb = prog(t, .2, 1.2)
    if pb > 0 and o > 0:
        cl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sh = ImageDraw.Draw(cl); sh.ellipse((W / 2 - 200, 1035, W / 2 + 200, 1070), fill=(0, 0, 0, 110))
        cl = cl.filter(ImageFilter.GaussianBlur(18))
        cube(cl, W / 2, 830 + 30 * math.sin(t * 2) + (1 - ease(pb)) * 900, -0.55 + 0.9 * inout(prog(t, .2, 5.5)) + (1 - ease(pb)) * 2.5, -0.32)
        if o < 1 or pb < 1:
            cl.putalpha(cl.getchannel("A").point(lambda v: int(v * o * clamp(pb * 2))))
        c.alpha_composite(cl)
    pp = prog(t, 1.0, 1.4)
    if pp > 0: paste(c, warp(PRICE, W / 2, 1165, rx=0.15, scale=max(.02, back(pp))), o)
    p = ease(prog(t, 1.4, 1.8)); paste(c, (SUB, int((W - SUB.width) / 2), int(1268 + 20 * (1 - p))), p * o)
    pu = prog(t, 2.0, 2.4)
    if pu > 0:
        s = back(pu) * (1 + 0.03 * math.sin(max(0, t - 2.4) * 6)); paste(c, warp(URLB, W / 2, 1420, rx=0.12, scale=max(.02, s)), o)
    p = ease(prog(t, 2.6, 3.0)); paste(c, (FREE, int((W - FREE.width) / 2), int(1540 + 20 * (1 - p))), p * o)
    p = ease(prog(t, 2.9, 3.3)); paste(c, (LINK, int((W - LINK.width) / 2), int(1610 + 20 * (1 - p))), p * o)
    return c

SCENES = [("a", scene1, S1), ("b", scene2, S2), ("c", scene3, S3), ("d", scene4, S4), ("e", scene5, S5)]
# "pace": "fast" in the spec plays each scene faster (see pace.py)
SCENES = [(n, (lambda f, k: (lambda t, tg: f(t * k, tg)))(fn, k), d / k) for (n, fn, d), k in zip(SCENES, pace.speeds(SPEC))]

# ---------- audio: composed track with drums, bass, keys, lead + sound effects ----------
def make_audio(path, dur=None):
    dur = dur or pace.total(SPEC); R = lambda x: pace.remap(SPEC, x)
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    sr = 44100; N = int(sr * dur); rng = np.random.default_rng(SEED)
    keys = [0, 2, -3, 5, -2, 3, 7, -5]; key = keys[SEED % len(keys)]
    progs = [[(0, "M"), (9, "m"), (5, "M"), (7, "M")], [(0, "M"), (7, "M"), (9, "m"), (5, "M")], [(5, "M"), (0, "M"), (7, "M"), (9, "m")], [(9, "m"), (5, "M"), (0, "M"), (7, "M")]]
    pr = progs[(SEED // 7) % len(progs)]
    bpm = 96 + (SEED % 3) * 4; beat = 60 / bpm; bar = 4 * beat
    mus = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
    def add(buf, sig, t, g=1.0, pan=0.0):
        i = int(t * sr)
        if i >= N or i < 0: return
        j = min(N, i + len(sig)); s = sig[:j - i] * g; buf[i:j, 0] += s * (1 - pan); buf[i:j, 1] += s * (1 + pan)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def marimba(f, d=0.9, amp=1.0):
        t = np.arange(int(sr * d)) / sr
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 22) + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 40)
        return (s * np.minimum(1, t / .002) * amp).astype(np.float32)
    def bell(f, d=1.8, amp=1.0):
        t = np.arange(int(sr * d)) / sr
        s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dc) for m, a, dc in [(1, 1, 2.2), (2.76, .45, 3.5), (5.4, .2, 6), (8.93, .08, 9)])
        return (s * np.minimum(1, t / .002) * amp / 1.6).astype(np.float32)
    def pluck(f, d=0.6, amp=1.0):
        n = int(sr * d); p = max(2, int(sr / f)); buf = rng.uniform(-1, 1, p).astype(np.float32); out = np.zeros(n, np.float32)
        for i in range(n):
            out[i] = buf[i % p]; buf[i % p] = 0.996 * 0.5 * (buf[i % p] + buf[(i + 1) % p])
        return out * amp
    def pad(f, d, amp):
        t = np.arange(int(sr * d)) / sr
        s = sum(np.sin(2 * np.pi * f * (1 + dt) * t + p) for dt, p in [(0, 0), (.003, 1), (-.003, 2), (.5, 0.5)]) / 4
        return (s * np.minimum(1, t / .7) * np.minimum(1, (d - t) / .7) * amp).astype(np.float32)
    def bassn(f, d, amp):
        t = np.arange(int(sr * d)) / sr; s = np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)
        return (s * np.exp(-t * 2.5) * np.minimum(1, t / .006) * amp).astype(np.float32)
    def softkick():
        t = np.arange(int(sr * .3)) / sr; f = 45 + 70 * np.exp(-t * 25); return (np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 11)).astype(np.float32)
    def shaker():
        n = int(sr * .09); t = np.arange(n) / sr; sos = butter(2, [5000, 11000], btype="band", fs=sr, output="sos")
        return (sosfilt(sos, rng.standard_normal(n)) * np.minimum(1, t / .015) * np.exp(-t * 45)).astype(np.float32)
    def snap():
        n = int(sr * .12); t = np.arange(n) / sr; sos = butter(2, [1500, 5000], btype="band", fs=sr, output="sos")
        return (sosfilt(sos, rng.standard_normal(n)) * np.exp(-t * 40)).astype(np.float32)
    K, SH, SN = softkick(), shaker(), snap()
    t0 = 0.0; b = 0
    melody_shapes = [[0, 2, 4, 2, 7, 4, 2, 0], [4, 2, 0, 2, 4, 4, 7, 4], [0, 4, 7, 9, 7, 4, 2, 4], [7, 4, 2, 0, 2, 4, 0, -1]]
    scale = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]
    while t0 < dur:
        root, q = pr[b % 4]; r = 60 + key + root; ch = [r, r + (4 if q == "M" else 3), r + 7]
        for m in ch: add(mus, pad(hz(m - 12), bar + .4, .03), t0)
        add(mus, bassn(hz(r - 24), beat * 1.8, .22), t0); add(mus, bassn(hz(r - 24 + 7), beat * .9, .14), t0 + 2.5 * beat); add(mus, bassn(hz(r - 24), beat * .9, .16), t0 + 3 * beat)
        for k2, st in enumerate([0, .75, 1.5, 2.25, 3, 3.5]):
            m = ch[k2 % 3] + (12 if k2 % 2 else 0); add(mus, pluck(hz(m), .5, .05), t0 + st * beat, 1, -.3 if k2 % 2 else .3)
        if b >= 1:
            shape = melody_shapes[(b + SEED) % 4]
            for s2, deg in enumerate(shape):
                if (s2 + b) % 3 == 2: continue
                m = 72 + key + scale[max(0, deg)] if deg >= 0 else 71 + key
                add(mus, marimba(hz(m), .7, .09), t0 + s2 * beat / 2, 1, .15)
        if b >= 1:
            for k2 in range(4):
                tk = t0 + k2 * beat
                if k2 in (0, 2): add(mus, K, tk, .35)
                if k2 in (1, 3): add(mus, SN, tk, .12, .1)
                add(mus, SH, tk + beat / 2, .07, .35); add(mus, SH, tk, .04, -.35)
        t0 += bar; b += 1
    env = np.minimum(1, np.arange(N) / (sr * 1.2)) * np.minimum(1, (N - np.arange(N)) / (sr * 2.2)); mus *= env[:, None]
    mus /= np.max(np.abs(mus)) / .6
    def gliss(start, up=True, step=.045, g=.22, notes=5):
        sc = [0, 2, 4, 7, 9, 12, 14, 16]; base = 72 + key
        seq = sc[:notes] if up else sc[:notes][::-1]
        for i, d in enumerate(seq): add(fx, marimba(hz(base + d), .5), start + i * step, g, -.4 + .8 * i / max(1, notes - 1))
    def sparkle(start, g=.18):
        for i, d in enumerate([24, 28, 31, 36]): add(fx, bell(hz(60 + key + d), 1.0), start + i * .06, g * (1 - i * .15), .3 - i * .2)
    for tt in [3.4, 10.4, 17.4, 22.4]: gliss(R(tt), up=True)
    gliss(.2, True, .05, .2, 6)
    add(fx, bell(hz(76 + key), 1.6), R(1.4), .22)
    for tt, d in [(5.1, 0), (6.1, 4), (5.7, 7), (7.6, 12)][:2 + len(HLS)]: add(fx, marimba(hz(84 + key + d), .6), R(tt), .32)
    for k2, tt in enumerate([11.3, 12.6, 13.9]): add(fx, marimba(hz(72 + key + [0, 4, 7][k2]), .8), R(tt), .38); add(fx, marimba(hz(84 + key + [0, 4, 7][k2]), .6), R(tt) + .02, .15)
    for k2, tt in enumerate([18.45, 19.05, 19.65, 20.25]): add(fx, pluck(hz(79 + key + [0, 2, 4, 7][k2]), .5), R(tt), .3, -.2 + k2 * .13)
    sparkle(R(23.5), .22); add(fx, bell(hz(67 + key), 2.2), R(23.5), .25)
    add(fx, marimba(hz(91 + key), .6), R(24.5), .3); sparkle(R(25.3), .12)
    mix = mus * .7 + fx * .9; mix /= max(1.0, np.max(np.abs(mix)) / .9)
    wavfile.write(path, sr, (mix * 32767).astype(np.int16))


if __name__ == "__main__":
    out = os.path.abspath(SPEC["out"]); work = out + "_parts"; os.makedirs(work, exist_ok=True)
    only = sys.argv[2] if len(sys.argv) > 2 else None
    if only == "audio":
        wav = out + ".a.wav"; make_audio(wav); tmpout = out + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmpout], check=True)
        os.replace(tmpout, out); os.remove(wav); os.rmdir(work); print("audio replaced", out); sys.exit()
    if only == "preview":
        t0 = 0
        for name, fn, dur in SCENES:
            for frac in (.45, .85):
                fn(dur * frac, t0 + dur * frac).convert("RGB").resize((360, 640)).save(os.path.join(work, f"pv_{name}_{int(frac*100)}.jpg"))
            t0 += dur
        print("preview", work); sys.exit()
    t0 = 0.0; parts = []
    for name, fn, dur in SCENES:
        n = int(round(dur * FPS)); tmp = os.path.join(work, f"tmp_{name}.mp4"); fin = os.path.join(work, f"{name}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for i in range(n):
            t = i / FPS; p.stdin.write(fn(t, t0 + t).convert("RGB").tobytes())
        p.stdin.close(); p.wait()
        if p.returncode != 0: sys.exit("render failed: " + name)
        os.replace(tmp, fin); parts.append(fin); t0 += dur
    lst = os.path.join(work, "list.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    vid = os.path.join(work, "v.mp4"); wav = os.path.join(work, "a.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    make_audio(wav)
    tmpout = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmpout], check=True)
    os.replace(tmpout, out); print("done", out)
