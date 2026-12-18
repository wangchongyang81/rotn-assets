#!/usr/bin/env python3
"""Turn raw music takes into seamless game loops and encode them for the web.

For each loop cue (tools/music_cues.py) and each of its takes (<cue>-<k>.flac from music_gen_job.py):
  1. Find the loop: a start S and length L, L within a bar of the planned whole-bar length, where the music
     around S + L best matches the music around S (cosine similarity of log-band spectra over two seconds,
     10 ms steps), then refine the seam to the sample by waveform correlation.
  2. Close the seam with an equal-power crossfade one beat long, so the loop is the audio [S, S + L) whose
     first beat blends in what followed S + L.
  3. Set loudness to -18 LUFS integrated and hold true peak under -1.5 dBTP with a circular look-ahead limiter
     (the loop's end feeds its start, so the limiter cannot open a seam).
  4. Write [last 0.25 s][loop][first 0.25 s] and record the exact loop in a metadata comment
     "rotnloop=<samples>;pad=<samples>;rate=48000", which src/game/music.ts reads to set loopStart/loopEnd.
     The pads hold wrap-around audio, so decoder priming offsets cannot open a seam either.
  5. Encode Opus 96 kbps in WebM and AAC 128 kbps in .m4a into game/bgm/<cue>.{webm,m4a}.

The take with the best seam wins among those with no dead air (a rest of 1.5 s or more 30 dB under the
track's own level) and loud enough to be music (raw RMS at least -35 dBFS); a cue with no such take is refused
and needs new takes. Stingers are trimmed to whole bars with a fade.

    python3 tools/music_loop.py RAW_DIR [cue ...]      # writes game/bgm, prints a report
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from music_cues import bar_seconds, cues  # noqa: E402

SR = 48000
HOP = 480  # 10 ms
PAD = SR // 4
TARGET_LUFS = -18.0
CEILING_DBTP = -1.5
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "bgm")


def read_audio(path: str) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(np.float64)


def band_features(mono: np.ndarray) -> np.ndarray:
    """Frames x 48 log-spaced band energies (log), each frame L2-normalised after mean removal."""
    win = 2048
    n_frames = 1 + (len(mono) - win) // HOP
    idx = np.arange(win)[None, :] + HOP * np.arange(n_frames)[:, None]
    spec = np.abs(np.fft.rfft(mono[idx] * np.hanning(win), axis=1)) ** 2
    freqs = np.fft.rfftfreq(win, 1 / SR)
    edges = np.geomspace(60, 14000, 49)
    bands = np.stack([spec[:, (freqs >= lo) & (freqs < hi)].sum(axis=1) for lo, hi in zip(edges[:-1], edges[1:])], axis=1)
    f = np.log(bands + 1e-9)
    f -= f.mean(axis=1, keepdims=True)
    f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9
    return f


def find_loop(x: np.ndarray, bpm: int, bars: int) -> tuple[int, int, float] | None:
    """Best (start sample, length samples, seam score 0..1) for a loop of about `bars` bars, or None when the
    music is too short to hold one."""
    mono = x.mean(axis=1)
    f = band_features(mono)
    bar = bar_seconds(bpm)
    beat = bar / 4
    l0 = bars * bar
    frames = len(f)
    half = int(1.0 * SR / HOP)  # compare one second either side of the seam
    s_lo = int(max(2 * bar, 1.5) * SR / HOP)
    best = (-1.0, 0, 0)
    for lag in range(int((l0 - bar) * SR / HOP), int((l0 + bar) * SR / HOP) + 1):
        if lag <= 0 or lag + s_lo + half >= frames:
            continue
        d = np.einsum("ij,ij->i", f[: frames - lag], f[lag:])
        c = np.concatenate([[0.0], np.cumsum(d)])
        s_hi = min(frames - lag - half - int(beat * SR / HOP) - 2, int(16 * SR / HOP))
        if s_hi <= s_lo:
            continue
        starts = np.arange(s_lo, s_hi)
        score = (c[starts + half] - c[starts - half]) / (2 * half)
        # A small pull toward the planned whole-bar length keeps the phrase structure.
        score -= 0.04 * abs(lag * HOP / SR - l0) / bar
        k = int(np.argmax(score))
        if score[k] > best[0]:
            best = (float(score[k]), int(starts[k]), lag)
    score, s_frame, lag = best
    if lag == 0:
        return None
    s, length = s_frame * HOP, lag * HOP
    # Sample-level refinement: align the waveform after S + L to the waveform after S (±6 ms).
    w = int(0.08 * SR)
    a = mono[s: s + w]
    shifts = range(-int(0.006 * SR), int(0.006 * SR) + 1)
    corr = [float(np.dot(a, mono[s + length + d: s + length + d + w])) for d in shifts]
    length += list(shifts)[int(np.argmax(corr))]
    return s, length, score


def close_seam(x: np.ndarray, s: int, length: int, fade: int) -> np.ndarray:
    y = x[s: s + length].copy()
    t = np.linspace(0, np.pi / 2, fade)[:, None]
    y[:fade] = x[s + length: s + length + fade] * np.cos(t) + x[s: s + fade] * np.sin(t)
    return y


def loudness(x: np.ndarray) -> tuple[float, float]:
    """Integrated LUFS and true peak dBTP, measured by ffmpeg's ebur128 over the audio."""
    with tempfile.NamedTemporaryFile(suffix=".f32") as tmp:
        tmp.write(x.astype("<f4").tobytes())
        tmp.flush()
        out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp.name,
                              "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    summary = out[out.rfind("Summary:"):]
    lufs = float(summary.split("I:")[1].split("LUFS")[0])
    peak = float(summary.split("Peak:")[1].split("dBFS")[0])
    return lufs, peak


