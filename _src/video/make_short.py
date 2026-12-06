import math, subprocess, sys, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
BG = (10, 51, 38, 255); BG2 = (20, 92, 69); GOLD = (214, 178, 101); GOLD_D = (176, 138, 62); IVORY = (246, 240, 225); MUTED = (190, 210, 198); CARD = (17, 74, 56)
SERIF = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
SB = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-Bold.ttf"
SR = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-SemiBold.ttf"
DJB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def serif(sz):
    f = ImageFont.truetype(SERIF, sz)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    return f
def sans(sz, b=True): return ImageFont.truetype(SB if b else SR, sz)
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def prog(t, a, b): return clamp((t - a) / (b - a))

def make_bg():
    im = Image.new("RGB", (W, H), BG[:3])
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse((-300, -400, W + 500, 1100), fill=120)
    g = g.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(Image.new("RGB", (W, H), BG2), im, g).convert("RGBA")
BGIMG = make_bg()

def layer(draw_fn, size):
    L = Image.new("RGBA", size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(L)); return L
def text_layer(text, font, fill):
    bb = font.getbbox(text); w, h = bb[2] + 4, bb[3] + 10
    return layer(lambda d: d.text((0, 0), text, font=font, fill=fill), (w, h))
def put(canvas, L, x, y, alpha=1.0, scale=1.0):
    if alpha <= 0: return
    if scale != 1.0:
        nw, nh = max(1, int(L.width * scale)), max(1, int(L.height * scale))
        L2 = L.resize((nw, nh), Image.BICUBIC); x += (L.width - nw) / 2; y += (L.height - nh) / 2; L = L2
    if alpha < 1:
        a = L.getchannel("A").point(lambda v: int(v * alpha)); L = L.copy(); L.putalpha(a)
    canvas.alpha_composite(L, (int(x), int(y)))

def header_layer():
    def f(d):
        d.ellipse((80, 120, 160, 200), fill=GOLD_D)
        d.text((120, 160), "₹", font=sans(46), fill=(255, 255, 255), anchor="mm")
        d.text((180, 160), "Kanakku ", font=serif(50), fill=IVORY, anchor="lm")
        w = d.textlength("Kanakku ", font=serif(50))
        d.text((180 + w, 160), "Sheets", font=serif(50), fill=GOLD, anchor="lm")
    return layer(f, (W, 240))
HDR = header_layer()
def frame_base(t_global, a=1.0):
    c = BGIMG.copy(); put(c, HDR, 0, 0, a)
    lw = int((W - 160) * ease(t_global / 0.8)) if t_global < 1 else W - 160
    ImageDraw.Draw(c).rectangle((80, 240, 80 + lw, 243), fill=GOLD_D)
    return c

def wrap(text, font, maxw):
    d = ImageDraw.Draw(Image.new("RGB", (1, 1))); words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def fadeout(t, dur, d=0.35): return 1 - prog(t, dur - d, dur)

# ---------- scenes ----------
SPEC = json.load(open(sys.argv[1], encoding="utf-8"))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
S1 = 3.5
L1a = text_layer(SPEC["hook_top"], sans(52), GOLD)
L1b = [text_layer(s, serif(132 if len(s) < 13 else 104), IVORY) for s in SPEC["hook_lines"][:2]]
L1c = text_layer(SPEC["hook_sub"], sans(54, False), MUTED)
def scene1(t, tg):
    c = frame_base(tg); o = fadeout(t, S1)
    put(c, L1a, 80, 640 + 40 * (1 - ease(prog(t, .15, .6))), ease(prog(t, .15, .6)) * o)
    for i, L in enumerate(L1b):
        p = prog(t, .45 + i * .22, .95 + i * .22)
        put(c, L, 80 - 120 * (1 - ease(p)), 730 + i * 145, ease(p) * o)
    p = prog(t, 1.4, 1.9); put(c, L1c, 80, 1080 + 30 * (1 - ease(p)), ease(p) * o)
    if t > 2.0:
        u = ease(prog(t, 2.0, 2.5)); ImageDraw.Draw(c).rectangle((80, 1030, 80 + int(560 * u), 1036), fill=GOLD + (int(255 * o),))
    return c

S2 = 7.0
shot = Image.open(os.path.join(ROOT, SPEC["screenshot"])).convert("RGB")
if SPEC.get("crop"): shot = shot.crop(tuple(SPEC["crop"]))
SW = W - 120; SC = SW / shot.width; SH = int(shot.height * SC)
if SH > 900:
    SC = 900 / shot.height; SH = 900; SW = int(shot.width * SC)
