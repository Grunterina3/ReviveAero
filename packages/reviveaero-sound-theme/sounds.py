#!/usr/bin/env python3
"""Synthesize the ReviveAero sound theme: glassy, watery chimes.

Every sound is generated here from scratch (no samples): glass bells with
inharmonic partials, rising water-drop "bloops", shimmering chime clusters,
and a generated stereo reverb. Output follows the freedesktop sound theme
spec (Ogg Vorbis .oga in stereo/).

usage: sounds.py build [--wav]          (writes build/ReviveAero/{index.theme,stereo/*.oga})
       sounds.py OUTDIR [--wav]
Needs numpy, and oggenc (vorbis-tools) unless --wav.
"""
import pathlib, subprocess, sys, wave
import numpy as np

SR = 48000
OUT = pathlib.Path("build" if sys.argv[1] == "build" else sys.argv[1]) / "ReviveAero"
WAV_ONLY = "--wav" in sys.argv
rng = np.random.default_rng(20261220)


def note(n):
    """MIDI note number -> Hz."""
    return 440.0 * 2 ** ((n - 69) / 12)


def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def glass_bell(f, dur=2.5, amp=0.5, bright=1.0, decay=1.4):
    """Glass/vibraphone-like bell: inharmonic partials, each decaying faster
    the higher it is, with a soft mallet attack."""
    t = t_axis(dur)
    ratios = [1.0, 2.0, 2.76, 4.07, 5.40, 8.93]
    amps = [1.0, 0.35, 0.45 * bright, 0.18 * bright, 0.22 * bright, 0.08 * bright]
    y = np.zeros_like(t)
    for r, a in zip(ratios, amps):
        if f * r > SR * 0.45:
            continue
        d = decay / (1 + 0.55 * (r - 1))
        y += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6.28)) * np.exp(-t / d)
    attack = 1 - np.exp(-t / 0.0025)
    # a tiny "tink" of noise at the strike
    tink = rng.standard_normal(len(t)) * np.exp(-t / 0.004) * 0.08
    return tail_fade(amp * (y * attack + tink) / sum(amps))


def droplet(f0=700, f1=1500, dur=0.18, amp=0.45):
    """Water drop: a sine whose pitch rises quickly (the resonating bubble)."""
    t = t_axis(dur)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / (dur * 0.35)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.002)) * np.exp(-t / (dur * 0.35))
    return tail_fade(amp * np.sin(ph) * env, 0.2)


def bloop_down(f0=1400, f1=500, dur=0.22, amp=0.4):
    t = t_axis(dur)
    f = f1 + (f0 - f1) * np.exp(-t / (dur * 0.3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return tail_fade(amp * np.sin(ph) * (1 - np.exp(-t / 0.002)) * np.exp(-t / (dur * 0.4)), 0.2)


def shimmer(dur=2.0, n=14, lo=84, hi=100, amp=0.12, spread=1.2):
    """Wind-chime cluster: many tiny high bells scattered in time."""
    out = np.zeros(int(dur * SR))
    for _ in range(n):
        start = rng.uniform(0, spread)
        b = glass_bell(note(rng.integers(lo, hi)), dur=0.9, amp=amp * rng.uniform(0.4, 1), bright=0.6, decay=0.35)
        place(out, b, start)
    return out


def pad(freqs, dur=3.0, amp=0.12):
    """Soft airy pad: detuned sines with slow swell, for the startup chime."""
    t = t_axis(dur)
    y = np.zeros_like(t)
    for f in freqs:
        for det in (-0.25, 0.25):
            y += np.sin(2 * np.pi * f * (1 + det / 100) * t + rng.uniform(0, 6.28))
    env = np.minimum(1, t / (dur * 0.35)) * np.exp(-np.maximum(0, t - dur * 0.35) / (dur * 0.3))
    return tail_fade(amp * y * env / (2 * len(freqs)), 0.2)


def tail_fade(y, frac=0.3):
    """Raised-cosine fade over the last part of a note so nothing is cut off."""
    n = max(1, int(len(y) * frac))
    y = y.copy()
    y[-n:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, n)))
    return y


