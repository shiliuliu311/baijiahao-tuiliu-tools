#!/usr/bin/env python3
"""Honor of Kings (王者荣耀) explosive montage renderer powered by FFmpeg.

Usage:
  # Render from an edit plan JSON:
  python3 video_editor/hok_montage.py --plan video_editor/sample_plan.json --output out.mp4

  # Auto-generate a beat-synced starter plan from clips + BGM:
  python3 video_editor/hok_montage.py --auto-plan --clips a.mp4 b.mp4 --bgm bgm.mp3 --save-plan plan.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List

from beat_detect import analyze_audio
from montage_effects import build_canvas_filter, build_clip_effects, resolve_dimensions


def _run_ffmpeg(cmd: List[str], label: str) -> None:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"[{label}] ffmpeg failed:\n{proc.stderr[-2000:]}")


def _probe_duration(path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {proc.stderr.strip()}")
    return float(proc.stdout.strip())


def _has_audio_stream(path: Path) -> bool:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "a",
        "-show_entries",
        "stream=index",
        "-of",
        "csv=p=0",
        str(path),
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return bool(proc.stdout.strip())


def generate_auto_plan(
    clips: List[str],
    bgm: str | None = None,
    ratio: str = "9:16",
    fit_mode: str = "blur_bg",
    fps: int = 60,
) -> Dict[str, Any]:
    beat_durations: List[float] = []
    if bgm:
        info = analyze_audio(bgm)
        beats: List[float] = info["beats"]  # type: ignore[assignment]
        if len(beats) >= 2:
            for i in range(1, len(beats)):
                dur = round(beats[i] - beats[i - 1], 3)
                if 0.6 <= dur <= 2.5:
                    beat_durations.append(dur)

    plan_clips: List[Dict[str, Any]] = []
    for idx, clip_path in enumerate(clips):
        dur = beat_durations[idx % len(beat_durations)] if beat_durations else 1.5
        is_hook = idx == 0
        is_drop = idx > 0 and idx % 2 == 0
        plan_clips.append(
            {
                "src": clip_path,
                "start": 0.0,
                "duration": dur,
                "speed": 0.55 if is_hook else 1.0,
                "flash": "white" if (is_hook or is_drop) else None,
                "shake": is_hook or is_drop,
                "zoom_punch": idx % 3 == 1,
                "freeze_end": 0.18 if idx == len(clips) - 1 else 0.0,
                "grade": "explosive",
                "vignette": is_hook,
            }
        )

    return {
        "ratio": ratio,
        "fit_mode": fit_mode,
        "fps": fps,
        "bgm": bgm,
        "bgm_volume": 0.95,
        "bgm_fade_out": 1.2,
        "clips": plan_clips,
    }


def _render_clip_segment(
    clip: Dict[str, Any],
    out_path: Path,
    *,
    width: int,
    height: int,
    fit_mode: str,
    fps: int,
    keep_clip_audio: bool,
) -> None:
    src = Path(clip["src"])
    if not src.exists():
        raise FileNotFoundError(f"Clip not found: {src}")

    start = float(clip.get("start", 0.0))
    duration = clip.get("duration")
    speed = float(clip.get("speed", 1.0))

    canvas = build_canvas_filter(width, height, fit_mode=fit_mode, fps=fps)
    effects = build_clip_effects(
        speed=speed,
        flash=clip.get("flash"),
        flash_duration=float(clip.get("flash_duration", 0.14)),
        shake=bool(clip.get("shake", False)),
        shake_duration=float(clip.get("shake_duration", 0.25)),
        shake_px=int(clip.get("shake_px", 18)),
        zoom_punch=bool(clip.get("zoom_punch", False)),
        freeze_end=float(clip.get("freeze_end", 0.0)),
        grade=str(clip.get("grade", "explosive")),
        vignette=bool(clip.get("vignette", False)),
        width=width,
        height=height,
    )

    if fit_mode == "crop":
        vf_chain = ",".join([canvas] + effects)
    else:
        # blur_bg returns a graph with [bg_out][fg_out]overlay... ending with format=yuv420p
        vf_chain = canvas + ("," + ",".join(effects) if effects else "")

    cmd: List[str] = ["ffmpeg", "-y", "-ss", f"{start:.3f}"]
    if duration is not None:
        cmd += ["-t", f"{float(duration):.3f}"]
    cmd += ["-i", str(src)]

    # Use -filter_complex for split/overlay canvas graph compatibility
    cmd += ["-filter_complex", f"[0:v]{vf_chain}[vout]", "-map", "[vout]"]

    # Default to muted segment audio when mixing BGM; optionally keep clip audio
    if keep_clip_audio and _has_audio_stream(src):
        cmd += ["-map", "0:a", "-c:a", "aac", "-ar", "48000", "-ac", "2"]
    else:
        cmd += ["-an"]

    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "19",
        "-pix_fmt",
        "yuv420p",
        str(out_path),
    ]
    _run_ffmpeg(cmd, f"segment:{src.name}")


def render_plan(plan: Dict[str, Any], output_path: Path) -> None:
    ratio = str(plan.get("ratio", "9:16"))
    fit_mode = str(plan.get("fit_mode", "blur_bg"))
    fps = int(plan.get("fps", 60))
    width, height = resolve_dimensions(ratio)

    clips: List[Dict[str, Any]] = plan.get("clips", [])
    if not clips:
        raise ValueError("Edit plan contains no clips.")

    bgm_str = plan.get("bgm")
    bgm_path = Path(bgm_str) if bgm_str else None
    keep_clip_audio = bool(plan.get("keep_clip_audio", bgm_path is None))

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        seg_paths: List[Path] = []

        for idx, clip in enumerate(clips):
            seg = tmp / f"seg_{idx:03d}.mp4"
            _render_clip_segment(
                clip,
                seg,
                width=width,
                height=height,
                fit_mode=fit_mode,
                fps=fps,
                keep_clip_audio=keep_clip_audio,
            )
            seg_paths.append(seg)

        concat_list = tmp / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in seg_paths) + "\n",
            encoding="utf-8",
        )

        merged_video = tmp / "merged.mp4"
        _run_ffmpeg(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-c",
                "copy",
                str(merged_video),
            ],
            "concat",
        )

        output_path.parent.mkdir(parents=True, exist_ok=True)
        if bgm_path and bgm_path.exists():
            total_dur = _probe_duration(merged_video)
            bgm_vol = float(plan.get("bgm_volume", 0.95))
            fade_out = min(float(plan.get("bgm_fade_out", 1.2)), max(0.2, total_dur / 3.0))
            fade_start = max(0.0, total_dur - fade_out)

            _run_ffmpeg(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(merged_video),
                    "-stream_loop",
                    "-1",
                    "-i",
                    str(bgm_path),
                    "-filter_complex",
                    f"[1:a]volume={bgm_vol:.2f},afade=t=out:st={fade_start:.3f}:d={fade_out:.3f}[bgm]",
                    "-map",
                    "0:v",
                    "-map",
                    "[bgm]",
                    "-t",
                    f"{total_dur:.3f}",
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-movflags",
                    "+faststart",
                    str(output_path),
                ],
                "mix_bgm",
            )
        else:
            _run_ffmpeg(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(merged_video),
                    "-c",
                    "copy",
                    "-movflags",
                    "+faststart",
                    str(output_path),
                ],
                "finalize",
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Honor of Kings explosive montage videos.")
    parser.add_argument("--plan", help="Path to edit plan JSON")
    parser.add_argument("--output", help="Output MP4 path")
    parser.add_argument("--auto-plan", action="store_true", help="Generate a starter beat-synced plan")
    parser.add_argument("--clips", nargs="*", help="Input clip paths (used with --auto-plan)")
    parser.add_argument("--bgm", help="Optional BGM path (used with --auto-plan)")
    parser.add_argument("--ratio", choices=["9:16", "16:9"], default="9:16")
    parser.add_argument("--fit-mode", choices=["blur_bg", "crop"], default="blur_bg")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--save-plan", help="Where to save generated plan JSON")
    args = parser.parse_args()

    if args.auto_plan:
        if not args.clips:
            parser.error("--auto-plan requires --clips")
        plan = generate_auto_plan(args.clips, bgm=args.bgm, ratio=args.ratio, fit_mode=args.fit_mode, fps=args.fps)
        text = json.dumps(plan, ensure_ascii=False, indent=2)
        if args.save_plan:
            Path(args.save_plan).write_text(text + "\n", encoding="utf-8")
            print(f"Saved auto plan to {args.save_plan}")
        else:
            print(text)
        return

    if not args.plan or not args.output:
        parser.error("Provide --plan and --output (or use --auto-plan)")

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    render_plan(plan, Path(args.output))
    print(f"Rendered montage to {args.output}")


if __name__ == "__main__":
    main()
