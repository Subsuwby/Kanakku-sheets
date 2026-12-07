import json, subprocess, sys, os, tempfile
import numpy as np

DUR = 28.5
SR = 44100


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2)


def best_offset(a):
    mono = np.abs(a).mean(1)
    hop = SR // 10
    env = np.add.reduceat(mono, np.arange(0, len(mono), hop)) / hop
    win = int(DUR * 10)
    if len(env) <= win:
        return 0.0
    lim = min(len(env) - win, 900)
    cs = np.concatenate([[0], np.cumsum(env)])
    scores = [(cs[i + win] - cs[i]) for i in range(0, lim + 1)]
    i = int(np.argmax(scores))
    j = i
    while j > max(0, i - 40) and env[j - 1] < env[j] * 1.5 and env[j - 1] > env[i] * 0.35:
        j -= 1
    return j / 10


def render(music, out_wav, offset=None):
    a = load(music)
    off = best_offset(a) if offset is None else offset
    s = int(off * SR)
    seg = a[s:s + int(DUR * SR)].copy()
    if len(seg) < int(DUR * SR):
        seg = np.pad(seg, ((0, int(DUR * SR) - len(seg)), (0, 0)))
    n = len(seg)
    fi, fo = int(0.25 * SR), int(1.8 * SR)
    g = np.ones(n, np.float32)
    g[:fi] = np.linspace(0, 1, fi) ** 2
    g[-fo:] = np.linspace(1, 0, fo) ** 1.5
    seg *= g[:, None]
    tmp = out_wav + ".raw.wav"
    import wave
    pcm = (np.clip(seg, -1, 1) * 32767).astype("<i2")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", str(SR), out_wav], check=True)
    os.remove(tmp)
    return off


def apply(spec_path, music, suffix, offset=None):
    spec = json.load(open(spec_path))
    src = spec["out"]
    base = src.rsplit("-v", 1)[0] if "-v" in os.path.basename(src) else src[:-4]
    dst = f"{base}-{suffix}.mp4"
    wav = tempfile.mktemp(suffix=".wav")
    off = render(music, wav, offset)
    tmp = dst[:-4] + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp], check=True)
    os.replace(tmp, dst)
    os.remove(wav)
    print(dst, f"offset={off:.1f}s")
    return dst


if __name__ == "__main__":
    spec, music, suffix = sys.argv[1:4]
    off = float(sys.argv[4]) if len(sys.argv) > 4 else None
    apply(spec, music, suffix, off)
