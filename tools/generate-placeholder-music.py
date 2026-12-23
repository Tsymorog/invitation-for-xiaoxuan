#!/usr/bin/env python3
"""Generate the original, loopable place-holder dinner music.

Usage:
    python -m pip install numpy lameenc
    python tools/generate-placeholder-music.py

Writes tools/placeholder-music-generated.mp3 (60 s, 44.1 kHz stereo, 160 kbps CBR).
It is NOT loaded by the page: background-music.mp3 is now the user-supplied piano
track. This script is kept only as a reproducible reference for the earlier
original placeholder (66 bpm dinner waltz in D major: felt piano, string pad,
celesta glints, stereo room), and never overwrites the current background music.
"""
from pathlib import Path
import math, time
import numpy as np
import lameenc

SR = 44100
BPM = 66
BEATS_PER_BAR = 3
BARS = 22
N = int(round(BARS * BEATS_PER_BAR * 60 / BPM * SR))
BEAT = N / SR / (BARS * BEATS_PER_BAR)
BAR = BEAT * BEATS_PER_BAR
SEED = 20261227

def hz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)

def add_wrap(bus, sig, start_s, pan=0.0, gain=1.0):
    """Add a mono signal to the periodic stereo bus, wrapping its tail."""
    start = int(round(start_s * SR)) % N
    gl = math.sqrt(1.0 - pan) * gain
    gr = math.sqrt(1.0 + pan) * gain
    pos = 0
    n = len(sig)
    while pos < n:
        take = min(n - pos, N - start)
        seg = sig[pos:pos + take]
        bus[start:start + take, 0] += seg * gl
        bus[start:start + take, 1] += seg * gr
        pos += take
        start = 0

VOICINGS = {
    'Dmaj9':   dict(bass=38, arp=[57, 61, 64, 66, 69], pad=[50, 57, 61, 64, 66]),
    'Bm9':     dict(bass=35, arp=[54, 57, 61, 62, 66], pad=[47, 54, 57, 62, 73]),
    'Gmaj9':   dict(bass=43, arp=[50, 54, 57, 59, 62], pad=[43, 50, 54, 57, 59]),
    'A9sus4':  dict(bass=45, arp=[52, 57, 59, 62, 66], pad=[45, 52, 55, 59, 62]),
    'A9':      dict(bass=45, arp=[52, 55, 61, 64, 69], pad=[45, 52, 55, 61, 64]),
    'F#m9':    dict(bass=42, arp=[54, 57, 61, 64, 68], pad=[42, 49, 57, 61, 68]),
    'Em9':     dict(bass=40, arp=[52, 55, 59, 62, 66], pad=[40, 47, 52, 55, 62, 66]),
    'C#m9':    dict(bass=37, arp=[49, 52, 56, 59, 63], pad=[49, 52, 56, 59, 63]),
}

BAR_CHORDS = [
    'Dmaj9', 'Bm9',
    'Dmaj9', 'Bm9', 'Gmaj9', 'A9sus4', 'F#m9', 'Bm9', 'Em9', 'A9',
    'Dmaj9', 'C#m9', 'Bm9', 'Em9', 'Gmaj9', 'F#m9', 'Em9', 'A9',
    'Dmaj9', 'Bm9', 'Gmaj9', 'A9sus4',
]