def true_peak_env(x: np.ndarray) -> np.ndarray:
    """Per-sample peak with 4x oversampling (inter-sample peaks), max over channels, circular."""
    n = len(x)
    spec = np.fft.rfft(x, axis=0)
    up = np.fft.irfft(spec, n * 4, axis=0) * 4
    return np.abs(up).max(axis=1).reshape(n, 4).max(axis=1)


def circular_limit(x: np.ndarray, ceiling: float) -> np.ndarray:
    """Look-ahead gain riding: 5 ms look-ahead, 80 ms release, on 1 ms blocks, computed on the loop as a circle."""
    block = 48
    peak = true_peak_env(x)
    n = len(peak)
    nb = -(-n // block)
    peak = np.concatenate([peak, peak[: nb * block - n]]).reshape(nb, block).max(axis=1)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    look = 6  # blocks
    padded = np.concatenate([need, need[:look]])
    g = np.minimum.reduce([padded[i: i + nb] for i in range(look + 1)])
    coef = np.exp(-block / (0.08 * SR))
    state = 1.0
    out = np.empty_like(g)
    for _ in range(2):  # twice around, so the start inherits the end's state
        for i in range(nb):
            state = g[i] if g[i] < state else g[i] + (state - g[i]) * coef
            out[i] = state
    # Per-sample gain: linear between block centres, never above the block's own value at its peak.
    centres = np.arange(nb) * block + block / 2
    gain = np.interp(np.arange(n), centres, out, period=nb * block)
    gain = np.minimum(gain, np.repeat(out, block)[:n])
    return x * gain[:, None]


def master(y: np.ndarray, loop: bool) -> np.ndarray:
    """Gain to TARGET_LUFS, limit to CEILING_DBTP; repeat while limiting leaves it over 0.5 LU short (3 passes)."""
    ceiling = 10 ** (CEILING_DBTP / 20)
    for _ in range(3):
        lufs, _ = loudness(np.concatenate([y, y]) if loop else y)
        if abs(TARGET_LUFS - lufs) <= 0.5 and true_peak_env(y).max() <= ceiling * 1.01:
            break
        y = y * 10 ** ((TARGET_LUFS - lufs) / 20)
        if true_peak_env(y).max() > ceiling:
            y = circular_limit(y, ceiling) if loop else circular_limit(np.concatenate([y, np.zeros((SR, 2))]), ceiling)[: len(y)]
    return y


LOUD_PERCENTILE = 98


def window_db(y: np.ndarray, seconds: float = 0.5) -> np.ndarray:
    """RMS level in dB of consecutive windows of the mono mix."""
    n = int(seconds * SR)
    m = y.mean(axis=1)
    k = len(m) // n
    return 20 * np.log10(np.sqrt((m[: k * n].reshape(k, n) ** 2).mean(axis=1)) + 1e-12)


def dead_air(y: np.ndarray) -> float:
    """Longest run, in seconds, of half-second windows 30 dB or more under the track's own loud level (98th
    percentile, so a track that is mostly rests still has a loud reference). Measured against the track rather
    than an absolute floor, so a quiet raw take is not dead and a loud take with a long rest is."""
    w = window_db(y)
    dead = w < np.percentile(w, LOUD_PERCENTILE) - 30
    run = best = 0
    for d in dead:
        run = run + 1 if d else 0
        best = max(best, run)
    return best * 0.5


def music_end(x: np.ndarray) -> int:
    """Sample just after the last half-second that is still music; ACE-Step pads a take with silence."""
    w = window_db(x)
    alive = np.where(w >= np.percentile(w, LOUD_PERCENTILE) - 30)[0]
    return int((alive[-1] + 1) * 0.5 * SR) if len(alive) else len(x)


DEAD_AIR_MAX = 1.5
# A loop whose raw take sits this far down is faint noise or a whisper of music: lifting it to -18 LUFS
# would bring up the 16-bit floor with it (two first takes came back near -56 dBFS).
MIN_TAKE_DBFS = -35.0
DEAD_AIR_PENALTY = 0.01  # seam score given up per second of shorter rests, so a near-tie goes to the fuller take


def encode(y: np.ndarray, cue: str, comment: str | None) -> tuple[int, int]:
    os.makedirs(OUT, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        pcm = np.clip(y, -1, 1)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", tmp.name],
                       input=pcm.astype("<f4").tobytes(), check=True)
        meta = ["-map_metadata", "-1", "-fflags", "+bitexact", "-flags", "+bitexact"]
        if comment:
            meta += ["-metadata", f"comment={comment}"]
        webm, m4a = os.path.join(OUT, f"{cue}.webm"), os.path.join(OUT, f"{cue}.m4a")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp.name, *meta, "-c:a", "libopus", "-b:a", "96k", "-vbr", "on",
                        "-application", "audio", webm], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp.name, *meta, "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", m4a],
                       check=True)
    return os.path.getsize(webm), os.path.getsize(m4a)