CARDL = Image.new("RGBA", (SW + 24, SH + 24), (255, 255, 255, 255)); CARDL.paste(shot.resize((SW, SH), Image.LANCZOS), (12, 12))
CARD_X = (W - SW - 24) // 2
T2 = [text_layer(SPEC["title1"], serif(92), IVORY), text_layer(SPEC["title2"], serif(80), GOLD)]
PILL2 = layer(lambda d: (d.rounded_rectangle((0, 0, 560, 72), 36, fill=GOLD), d.text((28, 12), "Real template · sample data", font=sans(40, False), fill=BG)), (561, 73))
CHIP = layer(lambda d: (d.rounded_rectangle((0, 0, 560, 90), 45, fill=GOLD), d.text((280, 45), SPEC["chip"], font=ImageFont.truetype(DJB, 42), fill=BG[:3], anchor="mm")), (561, 91))
CARD_Y = 640
def rect_on_card(x1, y1, x2, y2): return (CARD_X + 12 + x1 * SC, CARD_Y + 12 + y1 * SC, CARD_X + 12 + x2 * SC, CARD_Y + 12 + y2 * SC)
HL = [rect_on_card(*r) for r in SPEC.get("highlights", [])[:2]]
def scene2(t, tg):
    c = frame_base(tg); o = fadeout(t, S2)
    for i, L in enumerate(T2):
        p = ease(prog(t, .05 + i * .2, .55 + i * .2)); put(c, L, 80, 330 + i * 115 + 40 * (1 - p), p * o)
    p = prog(t, .6, 1.3); y = CARD_Y + 500 * (1 - ease(p))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CARD_X + 12, y + 24, CARD_X + SW + 36, y + SH + 48), 24, fill=(0, 0, 0, int(120 * ease(p) * o)))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
    put(c, CARDL, CARD_X, y, ease(p) * o)
    d = ImageDraw.Draw(c)
    for k, (st, en) in enumerate([(2.2, 4.1), (4.1, 99)][:len(HL)]):
        if st <= t < en:
            q = back(prog(t, st, st + .4)); x1, y1, x2, y2 = HL[k]; cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            hw, hh = (x2 - x1) / 2 * q, (y2 - y1) / 2 * q + 4 * q
            d.rounded_rectangle((cx - hw - 7, cy - hh - 7, cx + hw + 7, cy + hh + 7), 12, outline=GOLD + (int(255 * o),), width=int(5 + 1.5 * math.sin(t * 10)))
    pc = prog(t, 2.6, 3.0)
    if pc > 0: put(c, CHIP, W - 80 - 561, CARD_Y - 60, o, scale=max(.01, back(pc)))
    pp = ease(prog(t, 1.5, 1.9)); put(c, PILL2, 80, CARD_Y + SH + 90 + 30 * (1 - pp), pp * o)
    return c

S3 = 7.0
steps = [(str(i + 1), a, b) for i, (a, b) in enumerate(SPEC["steps"][:3])]
def card_layer(n, a, b, hi):
    fa = sans(60) if len(a) < 22 else sans(50)
    def f(d):
        d.rounded_rectangle((0, 0, W - 160, 250), 36, fill=CARD, outline=GOLD_D if hi else (40, 100, 80), width=4)
        d.ellipse((40, 65, 160, 185), fill=GOLD); d.text((100, 125), n, font=sans(64), fill=BG[:3], anchor="mm")
        d.text((200, 60), a, font=fa, fill=IVORY); d.text((200, 145), b, font=sans(38, False), fill=MUTED)
    return layer(f, (W - 159, 251))
CARDS = [card_layer(*s, False) for s in steps]; CARDS_HI = [card_layer(*s, True) for s in steps]
T3 = text_layer(SPEC.get("steps_title", "3 steps. That's it."), serif(100), IVORY)
STEP_T = [0.5, 1.8, 3.1]
def scene3(t, tg):
    c = frame_base(tg); o = fadeout(t, S3)
    p = ease(prog(t, 0, .4)); put(c, T3, 80, 360 + 30 * (1 - p), p * o)
    for i, st in enumerate(STEP_T[:len(steps)]):
        p = prog(t, st, st + .45)
        if p <= 0: continue
        nxt = STEP_T[i + 1] if i + 1 < len(steps) else 99
        L = CARDS_HI[i] if st <= t < nxt else CARDS[i]
        put(c, L, 80 + 700 * (1 - back(p)), 640 + i * 300, clamp(p * 2) * o)
    return c

