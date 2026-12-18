#!/usr/bin/env python3
"""Synthesize the game's sound effects and encode them for the web.

Every effect id the game knows (rotn-src src/content/art-keys.ts SFX) has a recipe here, built from a few
parts: oscillators with pitch sweeps, FM bells, band-limited noise, envelopes and a small room. Nothing is
sampled, so the set has no licence questions and can be re-rendered at will.

Output, per id: game/sfx/<id>.webm (Opus, mono, 48 kHz, 64 kbps) and game/sfx/<id>.m4a (AAC, 96 kbps),
peak-normalised per family so a click sits under a hit, which sits under an explosion. Metadata is stripped.

    python3 tools/sfx_synth.py            # render everything
    python3 tools/sfx_synth.py hit crit   # render some
    python3 tools/sfx_synth.py --wav DIR  # also keep the WAVs for listening

Needs numpy and an ffmpeg with libopus and aac.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import wave

import numpy as np

SR = 48000
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "sfx")
rng = np.random.default_rng(20261218)


# ── parts ────────────────────────────────────────────────────────────────

def t_axis(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def sweep(f0: float, f1: float, dur: float, curve: str = "exp") -> np.ndarray:
    """Instantaneous frequency from f0 to f1."""
    x = np.linspace(0.0, 1.0, int(dur * SR), endpoint=False)
    if curve == "exp" and f0 > 0 and f1 > 0:
        return f0 * (f1 / f0) ** x
    return f0 + (f1 - f0) * x


def osc(freq, dur: float, wave_: str = "sine", phase: float = 0.0) -> np.ndarray:
    n = int(dur * SR)
    f = np.broadcast_to(np.asarray(freq, dtype=float), (n,)) if np.ndim(freq) == 0 else np.asarray(freq)[:n]
    ph = 2 * np.pi * np.cumsum(f) / SR + phase
    if wave_ == "sine":
        return np.sin(ph)
    if wave_ == "tri":
        return 2 / np.pi * np.arcsin(np.sin(ph))
    # Band-limited enough for effects: a few odd/all harmonics, each muted above 18 kHz.
    k_max = 24
    out = np.zeros(n)
    for k in range(1, k_max + 1):
        if wave_ == "square" and k % 2 == 0:
            continue
        mask = (f * k) < 18000
        amp = 1 / k
        out += mask * amp * np.sin(k * ph)
    return out * (0.9 if wave_ == "saw" else 1.1)


def fm(carrier: float, ratio: float, index: float, dur: float, index_decay: float = 4.0) -> np.ndarray:
    """A two-operator FM tone; the index falls away so it starts bright and rings pure (bells, chimes)."""
    t = t_axis(dur)
    mod = np.sin(2 * np.pi * carrier * ratio * t) * index * np.exp(-t * index_decay)
    return np.sin(2 * np.pi * carrier * t + mod)


def noise(dur: float, colour: str = "white") -> np.ndarray:
    n = int(dur * SR)
    w = rng.standard_normal(n)
    if colour == "white":
        return w / 3
    spec = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    spec /= np.sqrt(f) if colour == "pink" else f
    out = np.fft.irfft(spec, n)
    return out / (np.abs(out).max() + 1e-9)


def band(x: np.ndarray, lo: float = 0.0, hi: float = SR / 2, slope: float = 2.0) -> np.ndarray:
    """Zero-phase band filter by FFT magnitude, with soft (Butterworth-like) skirts."""
    n = len(x)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-3
    g = np.ones_like(f)
    if lo > 0:
        g *= 1 / np.sqrt(1 + (lo / f) ** (2 * slope))
    if hi < SR / 2:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * slope))
    return np.fft.irfft(spec * g, n)


def peak_eq(x: np.ndarray, centre: float, q: float, gain_db: float) -> np.ndarray:
    n = len(x)
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR) + 1e-3
    bump = np.exp(-0.5 * (np.log2(f / centre) * q * 2) ** 2)
    return np.fft.irfft(spec * 10 ** (gain_db * bump / 20), n)


def sweep_filter(x: np.ndarray, f0: float, f1: float, kind: str = "lp", chunk: int = 1024) -> np.ndarray:
    """A filter whose cutoff glides from f0 to f1, by overlap-add of windowed chunks."""
    n = len(x)
    hop = chunk // 2
    win = np.hanning(chunk)
    out = np.zeros(n + chunk)
    padded = np.concatenate([x, np.zeros(chunk)])
    frames = max(1, (n + hop - 1) // hop)
    for i in range(frames):
        s = i * hop
        seg = padded[s:s + chunk] * win
        c = f0 * (f1 / f0) ** (i / max(1, frames - 1))
        out[s:s + chunk] += band(seg, hi=c) if kind == "lp" else band(seg, lo=c)
    return out[:n]


def env(dur: float, a: float = 0.005, d: float | None = None, curve: float = 5.0) -> np.ndarray:
    """Attack, then an exponential fall that reaches about -60 dB at the end (or after d seconds)."""
    t = t_axis(dur)
    d = d if d is not None else dur - a
    rise = np.clip(t / max(a, 1e-4), 0, 1)
    fall = np.exp(-np.clip(t - a, 0, None) / max(d, 1e-4) * curve)
    e = rise * fall
    tail = min(len(e), int(0.004 * SR))
    if tail:
        e[-tail:] *= np.linspace(1, 0, tail)
    return e


def adsr(dur: float, a: float, d: float, s: float, r: float) -> np.ndarray:
    t = t_axis(dur)
    e = np.where(t < a, t / max(a, 1e-4), np.where(t < a + d, 1 - (1 - s) * (t - a) / max(d, 1e-4), s))
    rel = dur - r
    e = np.where(t > rel, e * np.clip((dur - t) / max(r, 1e-4), 0, 1), e)
    return e


def fit(x: np.ndarray, dur: float) -> np.ndarray:
    n = int(dur * SR)
    return x[:n] if len(x) >= n else np.concatenate([x, np.zeros(n - len(x))])


def at(x: np.ndarray, offset: float, total: float) -> np.ndarray:
    out = np.zeros(int(total * SR))
    s = int(offset * SR)
    e = min(len(out), s + len(x))
    out[s:e] += x[: e - s]
    return out


def mix(*parts: np.ndarray) -> np.ndarray:
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[: len(p)] += p
    return out


def room(x: np.ndarray, size: float = 0.6, wet: float = 0.18, damp: float = 5000) -> np.ndarray:
    """A short synthetic room: decaying, darkening noise convolved in. Adds its own tail."""
    tail = size * 1.2
    ir = noise(tail) * np.exp(-t_axis(tail) * 6.9 / size)
    ir = band(ir, lo=200, hi=damp)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    y = np.fft.irfft(np.fft.rfft(x, len(x) + len(ir)) * np.fft.rfft(ir, len(x) + len(ir)), len(x) + len(ir))
    dry = np.concatenate([x, np.zeros(len(ir))])
    return dry * (1 - wet) + y * wet * 3


def soft_clip(x: np.ndarray, drive: float = 1.5) -> np.ndarray:
    return np.tanh(x * drive) / np.tanh(drive)


def arp(notes: list[float], step: float, note_dur: float, voice) -> np.ndarray:
    total = step * (len(notes) - 1) + note_dur
    return mix(*[at(voice(f, note_dur), i * step, total) for i, f in enumerate(notes)])


def hz(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


# ── voices ───────────────────────────────────────────────────────────────

def bell(f: float, dur: float, bright: float = 2.0) -> np.ndarray:
    return (fm(f, 3.5, bright, dur, 6) * 0.6 + fm(f * 2.0, 1.0, 0.5, dur, 8) * 0.25) * env(dur, 0.002, curve=6)


def pluck(f: float, dur: float) -> np.ndarray:
    x = osc(f, dur, "saw") * env(dur, 0.002, curve=8)
    return sweep_filter(x, 6000, 400)


def thump(f0: float, f1: float, dur: float) -> np.ndarray:
    return osc(sweep(f0, f1, dur), dur) * env(dur, 0.001, curve=6)


def click(dur: float = 0.012, lo: float = 2000, hi: float = 9000) -> np.ndarray:
    return band(noise(dur), lo, hi) * env(dur, 0.0005, curve=9)


def whoosh(dur: float, f0: float = 400, f1: float = 4000, peak: float = 0.4) -> np.ndarray:
    t = t_axis(dur)
    shape = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    shape = np.where(t / dur < peak, np.sin(np.pi / 2 * t / (dur * peak)), np.cos(np.pi / 2 * (t / dur - peak) / (1 - peak))) ** 2
    return band(sweep_filter(noise(dur, "pink"), f0, f1, "lp"), lo=150) * shape


def metal(f: float, dur: float) -> np.ndarray:
    partials = [1.0, 2.76, 5.40, 8.93, 13.3]
    return sum(osc(f * p, dur) * np.exp(-t_axis(dur) * (6 + 5 * i)) / (1 + i) for i, p in enumerate(partials))


def thud(dur: float = 0.25, f0: float = 160, f1: float = 45) -> np.ndarray:
    body = thump(f0, f1, dur)
    crack = band(noise(0.03), 800, 5000) * env(0.03, 0.0005, curve=8)
    return mix(body, crack * 0.6)


# ── recipes ──────────────────────────────────────────────────────────────

def r_ui_click():
    return mix(click(0.014, 2500, 10000) * 0.7, osc(1800, 0.02) * env(0.02, 0.0005, curve=10) * 0.4)


def r_ui_open():
    d = 0.16
    return mix(osc(sweep(520, 860, d), d, "tri") * env(d, 0.004, curve=5) * 0.6, click(0.01) * 0.3)


def r_ui_close():
    d = 0.14
    return mix(osc(sweep(760, 460, d), d, "tri") * env(d, 0.003, curve=6) * 0.6, click(0.01, 1500, 6000) * 0.3)


def r_ui_tab():
    return mix(click(0.01, 3000, 12000) * 0.5, osc(1320, 0.03) * env(0.03, 0.0005, curve=9) * 0.35)


def r_ui_deny():
    d = 0.22
    a = osc(196, d, "square") * env(d, 0.002, curve=5)
    b = osc(185, d, "square") * env(d, 0.002, curve=5)
    return band((a + b) * 0.4, 150, 2500)


def r_ui_confirm():
    return arp([hz(76), hz(83)], 0.07, 0.3, lambda f, d: bell(f, d, 1.2)) * 0.6


def r_page():
    d = 0.28
    x = band(noise(d, "pink"), 700, 7000)
    t = t_axis(d)
    shape = np.exp(-((t - 0.09) / 0.05) ** 2) + 0.4 * np.exp(-((t - 0.17) / 0.03) ** 2)
    return x * shape


def r_coins():
    total = 0.55
    hits = [mix(metal(f, 0.35)) * g for f, g in [(2400, 1), (2850, 0.8), (3300, 0.7), (2650, 0.6), (3100, 0.5)]]
    return mix(*[at(h, o, total) for h, o in zip(hits, [0, 0.05, 0.11, 0.16, 0.24])]) * 0.4


def r_equip():
    d = 0.4
    clank = metal(620, d) * 0.4 + metal(910, d) * 0.25
    leather = band(noise(0.12, "pink"), 300, 3000) * env(0.12, 0.005, curve=6)
    return mix(at(leather, 0, d), clank * env(d, 0.001, curve=5))


def r_potion():
    total = 0.7
    pop = thump(900, 300, 0.05) * 0.6
    bubbles = mix(*[at(osc(sweep(f, f * 1.8, 0.06), 0.06) * env(0.06, 0.003, curve=5) * 0.35, o, total)
                    for f, o in zip([500, 640, 580, 720, 660, 800], [0.12, 0.2, 0.27, 0.35, 0.42, 0.5])])
    gulp = band(noise(0.25, "pink"), 150, 900) * env(0.25, 0.04, curve=4) * 0.5
    return mix(pop, bubbles, at(gulp, 0.08, total))


def r_craft():
    total = 0.65
    strike = lambda f: mix(metal(f, 0.5) * 0.5, click(0.02, 1500, 9000))
    return room(mix(at(strike(820), 0, total), at(strike(860) * 0.8, 0.22, total), at(strike(800) * 0.6, 0.38, total)), 0.4, 0.15)


def r_enchant():
    d = 1.1
    shimmer = mix(*[bell(hz(n), d, 1.5) * 0.25 for n in (79, 84, 88, 91)])
    t = t_axis(d)
    rise = band(noise(d), 3000, 12000) * (t / d) ** 2 * np.exp(-t * 2) * 0.6
    return room(mix(shimmer * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)), rise), 0.9, 0.3)


def r_level_up():
    notes = [hz(n) for n in (60, 64, 67, 72, 76, 79, 84)]
    run = arp(notes, 0.06, 0.6, lambda f, d: bell(f, d, 1.8) * 0.5 + pluck(f, d) * 0.15)
    chord = mix(*[osc(hz(n), 1.2, "tri") * adsr(1.2, 0.05, 0.3, 0.5, 0.8) * 0.15 for n in (60, 67, 72, 76)])
    return room(mix(run, at(chord, 0.36, 1.6)), 1.0, 0.25)


def r_quest_accept():
    d = 0.5
    paper = r_page() * 0.6
    seal = thump(300, 120, 0.12) * 0.6
    return mix(at(paper, 0, d), at(seal, 0.24, d), at(bell(hz(79), 0.25, 0.8) * 0.25, 0.26, d))


def r_quest_done():
    return room(arp([hz(n) for n in (67, 72, 76, 84)], 0.09, 0.7, lambda f, d: bell(f, d, 1.6) * 0.6), 0.9, 0.25)


def r_achievement():
    fan = arp([hz(n) for n in (72, 79, 84, 88)], 0.08, 0.9, lambda f, d: bell(f, d, 2.2) * 0.5)
    brass = mix(*[band(osc(hz(n), 0.9, "saw"), 100, 3000) * adsr(0.9, 0.04, 0.2, 0.6, 0.5) * 0.12 for n in (60, 64, 67)])
    return room(mix(at(brass, 0.24, 1.3), fan), 1.0, 0.25)


def r_skill_learn():
    d = 0.9
    t = t_axis(d)
    tone = osc(sweep(hz(67), hz(79), d), d, "tri") * adsr(d, 0.15, 0.2, 0.6, 0.4) * 0.35
    glitter = band(noise(d), 5000, 14000) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * env(d, 0.2, curve=4) * 0.3
    return room(mix(tone, glitter, at(bell(hz(84), 0.5) * 0.3, 0.4, d)), 0.8, 0.25)


def r_pickup():
    return arp([hz(81), hz(88)], 0.05, 0.22, lambda f, d: bell(f, d, 1.0) * 0.6)


def r_save():
    return arp([hz(72), hz(79)], 0.12, 0.5, lambda f, d: osc(f, d) * env(d, 0.01, curve=5) * 0.5)


def r_bond():
    d = 1.2
    warm = mix(*[osc(hz(n), d, "tri") * adsr(d, 0.25, 0.3, 0.6, 0.6) * 0.18 for n in (65, 69, 72)])
    return room(mix(warm, at(bell(hz(81), 0.8, 1.0) * 0.3, 0.2, d)), 1.0, 0.3)


def r_step():
    d = 0.09
    return mix(band(noise(d, "pink"), 120, 1800) * env(d, 0.002, curve=7), thump(110, 60, 0.05) * 0.3)


def r_portal():
    d = 1.4
    t = t_axis(d)
    drone = mix(*[osc(f * (1 + 0.004 * np.sin(2 * np.pi * 0.7 * t)), d, "saw") for f in (110, 165.5, 220.7)])
    drone = sweep_filter(drone, 300, 3000) * adsr(d, 0.3, 0.3, 0.7, 0.6) * 0.15
    swirl = whoosh(d, 300, 6000, 0.7) * 0.6
    return room(mix(drone, swirl), 1.2, 0.35)


def r_chest_open():
    d = 0.8
    creak = osc(sweep(180, 260, 0.35) * (1 + 0.05 * np.sin(2 * np.pi * 31 * t_axis(0.35))), 0.35, "saw")
    creak = band(creak, 400, 3000) * env(0.35, 0.05, curve=2) * 0.25
    return mix(at(click(0.02, 800, 5000), 0, d), at(creak, 0.05, d), at(bell(hz(84), 0.5) * 0.3, 0.35, d))


def r_lock_fail():
    d = 0.3
    return mix(click(0.02, 1500, 8000), at(metal(1400, 0.2) * 0.3, 0.06, d), at(click(0.02, 1500, 8000) * 0.8, 0.12, d))


def r_interact():
    return mix(click(0.012, 1500, 6000) * 0.6, osc(880, 0.08) * env(0.08, 0.002, curve=6) * 0.3)


def r_reveal():
    d = 1.0
    return room(mix(whoosh(0.6, 800, 9000, 0.6) * 0.4, at(arp([hz(n) for n in (76, 83, 88)], 0.06, 0.6, lambda f, dd: bell(f, dd) * 0.35), 0.25, d)), 0.9, 0.3)


def r_harvest():
    d = 0.35
    rustle = band(noise(0.25, "pink"), 1000, 8000) * env(0.25, 0.01, curve=4) * 0.6
    snap = click(0.015, 1200, 7000)
    return mix(rustle, at(snap, 0.12, d), at(r_pickup() * 0.4, 0.15, d))


def r_battle_start():
    d = 1.1
    hit = thud(0.6, 120, 40) * 0.8
    brass = mix(*[band(osc(hz(n), 0.8, "saw"), 100, 2400) * adsr(0.8, 0.02, 0.2, 0.5, 0.5) * 0.18 for n in (45, 52, 57)])
    return room(mix(at(whoosh(0.35, 300, 5000, 0.85) * 0.5, 0, d), at(hit, 0.3, d), at(brass, 0.3, d)), 0.9, 0.2)


def r_boss_start():
    d = 2.0
    boom = mix(thud(1.4, 80, 28), band(noise(1.4, "brown"), 20, 300) * env(1.4, 0.005, curve=4))
    tritone = mix(*[band(osc(hz(n), 1.6, "saw"), 60, 1800) * adsr(1.6, 0.05, 0.4, 0.6, 0.8) * 0.15 for n in (33, 39, 45)])
    return room(soft_clip(mix(boom, at(tritone, 0.05, d)), 1.4), 1.4, 0.25)


def r_turn():
    return osc(hz(84), 0.12) * env(0.12, 0.002, curve=7) * 0.4


def r_slash():
    d = 0.3
    swish = whoosh(d, 1500, 9000, 0.35) * 0.9
    ring = metal(2200, 0.25) * 0.15
    return mix(swish, at(ring, 0.07, d))


def r_hit():
    return soft_clip(mix(thud(0.22, 180, 55), band(noise(0.06, "pink"), 400, 4000) * env(0.06, 0.001, curve=6) * 0.7), 1.3)


def r_hit_heavy():
    d = 0.5
    return room(soft_clip(mix(thud(0.45, 140, 35) * 1.2, band(noise(0.12, "pink"), 200, 3000) * env(0.12, 0.001, curve=5)), 1.8), 0.5, 0.15)


def r_crit():
    d = 0.6
    return room(mix(r_hit() * 0.9, at(metal(1900, 0.5) * 0.4 + bell(hz(91), 0.5, 3) * 0.3, 0.01, d)), 0.6, 0.2)


def r_miss():
    return whoosh(0.28, 600, 3000, 0.45) * 0.6


def r_block():
    d = 0.4
    return mix(metal(540, d) * 0.5, metal(780, d) * 0.3, click(0.02, 2000, 10000) * 0.8, thump(200, 90, 0.08) * 0.4)


def r_heal():
    d = 1.0
    t = t_axis(d)
    pad = mix(*[osc(hz(n), d) * adsr(d, 0.15, 0.3, 0.6, 0.5) * 0.18 for n in (72, 76, 79)])
    sparkle = arp([hz(n) for n in (84, 88, 91, 96)], 0.08, 0.5, lambda f, dd: bell(f, dd, 1.2) * 0.25)
    return room(mix(pad * (1 + 0.15 * np.sin(2 * np.pi * 5 * t)), at(sparkle, 0.1, d)), 1.0, 0.3)


def r_buff():
    d = 0.8
    rise = osc(sweep(hz(60), hz(72), 0.5), 0.5, "saw")
    rise = sweep_filter(rise, 500, 5000) * adsr(0.5, 0.05, 0.1, 0.8, 0.2) * 0.2
    return room(mix(rise, at(bell(hz(79), 0.5) * 0.35 + bell(hz(84), 0.5) * 0.25, 0.4, d)), 0.8, 0.25)


def r_debuff():
    d = 0.8
    fall = osc(sweep(hz(67), hz(55), 0.6), 0.6, "saw") + osc(sweep(hz(67.4), hz(55.4), 0.6), 0.6, "saw")
    fall = sweep_filter(fall, 3000, 400) * adsr(0.6, 0.02, 0.2, 0.7, 0.3) * 0.15
    murk = band(noise(0.7, "brown"), 80, 600) * env(0.7, 0.1, curve=3) * 0.4
    return room(mix(fall, murk), 0.8, 0.2)


def r_stun():
    d = 0.9
    t = t_axis(d)
    tweet = mix(*[at(osc(hz(n) * (1 + 0.03 * np.sin(2 * np.pi * 18 * t_axis(0.15))), 0.15) * env(0.15, 0.01, curve=4) * 0.25, o, d)
                  for n, o in [(91, 0.1), (88, 0.3), (91, 0.5), (88, 0.7)]])
    return mix(r_hit() * 0.6, tweet)


def r_trap():
    d = 0.5
    snap = mix(metal(1100, 0.3) * 0.5, click(0.02, 1500, 10000))
    spring = osc(sweep(300, 180, 0.3) * (1 + 0.1 * np.sin(2 * np.pi * 40 * t_axis(0.3))), 0.3, "tri") * env(0.3, 0.002, curve=4) * 0.3
    return mix(snap, at(spring, 0.02, d))


def r_smoke():
    d = 1.0
    puff = band(noise(d, "pink"), 150, 2500) * adsr(d, 0.03, 0.2, 0.4, 0.6) * 0.8
    return room(mix(thump(200, 70, 0.1) * 0.5, puff), 0.9, 0.3)


def r_summon():
    d = 1.4
    t = t_axis(d)
    chord = mix(*[osc(hz(n) * (1 + 0.003 * np.sin(2 * np.pi * (0.9 + i) * t)), d, "saw") for i, n in enumerate((50, 57, 62, 66))])
    chord = sweep_filter(chord, 300, 4500) * adsr(d, 0.4, 0.2, 0.7, 0.6) * 0.1
    return room(mix(chord, whoosh(d, 200, 4000, 0.75) * 0.4, at(thud(0.5, 100, 40) * 0.6, 0.9, d)), 1.3, 0.35)


def r_cast_fire():
    d = 0.9
    roar = band(noise(d, "pink"), 150, 5000) * adsr(d, 0.05, 0.2, 0.6, 0.5)
    crackle = mix(*[at(click(0.008, 2000, 9000) * (0.3 + 0.7 * rng.random()), rng.random() * 0.8, d) for _ in range(28)])
    return room(soft_clip(mix(roar * 0.7, crackle * 0.5, thump(160, 60, 0.15) * 0.5), 1.4), 0.6, 0.15)


def r_cast_water():
    d = 0.9
    splash = band(noise(0.5, "white"), 500, 9000) * env(0.5, 0.005, curve=5) * 0.5
    drops = mix(*[at(osc(sweep(f, f * 2.2, 0.05), 0.05) * env(0.05, 0.002, curve=5) * 0.3, o, d)
                  for f, o in [(700, 0.1), (900, 0.18), (650, 0.27), (1100, 0.33), (800, 0.45)]])
    wash = whoosh(d, 300, 3000, 0.25) * 0.4
    return room(mix(wash, splash, drops), 0.7, 0.2)


def r_cast_earth():
    d = 1.0
    rumble = band(noise(d, "brown"), 25, 220) * adsr(d, 0.05, 0.3, 0.6, 0.5) * 1.2
    crunch = mix(*[at(band(noise(0.05), 300, 3000) * env(0.05, 0.001, curve=6) * 0.5, o, d) for o in (0.05, 0.16, 0.22, 0.4)])
    return room(soft_clip(mix(rumble, crunch, thud(0.5, 90, 30)), 1.5), 0.7, 0.15)


def r_cast_air():
    d = 0.8
    t = t_axis(d)
    gust = whoosh(d, 500, 7000, 0.5)
    whistle = osc(sweep(900, 1500, d) * (1 + 0.02 * np.sin(2 * np.pi * 6 * t)), d) * adsr(d, 0.2, 0.2, 0.4, 0.4) * 0.12
    return room(mix(gust * 0.8, whistle), 0.8, 0.25)


def r_cast_aether():
    d = 1.0
    t = t_axis(d)
    glass = mix(*[fm(hz(n), 1.414, 2.5, d, 3) * env(d, 0.02, curve=4) * 0.2 for n in (79, 86, 93)])
    warble = osc(hz(67) * (1 + 0.01 * np.sin(2 * np.pi * 7 * t)), d, "tri") * adsr(d, 0.1, 0.2, 0.5, 0.5) * 0.2
    return room(mix(glass, warble, band(noise(d), 6000, 15000) * env(d, 0.1, curve=4) * 0.2), 1.1, 0.35)


def r_cast_holy():
    d = 1.3
    choir = mix(*[band(osc(hz(n) * (1 + 0.004 * np.sin(2 * np.pi * (5 + i) * t_axis(d))), d, "saw"), 300, 3500) * adsr(d, 0.2, 0.2, 0.7, 0.6) * 0.09
                  for i, n in enumerate((72, 76, 79, 84))])
    choir = peak_eq(choir, 900, 1.0, 6)
    return room(mix(choir, at(bell(hz(96), 0.8) * 0.3, 0.15, d)), 1.3, 0.4)


def r_cast_dark():
    d = 1.2
    t = t_axis(d)
    growl = mix(osc(hz(33) * (1 + 0.05 * np.sin(2 * np.pi * 11 * t)), d, "saw"), osc(hz(39), d, "saw") * 0.7)
    growl = band(growl, 40, 900) * adsr(d, 0.15, 0.3, 0.6, 0.5) * 0.25
    hiss = band(noise(d), 2000, 7000) * env(d, 0.3, curve=3) * 0.15
    rev = whoosh(0.7, 4000, 300, 0.9) * 0.3
    return room(soft_clip(mix(growl, hiss, rev), 1.6), 1.0, 0.3)


def r_windup():
    d = 0.9
    t = t_axis(d)
    rise = osc(sweep(90, 420, d), d, "saw") + osc(sweep(91, 424, d), d, "saw")
    rise = sweep_filter(rise, 300, 4000) * (t / d) ** 1.5 * 0.2
    return mix(rise, whoosh(d, 300, 5000, 0.95) * 0.4)


def r_explosion():
    d = 1.6
    blast = band(noise(d, "brown"), 20, 2500) * env(d, 0.002, curve=5) * 1.3
    crack = band(noise(0.08), 1000, 9000) * env(0.08, 0.0005, curve=6) * 0.6
    debris = mix(*[at(click(0.02, 1500, 7000) * 0.3 * rng.random(), 0.2 + rng.random() * 1.0, d) for _ in range(14)])
    return room(soft_clip(mix(blast, crack, thud(0.9, 70, 25), debris), 2.0), 1.2, 0.2)


def r_enrage():
    d = 1.4
    t = t_axis(d)
    roar = band(noise(d, "pink"), 80, 1500) * adsr(d, 0.1, 0.3, 0.7, 0.5)
    roar *= 1 + 0.5 * np.sin(2 * np.pi * 23 * t)
    snarl = band(osc(sweep(70, 55, d), d, "saw"), 50, 1200) * adsr(d, 0.1, 0.3, 0.7, 0.5) * 0.4
    return room(soft_clip(mix(roar * 0.6, snarl, thud(0.6, 100, 30) * 0.8), 2.0), 1.0, 0.25)


def r_foe_die():
    d = 1.0
    fall = osc(sweep(320, 70, 0.7), 0.7, "tri") * env(0.7, 0.01, curve=3) * 0.4
    dust = band(noise(0.8, "pink"), 300, 6000) * env(0.8, 0.1, curve=4) * 0.4
    return room(mix(fall, at(dust, 0.1, d), at(thud(0.3, 120, 45) * 0.6, 0.5, d)), 0.8, 0.2)


def r_ally_down():
    d = 1.3
    notes = arp([hz(n) for n in (67, 63, 60)], 0.2, 0.8, lambda f, dd: osc(f, dd, "tri") * env(dd, 0.02, curve=4) * 0.3)
    return room(mix(at(thud(0.4, 110, 40) * 0.6, 0, d), at(notes, 0.15, d)), 1.0, 0.3)


def r_flee():
    d = 0.8
    steps = mix(*[at(r_step() * 0.7, o, d) for o in (0, 0.12, 0.24, 0.36)])
    return mix(steps, whoosh(0.6, 500, 5000, 0.4) * 0.5)


def r_win():
    run = arp([hz(n) for n in (60, 64, 67, 72)], 0.1, 0.9, lambda f, d: pluck(f, d) * 0.4 + bell(f, d, 1.2) * 0.3)
    chord = mix(*[osc(hz(n), 1.4, "tri") * adsr(1.4, 0.05, 0.3, 0.5, 0.8) * 0.15 for n in (60, 64, 67, 72, 76)])
    return room(mix(run, at(chord, 0.4, 1.9)), 1.1, 0.25)


def r_lose():
    run = arp([hz(n) for n in (64, 62, 60, 56)], 0.22, 1.2, lambda f, d: osc(f, d, "tri") * env(d, 0.02, curve=3) * 0.3)
    drone = band(osc(hz(40), 2.0, "saw"), 40, 500) * adsr(2.0, 0.3, 0.5, 0.5, 1.0) * 0.2
    return room(mix(run, drone), 1.3, 0.3)


def r_rare_drop():
    d = 1.3
    run = arp([hz(n) for n in (84, 88, 91, 96, 100)], 0.05, 0.9, lambda f, dd: bell(f, dd, 2.5) * 0.3)
    t = t_axis(d)
    shimmer = band(noise(d), 7000, 16000) * env(d, 0.1, curve=4) * (0.5 + 0.5 * np.sin(2 * np.pi * 16 * t)) * 0.25
    return room(mix(run, shimmer, thump(300, 150, 0.1) * 0.3), 1.2, 0.35)


def r_pledge():
    d = 2.2
    chord = mix(*[osc(hz(n), d, "tri") * adsr(d, 0.4, 0.4, 0.6, 1.0) * 0.14 for n in (57, 64, 69, 73, 76)])
    bells = arp([hz(n) for n in (81, 85, 88)], 0.25, 1.4, lambda f, dd: bell(f, dd, 1.2) * 0.3)
    return room(mix(chord, at(bells, 0.3, d)), 1.6, 0.4)


RECIPES = {
    "ui-click": (r_ui_click, "ui"), "ui-open": (r_ui_open, "ui"), "ui-close": (r_ui_close, "ui"), "ui-tab": (r_ui_tab, "ui"),
    "ui-deny": (r_ui_deny, "ui"), "ui-confirm": (r_ui_confirm, "ui"), "page": (r_page, "ui"), "coins": (r_coins, "event"),
    "equip": (r_equip, "event"), "potion": (r_potion, "event"), "craft": (r_craft, "event"), "enchant": (r_enchant, "event"),
    "level-up": (r_level_up, "big"), "quest-accept": (r_quest_accept, "event"), "quest-done": (r_quest_done, "event"),
    "achievement": (r_achievement, "big"), "skill-learn": (r_skill_learn, "event"), "pickup": (r_pickup, "event"),
    "save": (r_save, "ui"), "bond": (r_bond, "event"),
    "step": (r_step, "world"), "portal": (r_portal, "world"), "chest-open": (r_chest_open, "world"), "lock-fail": (r_lock_fail, "world"),
    "interact": (r_interact, "world"), "reveal": (r_reveal, "world"), "harvest": (r_harvest, "world"),
    "battle-start": (r_battle_start, "big"), "boss-start": (r_boss_start, "big"), "turn": (r_turn, "ui"), "slash": (r_slash, "battle"),
    "hit": (r_hit, "battle"), "hit-heavy": (r_hit_heavy, "battle"), "crit": (r_crit, "battle"), "miss": (r_miss, "battle"),
    "block": (r_block, "battle"), "heal": (r_heal, "battle"), "buff": (r_buff, "battle"), "debuff": (r_debuff, "battle"),
    "stun": (r_stun, "battle"), "trap": (r_trap, "battle"), "smoke": (r_smoke, "battle"), "summon": (r_summon, "battle"),
    "cast-fire": (r_cast_fire, "battle"), "cast-water": (r_cast_water, "battle"), "cast-earth": (r_cast_earth, "battle"),
    "cast-air": (r_cast_air, "battle"), "cast-aether": (r_cast_aether, "battle"), "cast-holy": (r_cast_holy, "battle"),
    "cast-dark": (r_cast_dark, "battle"), "windup": (r_windup, "battle"), "explosion": (r_explosion, "big"),
    "enrage": (r_enrage, "big"), "foe-die": (r_foe_die, "battle"), "ally-down": (r_ally_down, "battle"), "flee": (r_flee, "battle"),
    "win": (r_win, "big"), "lose": (r_lose, "big"), "rare-drop": (r_rare_drop, "big"), "pledge": (r_pledge, "big"),
}

# Peak level per family, dBFS. Short clicks peak high but sound quiet, so they are held lower still.
MAX_S = 2.9
FAMILY_PEAK = {"ui": -12.0, "world": -8.0, "event": -6.0, "battle": -4.0, "big": -2.5}


def render(sid: str) -> np.ndarray:
    fn, family = RECIPES[sid]
    x = np.asarray(fn(), dtype=float)
    x = band(x, lo=35)  # no subsonic energy: it costs headroom and phone speakers cannot play it
    # Trim the tail once it is 55 dB under the peak, cap at MAX_S (the kind's limit is 3 s), fade the end.
    peak = np.abs(x).max() + 1e-12
    loud = np.nonzero(np.abs(x) > peak * 10 ** (-55 / 20))[0]
    x = x[: loud[-1] + 1] if len(loud) else x
    capped = len(x) > MAX_S * SR
    x = x[: int(MAX_S * SR)]
    fade = min(len(x), int((0.25 if capped else 0.01) * SR))
    x[-fade:] *= np.linspace(1, 0, fade)
    x[: min(len(x), 48)] *= np.linspace(0, 1, min(len(x), 48))
    return x / (np.abs(x).max() + 1e-12) * 10 ** (FAMILY_PEAK[family] / 20)


def write_wav(path: str, x: np.ndarray) -> None:
    pcm = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        dither = (rng.random(len(pcm)) - rng.random(len(pcm))) / 32768
        w.writeframes(np.round((pcm + dither) * 32767).astype("<i2").tobytes())


def encode(wav: str, sid: str) -> None:
    common = ["ffmpeg", "-v", "error", "-y", "-i", wav, "-map_metadata", "-1", "-fflags", "+bitexact", "-ac", "1"]
    subprocess.run(common + ["-c:a", "libopus", "-b:a", "64k", "-application", "audio", "-frame_duration", "20",
                             "-flags", "+bitexact", os.path.join(OUT, f"{sid}.webm")], check=True)
    subprocess.run(common + ["-c:a", "aac", "-b:a", "96k", "-ar", "48000", "-movflags", "+faststart",
                             "-flags", "+bitexact", os.path.join(OUT, f"{sid}.m4a")], check=True)


def main(argv: list[str]) -> int:
    keep = None
    if "--wav" in argv:
        i = argv.index("--wav")
        keep = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        os.makedirs(keep, exist_ok=True)
    ids = argv or list(RECIPES)
    unknown = [i for i in ids if i not in RECIPES]
    if unknown:
        print("unknown ids:", " ".join(unknown), file=sys.stderr)
        return 2
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for sid in ids:
            x = render(sid)
            wav = os.path.join(keep or tmp, f"{sid}.wav")
            write_wav(wav, x)
            encode(wav, sid)
            sizes = [os.path.getsize(os.path.join(OUT, f"{sid}.{e}")) for e in ("webm", "m4a")]
            print(f"{sid:14s} {len(x) / SR:5.2f} s  webm {sizes[0] / 1024:5.1f} KB  m4a {sizes[1] / 1024:5.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
