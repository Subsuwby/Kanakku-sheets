"""Scene timing for Shorts.

Spec key "pace": "fast" plays every scene faster, so the Short is about 18.5 s
instead of 28.5 s and the hook is fully on screen inside the first second.
Without "pace" (or "pace": "normal") the timing is unchanged.
"""

# original scene lengths (s): hook, screenshot, steps, list, price/end card
BASE = [3.5, 7.0, 7.0, 5.0, 6.0]
SPEED = {"normal": [1.0, 1.0, 1.0, 1.0, 1.0],
         "fast":   [1.6, 1.5, 1.5, 1.7, 1.5]}


def speeds(spec):
    return SPEED.get(spec.get("pace", "normal"), SPEED["normal"])


def lengths(spec):
    return [b / k for b, k in zip(BASE, speeds(spec))]


def total(spec):
    return sum(lengths(spec))


def remap(spec, t):
    """Map a time on the original 28.5 s timeline to the spec's timeline."""
    k = speeds(spec)
    o = n = 0.0
    for b, s in zip(BASE, k):
        if t < o + b:
            return n + (t - o) / s
        o += b; n += b / s
    return n + (t - o)
