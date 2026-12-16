#!/usr/bin/env python3
"""P4 arm A — Claude-written city-ambience synth (numpy/scipy), 24 s stereo 44.1 kHz, seamless loops by construction:
beds are circular-FFT-shaped noise (periodic in the loop length), slow modulations use integer multiples of 1/T, events wrap around the end.
Deterministic (fixed seeds). Writes raw/A-<scene>.wav and outputs/A/<scene>.ogg (libvorbis q4 via ffmpeg).
Usage: python3 gen/synth_a.py"""
import subprocess, wave
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
SR, T = 44100, 24.0; N = int(SR * T); t = np.arange(N) / SR

def shaped(rng, lo, hi, tilt=0.0, n=N):
    """Periodic noise: random-phase spectrum with a smooth band [lo, hi] Hz and 1/f^tilt slope."""
    f = np.fft.rfftfreq(n, 1 / SR); mag = np.zeros_like(f); band = (f > lo) & (f < hi)
    mag[band] = (f[band] / max(lo, 1)) ** (-tilt)
    edge = 0.15 * (hi - lo) + 1; mag *= 1 / (1 + np.exp(-(f - lo) / (edge * .3))) * 1 / (1 + np.exp((f - hi) / (edge * .3)))
    spec = mag * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f))); x = np.fft.irfft(spec, n); return x / (np.abs(x).max() + 1e-9)

def slow_mod(rng, depth, kmin=1, kmax=6):
    """Loop-safe amplitude modulation: sines at integer multiples of 1/T."""
    m = np.zeros(N)
    for k in rng.integers(kmin, kmax + 1, 4): m += rng.uniform(.5, 1) * np.sin(2 * np.pi * k * t / T + rng.uniform(0, 6.28))
    m /= np.abs(m).max(); return 1 + depth * m

def add(buf, ev, t0, pan=0.0):
    """Add a mono event to a stereo buffer at t0 seconds, wrapping around the end; pan in [-1, 1] (equal power)."""
    i0 = int(t0 * SR); ev = np.asarray(ev); g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)])
    idx = (np.arange(len(ev)) + i0) % N
    for c in (0, 1): np.add.at(buf[c], idx, ev * g[c])

def add_moving(buf, ev, t0, pan0, pan1):
    i0 = int(t0 * SR); idx = (np.arange(len(ev)) + i0) % N; p = np.linspace(pan0, pan1, len(ev))
    buf[0][idx] += ev * np.cos((p + 1) * np.pi / 4); buf[1][idx] += ev * np.sin((p + 1) * np.pi / 4)

def lowpass(x, fc, order=2):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def bandpass(x, lo, hi):
    from scipy.signal import butter, sosfilt
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def hann(n, p=1.0): return np.hanning(n) ** p
def reverb(x, rng, rt=0.8, mix=0.3):
    ir_n = int(rt * SR); ir = rng.standard_normal(ir_n) * np.exp(-6.9 * np.arange(ir_n) / ir_n)
    return x + mix * np.fft.irfft(np.fft.rfft(x, N + ir_n) * np.fft.rfft(ir, N + ir_n))[:len(x)] if False else x   # (circular reverb handled in finish())

def finish(buf, rng, reverb_rt=0.0, reverb_mix=0.0, rms_db=-23.0):
    if reverb_mix > 0:                                                    # circular convolution keeps the loop seamless
        n = int(reverb_rt * SR); ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n); ir = np.pad(ir, (0, N - n)) if n < N else ir[:N]
        for c in (0, 1): buf[c] = buf[c] + reverb_mix * np.fft.irfft(np.fft.rfft(buf[c]) * np.fft.rfft(ir), N) * (1 / np.sqrt(n))
    rms = np.sqrt((buf ** 2).mean()); buf = buf * (10 ** (rms_db / 20) / rms); pk = np.abs(buf).max()
    return buf * (0.89 / pk) if pk > 0.89 else buf