S4 = 5.0
T4 = [text_layer(SPEC["list_title1"], serif(100), IVORY), text_layer(SPEC["list_title2"], serif(100), GOLD)]
ITEM_L = [text_layer(s, sans(52 if len(s) < 30 else 44, False), IVORY) for s in SPEC["list"][:4]]
TICK = text_layer("✓", ImageFont.truetype(DJB, 64), GOLD)
ITEM_T = [0.7, 1.3, 1.9, 2.5]
def scene4(t, tg):
    c = frame_base(tg); o = fadeout(t, S4)
    for i, L in enumerate(T4):
        p = ease(prog(t, i * .15, .4 + i * .15)); put(c, L, 80, 400 + i * 120 + 30 * (1 - p), p * o)
    for i, st in enumerate(ITEM_T[:len(ITEM_L)]):
        p = prog(t, st, st + .35)
        if p <= 0: continue
        y = 760 + i * 150
        put(c, TICK, 80, y - 4, o, scale=max(.01, back(prog(t, st, st + .3))))
        put(c, ITEM_L[i], 170 + 60 * (1 - ease(p)), y, ease(p) * o)
    return c

S5 = 6.0
pl = wrap(SPEC["product"], serif(104), W - 160)[:2]
T5 = [text_layer(s, serif(104), IVORY) for s in pl]
PRICE = text_layer(SPEC["price"], ImageFont.truetype(DJB, 180), GOLD)
SUB5 = text_layer("one-time · pay by UPI · file on WhatsApp", sans(44, False), MUTED)
FREEBOX = layer(lambda d: (d.rounded_rectangle((0, 0, W - 160, 230), 36, fill=CARD, outline=GOLD_D, width=3), d.text((50, 40), "Try it free first", font=sans(54), fill=GOLD), d.text((50, 120), "GST Invoice Lite, free download", font=sans(46, False), fill=IVORY)), (W - 159, 231))
URLB = layer(lambda d: (d.rounded_rectangle((0, 0, W - 160, 140), 70, fill=GOLD), d.text(((W - 160) / 2, 70), "kanakku-sheets.netlify.app", font=sans(56), fill=BG[:3], anchor="mm")), (W - 159, 141))
LINK = text_layer("Link in description", sans(42, False), MUTED)
def scene5(t, tg):
    c = frame_base(tg); o = 1 - prog(t, S5 - .5, S5)
    for i, L in enumerate(T5):
        p = ease(prog(t, i * .15, .4 + i * .15)); put(c, L, 80, 400 + i * 120 + 30 * (1 - p), p * o)
    pp = prog(t, .7, 1.1)
    if pp > 0: put(c, PRICE, 80, 700, o, scale=max(.01, back(pp)))
    p = ease(prog(t, 1.1, 1.5)); put(c, SUB5, 80, 930 + 20 * (1 - p), p * o)
    p = ease(prog(t, 1.5, 1.9)); put(c, FREEBOX, 80, 1080 + 80 * (1 - p), p * o)
    pu = prog(t, 2.2, 2.6)
    if pu > 0:
        s = back(pu) * (1 + 0.03 * math.sin(max(0, t - 2.6) * 6)); put(c, URLB, 80, 1400, o, scale=max(.01, s))
    p = ease(prog(t, 2.8, 3.2)); put(c, LINK, (W - LINK.width) / 2, 1585, p * o)
    return c

SCENES = [("a", scene1, S1), ("b", scene2, S2), ("c", scene3, S3), ("d", scene4, S4), ("e", scene5, S5)]