# (beat in bar, MIDI note, length in beats, velocity)
MELODY = {
    2:  [(0, 78, 1.25, .62), (1.5, 76, .42, .50), (2.0, 74, .80, .56)],
    3:  [(0, 73, 1.25, .58), (1.5, 71, .42, .50), (2.0, 74, .80, .55)],
    4:  [(0, 71, 1.25, .56), (1.5, 74, .42, .50), (2.0, 78, .80, .60)],
    5:  [(0, 76, 1.90, .60), (2.1, 74, .60, .48)],
    6:  [(0, 73, 1.25, .56), (1.5, 76, .42, .50), (2.0, 78, .80, .60)],
    7:  [(0, 76, 1.25, .58), (1.5, 74, .42, .50), (2.0, 73, .80, .54)],
    8:  [(0, 71, 1.25, .56), (1.5, 74, .42, .50), (2.0, 79, .80, .56)],
    9:  [(0, 76, 1.30, .58), (1.5, 74, .42, .50), (2.0, 73, .80, .54)],
    10: [(0, 81, 1.25, .62), (1.5, 78, .42, .52), (2.0, 76, .80, .56)],
    11: [(0, 76, 1.25, .58), (1.5, 73, .42, .50), (2.0, 71, .80, .52)],
    12: [(0, 78, 1.25, .60), (1.5, 74, .42, .50), (2.0, 73, .80, .54)],
    13: [(0, 79, 1.25, .60), (1.5, 78, .42, .52), (2.0, 76, .80, .55)],
    14: [(0, 74, 1.25, .56), (1.5, 78, .42, .54), (2.0, 81, .80, .58)],
    15: [(0, 81, 1.25, .58), (1.5, 80, .42, .50), (2.0, 78, .80, .55)],
    16: [(0, 76, 1.25, .58), (1.5, 74, .42, .50), (2.0, 71, .80, .54)],
    17: [(0, 76, 1.25, .58), (1.5, 74, .42, .50), (2.0, 73, .80, .54)],
    18: [(0, 78, 1.25, .60), (1.5, 76, .42, .50), (2.0, 74, .80, .56)],
    19: [(0, 74, 1.25, .56), (1.5, 73, .42, .50), (2.0, 71, .80, .52)],
    20: [(0, 71, 1.25, .56), (1.5, 74, .42, .50), (2.0, 78, .80, .58)],
    21: [(0, 76, 1.50, .58), (1.75, 78, .90, .42)],
}

# (bar, beat, MIDI note, velocity, pan)
GLINTS = [
    (0, 1.5, 81, .050, .35), (0, 2.5, 86, .034, -.15),
    (1, 1.5, 78, .026, .20),
    (4, 2.25, 90, .026, .38),
    (9, 2.3, 85, .028, -.30),
    (10, 0.0, 81, .034, .22),
    (13, 0.0, 79, .026, -.20),
    (17, 2.3, 85, .024, .30),
    (18, 0.0, 78, .030, -.18),
    (20, 2.3, 86, .034, .34),
    (21, 1.8, 81, .026, -.22),
]

def synth_piano(midi, vel, hold_beats, local_rng):
    f = hz(midi)
    hold = hold_beats * BEAT
    base_tau = min(4.3, max(1.35, 3.15 * (261.63 / f) ** 0.30))
    release = 0.46 if midi >= 55 else 0.66
    total = min(7.6, hold + release * 3.2 + 0.08)
    n = int(total * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n)
    bright = 0.58 + 0.36 * vel
    inharm = 0.00028 if midi < 62 else 0.00018
    for k in range(1, 11):
        fk = f * k * math.sqrt(1.0 + inharm * k * k)
        if fk > 8500:
            break
        amp = (1.0 / k ** 1.55) * (bright ** (k - 1))
        tau = base_tau / (1.0 + 0.38 * (k - 1)) * (0.86 + 0.24 * vel)
        atk = 0.0045 + 0.0008 * k
        env = (1.0 - np.exp(-t / atk)) * np.exp(-t / tau)
        sig += amp * env * np.sin(2.0 * math.pi * fk * t + local_rng.uniform(0.0, 2.0 * math.pi))
    # A slightly detuned second string adds a soft beating shimmer.
    f2 = f * 1.0013
    for k in range(1, 5):
        fk = f2 * k * math.sqrt(1.0 + inharm * k * k)
        amp = 0.30 * (1.0 / k ** 1.55) * (bright ** (k - 1))
        tau = base_tau / (1.0 + 0.38 * (k - 1)) * (0.82 + 0.20 * vel)
        env = (1.0 - np.exp(-t / 0.006)) * np.exp(-t / tau)
        sig += amp * env * np.sin(2.0 * math.pi * fk * t + local_rng.uniform(0.0, 2.0 * math.pi))
    # Felt hammer: a very short, muffled thump.
    n_h = int(0.075 * SR)
    th = np.arange(n_h) / SR
    hammer = local_rng.standard_normal(n_h)
    for _ in range(2):
        hammer = np.convolve(hammer, np.array([.25, .5, .25]), mode='same')
    sig[:n_h] += hammer * np.exp(-th / 0.012) * 0.011 * vel
    gate = np.ones(n)
    after = t > hold
    gate[after] = np.exp(-(t[after] - hold) / release)
    sig *= gate
    n_fade = min(n, int(0.045 * SR))
    sig[-n_fade:] *= np.linspace(1.0, 0.0, n_fade) ** 2
    return sig * (vel ** 1.32) * 0.15