def street_traffic():
    rng = np.random.default_rng(11); buf = np.zeros((2, N))
    bed = shaped(rng, 50, 900, 1.0) * 0.55 * slow_mod(rng, .25) + shaped(rng, 900, 6000, 0.5) * 0.10 * slow_mod(rng, .35)
    hum = (np.sin(2 * np.pi * 48 * t) + .5 * np.sin(2 * np.pi * 96 * t + 1)) * 0.05 * slow_mod(rng, .3)
    for c in (0, 1): buf[c] += bed * (1 - .1 * c) + hum
    for k in range(9):                                                    # cars and buses passing, pan sweeping
        dur = rng.uniform(3.0, 5.5); n = int(dur * SR); env = hann(n, 1.6); tt = np.arange(n) / SR
        tyre = bandpass(rng.standard_normal(n), 300, 3200) * env * rng.uniform(.5, .9)
        f0 = rng.uniform(60, 110); glide = f0 * (1 + .10 * np.tanh(3 * (.5 - tt / dur)))             # Doppler-ish drop
        eng = lowpass(((2 * ((np.cumsum(glide) / SR) % 1) - 1)), 500) * env * rng.uniform(.25, .5)
        d = rng.choice([-1, 1]); add_moving(buf, (tyre + eng) * (0.8 if k % 3 else 1.3), (k * T / 9 + rng.uniform(-.8, .8)) % T, -.85 * d, .85 * d)
    return finish(buf, rng, 0.35, 0.10)

def ubahn():
    rng = np.random.default_rng(23); buf = np.zeros((2, N))
    bed = shaped(rng, 25, 220, 1.5) * 0.45 * slow_mod(rng, .15) + shaped(rng, 3000, 9000, 0.3) * 0.015
    for c in (0, 1): buf[c] += bed
    def sm(x): return x * x * (3 - 2 * x)
    # approach 3-10 s: rising rumble + wheel clatter, squeal 8.2-11.5 s, hiss 10-14 s, beeps 14.5-17.5 s, departure 18-23.5 s
    n = int(8 * SR); tt = np.arange(n) / SR; rise = sm(np.clip(tt / 7, 0, 1))
    add(buf, shaped(rng, 40, 450, 0.8, n) * rise * 0.9 + bandpass(rng.standard_normal(n), 800, 4000) * rise ** 2 * 0.12, 3.0, -.2)
    clat = np.zeros(n); pos = 0.0
    while pos < n:                                                        # wheel-joint clicks, rate rising 8 -> 24 Hz
        rate = 8 + 16 * rise[min(int(pos), n - 1)]; k = int(.03 * SR); click = np.sin(2 * np.pi * 260 * np.arange(k) / SR) * np.exp(-np.arange(k) / (.004 * SR))
        a = int(pos); clat[a:a + k] += click[:max(0, min(k, n - a))] * rise[min(a, n - 1)] * .5; pos += SR / rate
    add(buf, clat, 3.0, -.2)
    m = int(3.4 * SR); tm = np.arange(m) / SR; sw = 2300 - 650 * sm(tm / 3.4); squeal = np.sin(2 * np.pi * np.cumsum(sw) / SR + 3 * np.sin(2 * np.pi * 7 * tm)) * hann(m, 1.2) * 0.10
    add(buf, squeal + .4 * np.roll(squeal, 12) * 0.5, 8.2, 0.1)
    h = int(4 * SR); hiss = bandpass(rng.standard_normal(h), 3500, 10000) * hann(h, .6) * np.exp(-np.arange(h) / (1.6 * SR)) * 0.25; add(buf, hiss, 10.0, .2)
    for i in range(3):
        b = int(.22 * SR); tb = np.arange(b) / SR; beep = np.sin(2 * np.pi * 1180 * tb) * np.minimum(1, tb * 200) * np.minimum(1, (b / SR - tb) * 200) * .22; add(buf, beep, 14.6 + i * .55, .4)
    th = int(.35 * SR); add(buf, lowpass(rng.standard_normal(th), 160) * np.exp(-np.arange(th) / (.09 * SR)) * .8, 17.7, .3)
    d = int(5.4 * SR); td = np.arange(d) / SR; env = (sm(np.clip(td / 1.6, 0, 1)) * (1 - sm(np.clip((td - 1.6) / 3.8, 0, 1)))) ** 1.0
    add(buf, lowpass(shaped(rng, 40, 600, 0.8, d), 500) * env * .85 + bandpass(rng.standard_normal(d), 700, 3500) * env ** 2 * .10, 18.0, .25)
    return finish(buf, rng, 1.8, 0.35)

