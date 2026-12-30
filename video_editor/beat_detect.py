#!/usr/bin/env python3
"""Lightweight BGM beat and drop detector using FFmpeg + Python stdlib.

Uses energy-onset analysis so it works out of the box without heavy ML packages.
If librosa is installed, it can be used via --engine librosa for higher accuracy.
"""

from __future__ import annotations

import argparse
import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Dict, List, Tuple


def _decode_to_wav(audio_path: Path, wav_path: Path, sample_rate: int = 22050) -> None:
    cmd = [
        "ffmpeg",
        "-y",
        "-i",
        str(audio_path),
        "-ac",
        "1",
        "-ar",
        str(sample_rate),
        "-f",
        "wav",
        str(wav_path),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg decode failed: {proc.stderr.strip()}")


def _detect_stdlib(
    audio_path: Path,
    frame_ms: float = 20.0,
    min_gap: float = 0.25,
    sensitivity: float = 1.35,
) -> Tuple[List[float], List[float], float, float]:
    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = Path(tmpdir) / "bgm.wav"
        _decode_to_wav(audio_path, wav_path)

        with wave.open(str(wav_path), "rb") as wf:
            sample_rate = wf.getframerate()
            n_frames = wf.getnframes()
            duration = n_frames / float(sample_rate) if sample_rate else 0.0
            raw = wf.readframes(n_frames)

    samples = struct.unpack(f"<{len(raw) // 2}h", raw)
    if not samples:
        return [], [], 0.0, duration

    hop = max(1, int(sample_rate * (frame_ms / 1000.0)))
    energies: List[float] = []
    times: List[float] = []
    for idx in range(0, len(samples), hop):
        chunk = samples[idx : idx + hop]
        if not chunk:
            continue
        rms = math.sqrt(sum((s / 32768.0) ** 2 for s in chunk) / len(chunk))
        energies.append(rms)
        times.append(idx / float(sample_rate))

    if len(energies) < 5:
        return [], [], 0.0, duration

    # Compute local onset flux (positive energy jump)
    flux: List[float] = [0.0]
    for i in range(1, len(energies)):
        diff = energies[i] - energies[i - 1]
        flux.append(diff if diff > 0 else 0.0)

    win = max(5, int(1.0 / (frame_ms / 1000.0)))  # ~1s sliding window
    beats: List[float] = []
    beat_strengths: List[float] = []
    last_beat = -min_gap

    for i in range(1, len(flux) - 1):
        start = max(0, i - win // 2)
        end = min(len(flux), i + win // 2 + 1)
        local_avg = sum(flux[start:end]) / max(1, end - start)
        threshold = max(0.004, local_avg * sensitivity)
        if flux[i] > threshold and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]:
            t = round(times[i], 3)
            if t - last_beat >= min_gap:
                beats.append(t)
                beat_strengths.append(flux[i])
                last_beat = t

    # Top ~25% strongest beats treated as "drops" / impact hits
    drops: List[float] = []
    if beats:
        sorted_strength = sorted(beat_strengths, reverse=True)
        cutoff_idx = max(0, min(len(sorted_strength) - 1, len(sorted_strength) // 4))
        drop_threshold = sorted_strength[cutoff_idx]
        drops = [b for b, s in zip(beats, beat_strengths) if s >= drop_threshold]

    # Rough BPM estimate from median inter-beat interval
    bpm = 0.0
    if len(beats) >= 2:
        intervals = [beats[i] - beats[i - 1] for i in range(1, len(beats)) if 0.25 <= beats[i] - beats[i - 1] <= 1.2]
        if intervals:
            intervals.sort()
            median_ibi = intervals[len(intervals) // 2]
            if median_ibi > 0:
                bpm = round(60.0 / median_ibi, 1)

    return beats, drops, bpm, round(duration, 3)


def _detect_librosa(audio_path: Path) -> Tuple[List[float], List[float], float, float]:
    import librosa  # type: ignore
    import numpy as np  # type: ignore

    y, sr = librosa.load(str(audio_path), mono=True)
    duration = float(len(y) / sr) if sr else 0.0
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    strengths = [float(onset_env[min(int(f), len(onset_env) - 1)]) for f in beat_frames]
    beats = [round(float(t), 3) for t in beat_times]

    drops: List[float] = []
    if beats and strengths:
        cutoff = float(np.percentile(strengths, 75))
        drops = [b for b, s in zip(beats, strengths) if s >= cutoff]

    bpm = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
    return beats, drops, round(bpm, 1), round(duration, 3)


def analyze_audio(
    audio_path: str | Path,
    engine: str = "auto",
    min_gap: float = 0.28,
    sensitivity: float = 1.4,
) -> Dict[str, object]:
    path = Path(audio_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {path}")

    chosen = engine
    if engine == "auto":
        try:
            import librosa  # noqa: F401
            chosen = "librosa"
        except Exception:
            chosen = "stdlib"

    if chosen == "librosa":
        beats, drops, bpm, duration = _detect_librosa(path)
    else:
        beats, drops, bpm, duration = _detect_stdlib(path, min_gap=min_gap, sensitivity=sensitivity)

    return {
        "audio": str(path),
        "engine": chosen,
        "duration": duration,
        "estimated_bpm": bpm,
        "beat_count": len(beats),
        "beats": beats,
        "drops": drops,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect BGM beat timestamps for montage cutting.")
    parser.add_argument("audio", help="Path to BGM audio file (mp3/wav/m4a/etc.)")
    parser.add_argument("--engine", choices=["auto", "stdlib", "librosa"], default="auto")
    parser.add_argument("--min-gap", type=float, default=0.28, help="Minimum seconds between beats")
    parser.add_argument("--sensitivity", type=float, default=1.4, help="Onset threshold multiplier (stdlib)")
    parser.add_argument("-o", "--output", help="Optional path to write JSON output")
    args = parser.parse_args()

    result = analyze_audio(args.audio, engine=args.engine, min_gap=args.min_gap, sensitivity=args.sensitivity)
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(text + "\n", encoding="utf-8")
        print(f"Saved beat map to {args.output} ({result['beat_count']} beats, ~{result['estimated_bpm']} BPM)")
    else:
        print(text)


if __name__ == "__main__":
    main()