def add_pad_bar(bus, bar_idx, notes):
    dur = BAR + 1.65
    n = int(dur * SR)
    t = np.arange(n) / SR
    atk, rel = 1.45, 1.85
    env = np.sin(np.clip(t / atk, 0.0, 1.0) * np.pi / 2.0) ** 2
    tail = np.clip((dur - t) / rel, 0.0, 1.0)
    env *= np.sin(tail * np.pi / 2.0) ** 2
    start = bar_idx * BAR - 0.22
    for note in notes:
        f = hz(note)
        layers = [(-5.0, -0.56, 0.3, 0.40), (1.5, 0.0, 1.9, 0.50), (7.0, 0.56, 2.7, 0.40)]
        for cents, pan, phase, weight in layers:
            fl = f * 2.0 ** (cents / 1200.0)
            sig = np.zeros(n)
            for k, h_amp in [(1, 1.0), (2, 0.28), (3, 0.12), (4, 0.055), (5, 0.025)]:
                sig += h_amp * np.sin(2.0 * math.pi * fl * k * t + phase * k + (note % 7) * 0.13)
            sig *= (1.0 + 0.06 * np.sin(2.0 * math.pi * 0.085 * t + phase))
            add_wrap(bus, sig * env * weight * 0.015, start, pan)

def synth_glint(midi, vel, local_rng):
    n = int(3.8 * SR)
    t = np.arange(n) / SR
    f = hz(midi)
    sig = np.zeros(n)
    for k, ratio, amp, tau in [(1, 1.0, 1.0, 1.05), (2, 2.01, .33, .62), (3, 3.02, .13, .42), (4, 4.24, .055, .27), (5, 5.47, .025, .19)]:
        sig += amp * np.exp(-t / tau) * (1 - np.exp(-t / 0.004)) * np.sin(2 * math.pi * f * ratio * t + local_rng.uniform(0, 2 * math.pi))
    sig[-int(0.04 * SR):] *= np.linspace(1, 0, int(0.04 * SR)) ** 2
    return sig * (vel ** 1.2) * 0.16

def circular_conv(sig, ir):
    return np.fft.irfft(np.fft.rfft(sig) * np.fft.rfft(ir, n=N), n=N)

def make_ir(seed=99, seconds=2.9, decay=0.50, pre_delay=0.022):
    local = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    irs = []
    for ch in range(2):
        noise = local.standard_normal(n)
        for _ in range(3):
            noise = np.convolve(noise, np.hanning(11) / np.hanning(11).sum(), mode='same')
        env = np.exp(-t / decay)
        env[:int(pre_delay * SR)] = 0.0
        env *= np.minimum(1.0, (t + .01) / .03)
        ir = noise * env
        ir[-int(.04 * SR):] *= np.linspace(1, 0, int(.04 * SR)) ** 2
        ir /= np.sqrt(np.sum(ir * ir))
        irs.append(ir)
    return irs