def make_loop(c: dict, takes: list[str]) -> dict:
    tried = []
    for path in takes:
        x = read_audio(path)
        x = x[: music_end(x)]  # the loop search must not match the trailing silence against itself
        found = find_loop(x, c["bpm"], c["bars"])
        if found is None:
            tried.append({"take": os.path.basename(path), "skipped": f"music ends at {len(x) / SR:.1f} s, too short for the loop"})
            continue
        s, length, score = found
        fade = int(60 / c["bpm"] * SR)
        y = close_seam(x, s, length, fade)
        tried.append({"take": os.path.basename(path), "score": round(score, 4), "start": round(s / SR, 3),
                      "seconds": round(length / SR, 3), "planned": round(c["bars"] * bar_seconds(c["bpm"]), 3),
                      "dead_air": dead_air(y), "level": round(float(20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12)), 1), "y": y})
    usable = [t for t in tried if "y" in t and t["dead_air"] < DEAD_AIR_MAX and t["level"] >= MIN_TAKE_DBFS]
    if not usable:
        for t in tried:
            t.pop("y", None)
        return {"cue": c["cue"], "rejected": "no take has a loud enough loop free of dead air", "takes": tried}
    win = max(usable, key=lambda t: t["score"] - DEAD_AIR_PENALTY * t["dead_air"])
    y = master(win.pop("y"), loop=True)
    for t in tried:
        t.pop("y", None)
    body = len(y)
    padded = np.concatenate([y[-PAD:], y, y[:PAD]])
    # Playback starts at the pad and loops before the tail pad, so the outer 10 ms of each pad is never heard.
    # Fading it stops the encoders ringing on a hard edge (AAC overshot to +3 dBTP on one cue without this).
    edge = SR // 100
    padded[:edge] *= np.linspace(0, 1, edge)[:, None]
    padded[-edge:] *= np.linspace(1, 0, edge)[:, None]
    sizes = encode(padded, c["cue"], f"rotnloop={body};pad={PAD};rate={SR}")
    lufs, peak = loudness(np.concatenate([y, y]))
    return {"cue": c["cue"], "take": win["take"], "score": win["score"], "loop_s": round(body / SR, 2), "lufs": lufs, "peak": peak,
            "webm_kb": round(sizes[0] / 1024), "m4a_kb": round(sizes[1] / 1024), "takes": tried}


def make_stinger(c: dict, takes: list[str]) -> dict:
    bar = bar_seconds(c["bpm"])
    best = None
    for path in takes:
        x = read_audio(path)
        mono = np.abs(x.mean(axis=1))
        onset = int(np.argmax(mono > 10 ** (-40 / 20)))  # skip leading silence
        bars = max(2, int(6.5 / bar))
        end = min(len(x), onset + int((bars * bar + 1.5) * SR))
        y = x[onset:end].copy()
        y = y[: max(int(2 * SR), music_end(y) + SR // 4)]  # a stinger ends where its last note dies, not later
        fade = min(int(1.5 * SR), len(y) // 3)
        y[-fade:] *= np.cos(np.linspace(0, np.pi / 2, fade))[:, None] ** 2
        y[: 240] *= np.linspace(0, 1, 240)[:, None]
        energy = float(np.sqrt(np.mean(y ** 2)))
        if best is None or energy > best[1]:
            best = (path, energy, y)
    path, _, y = best
    y = master(y, loop=False)
    sizes = encode(y, c["cue"], None)
    lufs, peak = loudness(y)
    return {"cue": c["cue"], "take": os.path.basename(path), "seconds": round(len(y) / SR, 2), "lufs": lufs, "peak": peak,
            "webm_kb": round(sizes[0] / 1024), "m4a_kb": round(sizes[1] / 1024)}


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    raw, only = argv[0], set(argv[1:])
    report = []
    failed = False
    for c in cues():
        if only and c["cue"] not in only:
            continue
        takes = sorted(os.path.join(raw, f) for f in os.listdir(raw) if f.startswith(c["cue"] + "-") and f.endswith(".flac"))
        if not takes:
            print(f"{c['cue']}: no takes")
            continue
        r = make_loop(c, takes) if c["loop"] else make_stinger(c, takes)
        report.append(r)
        if "rejected" in r:
            failed = True
        print(json.dumps({k: v for k, v in r.items() if k != "takes"}), flush=True)
    with open(os.path.join(raw, "loop-report.json"), "w") as f:
        json.dump(report, f, indent=1)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