def place(buf, sig, start):
    i = int(start * SR)
    n = min(len(sig), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sig[:n]


def stereo(sig, pan=0.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([sig * l, sig * r], axis=1)


def reverb(st, wet=0.28, length=1.8):
    """Convolution with a generated stereo impulse: decaying, darkening noise."""
    n = int(length * SR)
    t = np.arange(n) / SR
    irs = []
    for ch in range(2):
        noise = rng.standard_normal(n) * np.exp(-t / (length / 5.5))
        # one-pole lowpass whose cutoff falls over time: brighter early, darker tail
        k = np.exp(-2 * np.pi * (9000 * np.exp(-t / 0.5) + 1200) / SR)
        y = np.empty(n); acc = 0.0
        for i in range(0, n, 64):           # piecewise-constant coefficient per block
            kk = k[i]
            seg = noise[i:i + 64]
            out = np.empty_like(seg)
            for j, v in enumerate(seg):
                acc = kk * acc + (1 - kk) * v
                out[j] = acc
            y[i:i + 64] = out
        y[:int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))   # pre-delay feel
        irs.append(y / np.sqrt(np.sum(y ** 2)))
    L = len(st) + n
    out = np.zeros((L, 2))
    F = 1 << (L - 1).bit_length()
    for ch in range(2):
        a = np.fft.rfft(st[:, ch], F); b = np.fft.rfft(irs[ch], F)
        out[:, ch] = np.fft.irfft(a * b, F)[:L]
    dry = np.zeros((L, 2)); dry[:len(st)] = st
    return dry * (1 - wet * 0.5) + out * wet


def finalize(st, peak_db=-3.0, tail=0.05):
    peak = np.max(np.abs(st)) + 1e-9
    st = st / peak * 10 ** (peak_db / 20)
    # trim silence at the end, then fade
    thr = 10 ** (-60 / 20)
    idx = np.nonzero(np.max(np.abs(st), axis=1) > thr)[0]
    st = st[: (idx[-1] + 1) if len(idx) else len(st)]
    f = int(tail * SR)
    st[-f:] *= np.linspace(1, 0, f)[:, None]
    return st


def mix(dur, events):
    """events: (start, mono signal, pan)."""
    buf = np.zeros((int(dur * SR), 2))
    for start, sig, pan in events:
        s = stereo(sig, pan)
        i = int(start * SR); n = min(len(s), len(buf) - i)
        chunk = s[:n].copy()
        if n < len(s):
            f = min(n, int(0.04 * SR))
            chunk[-f:] *= np.linspace(1, 0, f)[:, None]
        buf[i:i + n] += chunk
    return buf


# ------------------------------------------------------------- the sounds --
def startup():
    """Startup/login chime: an E-major-9 arpeggio of glass bells rising out of
    an airy pad, with droplets and a chime shimmer at the top."""
    E = 64
    arp = [E, E + 4, E + 7, E + 11, E + 14, E + 19]            # E G# B D# F# B
    ev = [(0.0, pad([note(E - 12), note(E - 5), note(E + 4), note(E + 11)], dur=4.2, amp=0.5), 0.0)]
    for i, n in enumerate(arp):
        ev.append((0.18 + i * 0.16, glass_bell(note(n), dur=3.0, amp=0.42, decay=1.6), -0.5 + i * 0.2))
    ev.append((0.10, droplet(500, 1100, 0.2, 0.25), -0.3))
    ev.append((0.62, droplet(800, 1700, 0.16, 0.2), 0.4))
    ev.append((1.05, shimmer(2.6, n=18, lo=86, hi=103, amp=0.10, spread=1.4), 0.0))
    ev.append((1.10, glass_bell(note(E + 24), dur=2.5, amp=0.25, decay=1.4), 0.1))
    return reverb(mix(4.6, ev), wet=0.32, length=2.2)


def logout():
    E = 64
    ev = [(i * 0.17, glass_bell(note(n), dur=2.2, amp=0.42, decay=1.2), 0.4 - i * 0.3)
          for i, n in enumerate([E + 19, E + 11, E + 7, E])]
    ev.append((0.0, pad([note(E - 12), note(E + 7)], dur=2.4, amp=0.3), 0))
    ev.append((0.55, bloop_down(1200, 520, 0.25, 0.22), -0.2))
    return reverb(mix(2.8, ev), wet=0.3)


def notification():
    ev = [(0.0, glass_bell(note(83), dur=1.2, amp=0.45, decay=0.7), -0.2),
          (0.11, glass_bell(note(88), dur=1.4, amp=0.5, decay=0.8), 0.2),
          (0.02, droplet(900, 1900, 0.14, 0.22), 0.0)]
    return reverb(mix(1.6, ev), wet=0.25, length=1.2)


def information():
    ev = [(0.0, glass_bell(note(81), dur=1.4, amp=0.5, decay=0.9), 0.0),
          (0.0, droplet(700, 1400, 0.16, 0.25), 0.1)]
    return reverb(mix(1.6, ev), wet=0.25, length=1.2)


def question():
    ev = [(0.0, droplet(600, 1300, 0.16, 0.3), -0.1),
          (0.10, glass_bell(note(79), dur=1.0, amp=0.4, decay=0.6), -0.1),
          (0.24, glass_bell(note(86), dur=1.3, amp=0.45, decay=0.8), 0.15)]
    return reverb(mix(1.7, ev), wet=0.25, length=1.2)


def warning():
    ev = [(0.0, glass_bell(note(76), dur=1.2, amp=0.5, decay=0.7), -0.15),
          (0.20, glass_bell(note(76), dur=1.4, amp=0.45, decay=0.8), 0.15)]
    return reverb(mix(1.8, ev), wet=0.25, length=1.2)


def error():
    ev = [(0.0, glass_bell(note(79), dur=1.2, amp=0.5, decay=0.6, bright=1.3), -0.1),
          (0.14, glass_bell(note(73), dur=1.6, amp=0.55, decay=0.9, bright=1.3), 0.1),
          (0.10, bloop_down(900, 300, 0.3, 0.3), 0.0)]
    return reverb(mix(2.0, ev), wet=0.25, length=1.3)


def complete():
    ev = [(i * 0.09, glass_bell(note(n), dur=1.3, amp=0.4, decay=0.8), -0.3 + i * 0.3) for i, n in enumerate([76, 83, 88])]
    ev.append((0.25, shimmer(1.4, n=8, lo=90, hi=101, amp=0.08, spread=0.5), 0))
    return reverb(mix(1.9, ev), wet=0.28, length=1.4)


def bell():
    return reverb(mix(0.7, [(0.0, glass_bell(note(84), dur=0.6, amp=0.5, decay=0.25), 0)]), wet=0.18, length=0.6)


def device(added=True):
    a, b = (0.0, 0.12)
    ev = [(a, droplet(500, 1000, 0.16, 0.4) if added else bloop_down(1300, 700, 0.18, 0.4), 0),
          (b, droplet(800, 1600, 0.16, 0.4) if added else bloop_down(900, 420, 0.2, 0.4), 0),
          (0.05, glass_bell(note(84 if added else 76), dur=0.9, amp=0.25, decay=0.5), 0)]
    return reverb(mix(1.2, ev), wet=0.22, length=1.0)


def trash_empty():
    t = t_axis(0.8)
    noise = rng.standard_normal(len(t))
    # swoosh: band of noise whose brightness sweeps down
    y = np.zeros_like(t); a1 = a2 = 0.0
    for i, v in enumerate(noise):
        k = 0.985 - 0.12 * np.exp(-t[i] / 0.2)
        a1 = k * a1 + (1 - k) * v
        a2 = k * a2 + (1 - k) * a1
        y[i] = a2
    y *= np.sin(np.pi * np.minimum(t / 0.6, 1)) * 6.0
    ev = [(0.0, y, 0.0)] + [(0.25 + 0.07 * i, droplet(500 + 120 * i, 1200 + 150 * i, 0.12, 0.25), -0.4 + 0.25 * i) for i in range(4)]
    return reverb(mix(1.3, ev), wet=0.25, length=1.0)


def volume_tick():
    return reverb(mix(0.35, [(0.0, droplet(900, 1700, 0.1, 0.5), 0)]), wet=0.12, length=0.4)


def battery_low():
    ev = [(0.0, glass_bell(note(69), dur=1.2, amp=0.5, decay=0.6), 0), (0.3, glass_bell(note(64), dur=1.5, amp=0.5, decay=0.8), 0)]
    return reverb(mix(2.0, ev), wet=0.25)


def screen_capture():
    t = t_axis(0.08)
    click = rng.standard_normal(len(t)) * np.exp(-t / 0.008) * 0.6
    ev = [(0.0, click, 0), (0.06, click * 0.7, 0), (0.02, glass_bell(note(91), dur=0.6, amp=0.25, decay=0.3), 0)]
    return reverb(mix(0.8, ev), wet=0.18, length=0.6)


SOUNDS = {
    "desktop-login": startup, "service-login": startup, "system-ready": startup,
    "desktop-logout": logout, "service-logout": logout, "system-shutdown": logout,
    "message-new-instant": notification, "message": notification, "message-new-email": notification,
    "dialog-information": information, "dialog-question": question, "dialog-warning": warning,
    "dialog-error": error, "complete": complete, "bell": bell, "bell-window-system": bell,
    "device-added": lambda: device(True), "device-removed": lambda: device(False),
    "power-plug": lambda: device(True), "power-unplug": lambda: device(False),
    "trash-empty": trash_empty, "audio-volume-change": volume_tick, "battery-low": battery_low,
    "battery-caution": battery_low, "screen-capture": screen_capture, "camera-shutter": screen_capture,
}


def write_wav(path, st):
    data = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


def main():
    d = OUT / "stereo"
    d.mkdir(parents=True, exist_ok=True)
    first = {}
    for name, fn in SOUNDS.items():
        out = d / f"{name}.{'wav' if WAV_ONLY else 'oga'}"
        if out.is_symlink() or out.exists():
            out.unlink()
        if fn in first:                       # same sound under another name: symlink
            out.symlink_to(first[fn].name)
            continue
        st = finalize(fn())
        wav = d / f"{name}.wav"
        write_wav(wav, st)
        if not WAV_ONLY:
            subprocess.run(["oggenc", "-Q", "-q", "5", "--serial", "1", "-o", str(out), str(wav)], check=True)
            wav.unlink()
        first[fn] = out
    (OUT / "index.theme").write_text(
        "[Sound Theme]\nName=ReviveAero\nComment=Glassy, watery chimes\nInherits=freedesktop\nDirectories=stereo\n\n"
        "[stereo]\nOutputProfile=stereo\n")
    print(f"sounds: {len(SOUNDS)} -> {d}")


if __name__ == "__main__":
    main()