def make_audio(path, dur=28.5):
    import numpy as np
    from scipy.io import wavfile
    from scipy.signal import butter, sosfilt
    sr = 44100; N = int(sr * dur); mus = np.zeros((N, 2), np.float32); fx = np.zeros((N, 2), np.float32)
    rng = np.random.default_rng(7)
    def add(buf, sig, t, g=1.0, pan=0.0):
        i = int(t * sr); j = min(N, i + len(sig)); s = sig[:j - i] * g
        buf[i:j, 0] += s * (1 - pan); buf[i:j, 1] += s * (1 + pan)
    def note(f, length, amp, kind):
        t = np.arange(int(sr * length)) / sr
        if kind == "pluck": w = (np.sin(2*np.pi*f*t) + .35*np.sin(4*np.pi*f*t) + .12*np.sin(6*np.pi*f*t)) * np.exp(-t*4.5)
        else: w = (np.sin(2*np.pi*f*t) + .5*np.sin(2*np.pi*f*1.003*t) + .25*np.sin(4*np.pi*f*t)) * np.minimum(1, t/.6) * np.minimum(1, (length-t)/.6)
        return (w * np.minimum(1, t/.005) * amp).astype(np.float32)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[60,64,67],[55,59,62],[57,60,64],[53,57,60]]; bass = [48,43,45,41]; beat = .6; bar = 4*beat; t = 0; k = 0
    while t < dur:
        c = chords[k % 4]
        for m in c: add(mus, note(hz(m), bar+.4, .055, "pad"), t)
        add(mus, note(hz(bass[k%4]), bar*.9, .16, "pluck"), t); add(mus, note(hz(bass[k%4]), beat, .1, "pluck"), t+2*beat)
        for s, ix in enumerate([0,1,2,1,0,2,1,2]): add(mus, note(hz(c[ix]+12), beat*.6, .07, "pluck"), t+s*beat/2, 1, .25 if s%2 else -.25)
        for b in range(4):
            n = int(sr*.05); tt = np.arange(n)/sr; add(mus, (rng.standard_normal(n)*np.exp(-tt*90)*.035).astype(np.float32), t+b*beat+beat/2)
        t += bar; k += 1
    env = np.minimum(1, np.arange(N)/(sr*1.0)) * np.minimum(1, (N-np.arange(N))/(sr*2.0)); mus *= env[:, None]; mus /= np.max(np.abs(mus)) / .6
    def whoosh(d=.4, f0=300, f1=3000):
        n = int(sr*d); nz = rng.standard_normal(n).astype(np.float32); out = np.zeros(n, np.float32)
        for q in range(0, n, 512):
            fc = f0*(f1/f0)**(q/n); sos = butter(2, [max(50, fc*.6), min(sr/2-100, fc*1.4)], btype="band", fs=sr, output="sos"); out[q:q+512] = sosfilt(sos, nz[q:q+512])
        return out * np.sin(np.pi*np.arange(n)/n)**2 / (np.max(np.abs(out))+1e-9)
    def pop(f0=700, f1=260, d=.11):
        t = np.arange(int(sr*d))/sr; ph = 2*np.pi*np.cumsum(f0*(f1/f0)**(t/d))/sr; return (np.sin(ph)*np.exp(-t*28)).astype(np.float32)
    def tick():
        t = np.arange(int(sr*.06))/sr; return ((np.sin(2*np.pi*1900*t)*.6 + rng.standard_normal(len(t))*.25)*np.exp(-t*90)).astype(np.float32)
    def ding(f=1318.5, d=1.4):
        t = np.arange(int(sr*d))/sr
        return (sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*dc) for m, a, dc in [(1,1,3),(2.01,.45,5),(3.02,.25,7),(4.2,.12,9)])*np.minimum(1, t/.003)/1.8).astype(np.float32)
    Wh = whoosh()
    for t in [.15, 3.45, 10.45, 17.45, 22.45]: add(fx, Wh, t, .3)
    add(fx, whoosh(.35, 500, 4000), .5, .22, -.3); add(fx, whoosh(.5, 200, 1500), 4.1, .32)
    pops = [(1.4, .35), (5.0, .25), (6.1, .45)] + [(5.7, .4), (7.6, .4)][:len(HL)]
    for t, g in pops: add(fx, pop(), t, g)
    for k, t in enumerate([10.95, 12.25, 13.55][:len(steps)]): add(fx, whoosh(.3, 600, 3500), t-.05, .2, .3); add(fx, pop(620+k*120, 280+k*50), t+.25, .45)
    for t in [18.2, 18.8, 19.4, 20.0][:len(ITEM_L)]: add(fx, tick(), t, .45)
    add(fx, ding(), 23.2, .42); add(fx, ding(1760, 1.0), 23.32, .22); add(fx, pop(800, 400), 24.7, .4)
    mix = mus * .55 + fx; mix /= max(1.0, np.max(np.abs(mix)) / .89)
    wavfile.write(path, sr, (mix * 32767).astype(np.int16))

if __name__ == "__main__":
    out = os.path.abspath(SPEC["out"]); work = out + "_parts"; os.makedirs(work, exist_ok=True)
    t0 = 0.0; parts = []
    for name, fn, dur in SCENES:
        n = int(round(dur * FPS)); tmp = os.path.join(work, f"tmp_{name}.mp4"); fin = os.path.join(work, f"{name}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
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
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", tmpout], check=True)
    os.replace(tmpout, out); print("done", out)