def main():
    t0 = time.time()
    piano = np.zeros((N, 2), dtype=np.float64)
    pad = np.zeros((N, 2), dtype=np.float64)
    glints = np.zeros((N, 2), dtype=np.float64)
    local = np.random.default_rng(SEED)

    for b, chord_name in enumerate(BAR_CHORDS):
        v = VOICINGS[chord_name]
        bar_t = b * BAR
        # intro bars are intentionally sparse; other bars flow in gentle eighths
        if b in (0, 1):
            arp_events = [(1.0, 0, .34), (2.0, 2, .28), (2.5, 3, .22)]
        else:
            arp_events = [(1.0, 0, .40), (1.5, 1, .29), (2.0, 2, .35), (2.5, 3, .26)]
        # left-hand bass + a soft octave partner
        for note, vel, beat in [(v['bass'], .46, 0.0), (v['bass'] + 12, .25, 0.035)]:
            jitter = local.normal(0, .006)
            sig = synth_piano(note, vel, 2.0, local)
            add_wrap(piano, sig, bar_t + beat * BEAT + jitter, 0.0)
        for i, (beat, idx, vel) in enumerate(arp_events):
            note = v['arp'][idx]
            jitter = local.normal(0, .010)
            pan = [-.23, .12, .20, -.10][i % 4]
            sig = synth_piano(note, vel + local.normal(0, .018), 1.15, local)
            add_wrap(piano, sig, bar_t + beat * BEAT + jitter, pan)
        # lyrical right-hand line
        for beat, note, durb, vel in MELODY.get(b, []):
            jitter = local.normal(0, .009) - 0.004
            sig = synth_piano(note, vel + local.normal(0, .012), durb + .12, local)
            add_wrap(piano, sig, bar_t + beat * BEAT + jitter, local.uniform(-.10, .08))
        add_pad_bar(pad, b, v['pad'])

    for b, beat, note, vel, pan in GLINTS:
        sig = synth_glint(note, vel, local)
        add_wrap(glints, sig, b * BAR + beat * BEAT, pan)

    def rms(x): return float(np.sqrt(np.mean(x ** 2)))
    print('bus rms  piano %.4f  pad %.4f  glints %.4f' % (rms(piano), rms(pad), rms(glints)))
    mix = piano + pad * 1.0 + glints * 1.0
    print('channel rms L/R  piano %.4f/%.4f  pad %.4f/%.4f  glints %.4f/%.4f  mix %.4f/%.4f' % (rms(piano[:,0]), rms(piano[:,1]), rms(pad[:,0]), rms(pad[:,1]), rms(glints[:,0]), rms(glints[:,1]), rms(mix[:,0]), rms(mix[:,1])))
    irL, irR = make_ir()
    wetL = circular_conv(mix[:, 0], irL)
    wetR = circular_conv(mix[:, 1], irR)
    wet_crossL = circular_conv(mix[:, 1], irL)
    wet_crossR = circular_conv(mix[:, 0], irR)
    wet = np.stack([.86 * wetL + .14 * wet_crossL, .86 * wetR + .14 * wet_crossR], axis=1)
    # The impulse responses are low-passed, so the total-energy normalisation above
    # would amplify music in its lower band. Set the reverb return by music-weighted
    # RMS instead: a gentle, even bed, about 30 % of the dry music level.
    REVERB_LEVEL = 0.30
    wet *= (REVERB_LEVEL * rms(mix)) / rms(wet)
    out = mix + wet
    print('mix+wet channel rms L/R %.4f / %.4f (reverb return %.0f%% of dry)' % (rms(out[:,0]), rms(out[:,1]), REVERB_LEVEL * 100))
    # gentle high-pass to keep the low end refined
    spec = np.fft.rfft(out, axis=0)
    freqs = np.fft.rfftfreq(N, 1.0 / SR)
    hp = np.ones_like(freqs)
    hp[freqs < 20] = 0.0
    hp = np.maximum(hp, np.clip((freqs - 20.0) / 18.0, 0.0, 1.0))
    out = np.fft.irfft(spec * hp[:, None], n=N, axis=0)
    # Balance the two returns after the room, keeping total power unchanged.
    rl, rr = rms(out[:, 0]), rms(out[:, 1])
    mean_r = math.sqrt((rl * rl + rr * rr) / 2.0)
    out[:, 0] *= mean_r / rl
    out[:, 1] *= mean_r / rr
    peak = float(np.max(np.abs(out)))
    print('after reverb channel rms L/R %.4f / %.4f' % (rms(out[:, 0]), rms(out[:, 1])))
    print('pre-master peak %.4f rms %.4f' % (peak, rms(out)))
    out *= 0.90 / peak
    print('normalised channel rms L/R %.4f / %.4f' % (rms(out[:, 0]), rms(out[:, 1])))
    print('final peak %.4f rms %.4f (%.1f dBFS)' % (float(np.max(np.abs(out))), rms(out), 20 * math.log10(rms(out))))
    # loop seam diagnostics
    seam = float(np.max(np.abs(out[0] - out[-1])))
    local_step = float(np.sqrt(np.mean(np.diff(out[:256], axis=0) ** 2)))
    print('loop seam max step %.5f; nearby typical step %.5f' % (seam, local_step))
    pcm = np.clip(out * 32767.0, -32768, 32767).astype('<i2').tobytes()
    enc = lameenc.Encoder()
    enc.set_channels(2)
    enc.set_in_sample_rate(SR)
    enc.set_bit_rate(160)
    enc.set_quality(2)
    mp3 = enc.encode(pcm) + enc.flush()
    dest = Path(__file__).resolve().parent / 'placeholder-music-generated.mp3'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(mp3)
    print('wrote', dest, len(mp3), 'bytes; N', N, 'duration', round(N / SR, 3), 's; elapsed', round(time.time() - t0, 1), 's')

if __name__ == '__main__':
    main()
