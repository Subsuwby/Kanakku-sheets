import json, subprocess, sys, os, tempfile, wave
import numpy as np

DUR = 28.5
SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pace
REPO = os.path.dirname(os.path.dirname(HERE))
SFX_DIR = os.path.join(REPO, "_src", "music", "sfx")
CLICK_TIMES = [11.3, 12.6, 13.9, 18.45, 19.05, 19.65, 20.25]
PRICE_T = 23.5


def load(path, sr=SR, ch=2):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", str(ch), "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    return a.reshape(-1, ch) if ch > 1 else a


def beats_and_energy(a):
    m = a.mean(1)[::4]
    sr = SR // 4
    hop, n = 256, 1024
    fr = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n)
    S = np.log1p(np.abs(np.fft.rfft(fr, axis=1)) * 10)
    env = np.maximum(0, np.diff(S, axis=0)).sum(1)
    env = np.maximum(0, env - np.convolve(env, np.ones(20) / 20, "same"))
    fps = sr / hop
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    lags = np.arange(len(ac))
    bpm = 60 * fps / np.maximum(lags, 1)
    w = np.exp(-0.5 * (np.log2(np.maximum(bpm, 1) / 115) / 0.9) ** 2)
    lag = int(np.argmax(np.where((bpm > 70) & (bpm < 180), ac * w, -1e9)))
    phases = [env[p::lag].sum() for p in range(lag)]
    ph = int(np.argmax(phases))
    beats = np.arange(ph, len(env), lag) / fps
    rms = np.sqrt(np.convolve(a.mean(1) ** 2, np.ones(SR // 10) / (SR // 10), "valid")[:: SR // 10] + 1e-12)
    db = 20 * np.log10(rms)
    return beats, db, 60 * fps / lag


def best_offset(a, DUR=DUR):
    beats, db, bpm = beats_and_energy(a)
    total = len(db) / 10
    best, bo = -1e9, 0.0
    for i, b in enumerate(beats):
        if i % 4:
            continue
        if b + DUR > total - 1.0:
            break
        s, e = int(b * 10), int((b + DUR) * 10)
        win = db[s:e]
        mean = win.mean()
        low = np.percentile(win, 5)
        pre = db[max(0, s - 30):s].mean() if s > 30 else mean - 6
        post = db[s:s + 30].mean()
        score = mean - 0.6 * max(0, mean - 9 - low) + 0.25 * max(0, post - pre)
        if score > best:
            best, bo = score, b
    return round(bo, 3), bpm


def place(buf, clip, t, g):
    s = int(t * SR)
    if s >= len(buf):
        return
    clip = clip[: len(buf) - s]
    buf[s:s + len(clip)] += clip * g


def sfx_layer(n, R=lambda x: x):
    fx = np.zeros((n, 2), np.float32)
    click = os.path.join(SFX_DIR, "click.mp3")
    riser = os.path.join(SFX_DIR, "riser.mp3")
    if os.path.exists(click):
        c = load(click)
        c = c / (np.abs(c).max() + 1e-9)
        for k, t in enumerate(CLICK_TIMES):
            pan = -0.25 + 0.5 * (k % 2)
            place(fx, c * np.array([1 - pan, 1 + pan], np.float32), R(t) - 0.01, 0.22)
    if os.path.exists(riser):
        r = load(riser)[int(10.8 * SR):int(13.4 * SR)].copy()
        r /= (np.abs(r).max() + 1e-9)
        L = len(r)
        env = np.linspace(0, 1, L) ** 2
        env[-int(0.06 * SR):] *= np.linspace(1, 0, int(0.06 * SR))
        place(fx, r * env[:, None], R(PRICE_T) - L / SR, 0.30)
    return fx


def render(music, out_wav, offset=None, fx=True, spec=None):
    spec = spec or {}
    DUR = pace.total(spec); R = lambda x: pace.remap(spec, x); PT = R(PRICE_T)
    a = load(music)
    off, bpm = best_offset(a, DUR) if offset is None else (offset, 0)
    s = int(off * SR)
    n = int(DUR * SR)
    seg = a[s:s + n].copy()
    if len(seg) < n:
        seg = np.pad(seg, ((0, n - len(seg)), (0, 0)))
    seg /= (np.abs(seg).max() + 1e-9)
    g = np.ones(n, np.float32)
    fi, fo = int(0.03 * SR), int(2.2 * SR)
    g[:fi] = np.linspace(0, 1, fi)
    g[-fo:] = np.linspace(1, 0, fo) ** 1.6
    d0, d1 = int((PT - 0.55) * SR), int(PT * SR)
    g[d0:d1] *= np.linspace(1, 0.72, d1 - d0)
    g[d1:d1 + int(0.25 * SR)] *= np.linspace(0.72, 1, int(0.25 * SR))
    mix = seg * g[:, None] * 0.8
    if fx:
        mix += sfx_layer(n, R)
    tmp = out_wav + ".raw.wav"
    pcm = (np.clip(mix / max(1.0, np.abs(mix).max() / 0.98), -1, 1) * 32767).astype("<i2")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", str(SR), out_wav], check=True)
    os.remove(tmp)
    return off, bpm


def apply(spec_path, music, suffix, offset=None):
    spec = json.load(open(spec_path))
    src = spec["out"]
    if not os.path.isabs(src):
        src = os.path.join(REPO, src)
    name = os.path.basename(src)[:-4]
    for s in ("-v2", "-v3", "-m"):
        if name.endswith(s):
            name = name[: -len(s)]
    dst = os.path.join(os.path.dirname(src), f"{name}-{suffix}.mp4")
    wav = tempfile.mktemp(suffix=".wav")
    off, bpm = render(music, wav, offset, spec=spec)
    tmp = dst[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
    os.replace(tmp, dst)
    os.remove(wav)
    print(os.path.relpath(dst, REPO), f"offset={off:.2f}s bpm={bpm:.0f}")
    return dst


if __name__ == "__main__":
    spec, music, suffix = sys.argv[1:4]
    off = float(sys.argv[4]) if len(sys.argv) > 4 else None
    apply(spec, music, suffix, off)