def horns():
    rng = np.random.default_rng(37); buf = np.zeros((2, N))
    bed = shaped(rng, 60, 1000, 1.0) * 0.35 * slow_mod(rng, .35) + shaped(rng, 1000, 5000, .6) * 0.04
    for c in (0, 1): buf[c] += bed
    def horn(f1, f2, dur):
        n = int(dur * SR); tt = np.arange(n) / SR; env = np.minimum(1, tt * 120) * np.minimum(1, (dur - tt) * 40)
        w = lambda f: sum(np.sin(2 * np.pi * f * k * tt) / k for k in (1, 3, 5, 7))
        return lowpass((w(f1) + w(f2)) * env * .25, 3200)
    for t0, f1, f2, dur, pan in [(2.8, 415, 523, .9, -.5), (9.6, 392, 494, .5, .6), (10.4, 392, 494, .7, .6), (16.4, 440, 554, 1.1, -.2), (20.7, 370, 466, .45, .5)]:
        add(buf, horn(f1, f2, dur) * rng.uniform(.5, .9), t0, pan)
    for k in range(3):                                                    # slow passing swells
        n = int(5 * SR); add(buf, bandpass(rng.standard_normal(n), 200, 2000) * hann(n, 2) * .12, (k * 8 + rng.uniform(0, 3)) % T, rng.uniform(-.7, .7))
    return finish(buf, rng, 1.4, 0.45)

def crowd_cafe():
    rng = np.random.default_rng(41); buf = np.zeros((2, N))
    bed = shaped(rng, 60, 700, 1.0) * 0.18 * slow_mod(rng, .3)
    for c in (0, 1): buf[c] += bed
    for v in range(16):                                                   # babble: formant-shaped noise gated in syllables
        f1, f2 = rng.uniform(450, 800), rng.uniform(1100, 2400); sp = np.fft.rfftfreq(N, 1 / SR)
        vf = (np.exp(-((sp - f1) / 180) ** 2) + .6 * np.exp(-((sp - f2) / 350) ** 2) + .1 * np.exp(-((sp - 3200) / 700) ** 2)) * np.exp(1j * rng.uniform(0, 6.28, len(sp)))
        voice = np.fft.irfft(vf, N); voice /= np.abs(voice).max()
        gate = np.zeros(N); pos = rng.uniform(0, 2)
        while pos < T:
            dur = rng.uniform(.35, 1.4); a = int(pos * SR); n = int(dur * SR); syl = .6 + .4 * np.abs(np.sin(2 * np.pi * rng.uniform(3, 5.5) * np.arange(n) / SR))
            idx = (np.arange(n) + a) % N; gate[idx] += hann(n, .5) * syl; pos += dur + rng.uniform(.2, 2.2)
        v_sig = voice * np.minimum(gate, 1) * rng.uniform(.06, .14); p = rng.uniform(-.9, .9); buf[0] += v_sig * np.cos((p + 1) * np.pi / 4); buf[1] += v_sig * np.sin((p + 1) * np.pi / 4)
    for _ in range(14):                                                   # cutlery / glass clinks
        f = rng.uniform(3000, 5800); n = int(.35 * SR); tc = np.arange(n) / SR
        ev = (np.sin(2 * np.pi * f * tc) + .5 * np.sin(2 * np.pi * f * 1.59 * tc + 1) + .25 * np.sin(2 * np.pi * f * 2.3 * tc)) * np.exp(-tc / .05) * rng.uniform(.015, .05)
        add(buf, ev, rng.uniform(0, T), rng.uniform(-.8, .8))
    for _ in range(3):
        n = int(.4 * SR); add(buf, bandpass(rng.standard_normal(n), 900, 2800) * hann(n, .7) * .05, rng.uniform(0, T), rng.uniform(-.8, .8))
    return finish(buf, rng, .5, 0.18)

SCENES = {"street_traffic": street_traffic, "ubahn": ubahn, "horns": horns, "crowd_cafe": crowd_cafe}

def write_wav(path, x):
    pcm = (np.clip(x.T, -1, 1) * 32767).astype('<i2')
    with wave.open(str(path), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    (ROOT / "raw").mkdir(exist_ok=True); (ROOT / "outputs" / "A").mkdir(parents=True, exist_ok=True)
    for name, fn in SCENES.items():
        wav = ROOT / "raw" / f"A-{name}.wav"; write_wav(wav, fn())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-c:a", "libvorbis", "-q:a", "4", str(ROOT / "outputs" / "A" / f"{name}.ogg")], check=True); print("wrote", name)
