#!/usr/bin/env python3
"""Reusable FFmpeg filter builders for Honor of Kings explosive montages."""

from __future__ import annotations

from typing import List, Tuple

RATIO_PRESETS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
}


def resolve_dimensions(ratio: str = "9:16") -> Tuple[int, int]:
    if ratio not in RATIO_PRESETS:
        raise ValueError(f"Unsupported ratio '{ratio}'. Choose from: {', '.join(RATIO_PRESETS)}")
    return RATIO_PRESETS[ratio]


def build_canvas_filter(
    width: int,
    height: int,
    fit_mode: str = "blur_bg",
    fps: int = 60,
) -> str:
    """Normalize arbitrary gameplay clip to target aspect ratio and fps.

    fit_mode:
      - blur_bg: full clip centered over darkened blurred background (best for 16:9 -> 9:16)
      - crop: center-fill crop
    """
    if fit_mode == "crop":
        return (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p"
        )

    # Default: blur_bg preserves full skill VFX without cutting off edges
    return (
        f"split=2[bg][fg];"
        f"[bg]scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},gblur=sigma=28,eq=brightness=-0.12:saturation=0.9[bg_out];"
        f"[fg]scale={width}:{height}:force_original_aspect_ratio=decrease[fg_out];"
        f"[bg_out][fg_out]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={fps},format=yuv420p"
    )


def build_clip_effects(
    *,
    speed: float = 1.0,
    flash: str | None = None,
    flash_duration: float = 0.14,
    shake: bool = False,
    shake_duration: float = 0.25,
    shake_px: int = 18,
    zoom_punch: bool = False,
    freeze_end: float = 0.0,
    grade: str = "explosive",
    vignette: bool = False,
    width: int = 1080,
    height: int = 1920,
) -> List[str]:
    """Return ordered list of FFmpeg video filter expressions for a single clip."""
    filters: List[str] = []

    # 1) Speed ramp / slow-mo (e.g. 0.4x slow-mo on ult, 1.5x build-up)
    if speed <= 0:
        raise ValueError("Clip speed must be > 0")
    if abs(speed - 1.0) > 1e-3:
        filters.append(f"setpts=PTS/{speed:.4f}")

    # 2) Color grading to make HOK skin VFX pop
    if grade == "explosive":
        filters.append("eq=contrast=1.10:saturation=1.18:brightness=0.01")
        filters.append("unsharp=5:5:0.45:5:5:0.0")
    elif grade == "dramatic":
        filters.append("eq=contrast=1.18:saturation=1.08:brightness=-0.03")
        filters.append("unsharp=5:5:0.5:5:5:0.0")
    elif grade == "clean":
        filters.append("eq=contrast=1.04:saturation=1.06")

    if vignette:
        filters.append("vignette=PI/4.5")

    # 3) Zoom punch on entry (quick push-in then settle back)
    if zoom_punch:
        pad_w = int(width * 1.12)
        pad_h = int(height * 1.12)
        # Keep even dimensions
        pad_w += pad_w % 2
        pad_h += pad_h % 2
        filters.append(
            f"scale=w='iw*(1+0.10*max(0,1-t/0.22))':h='ih*(1+0.10*max(0,1-t/0.22))':eval=frame,"
            f"crop={width}:{height}:(iw-{width})/2:(ih-{height})/2"
        )

    # 4) Impact micro screen shake
    if shake:
        px = max(2, int(shake_px))
        overscan_w = width + px * 2
        overscan_h = height + px * 2
        filters.append(f"scale={overscan_w}:{overscan_h}")
        x_expr = f"{px}+{px}*sin(t*75)*max(0,1-t/{shake_duration:.3f})"
        y_expr = f"{px}+{px}*cos(t*92)*max(0,1-t/{shake_duration:.3f})"
        filters.append(f"crop={width}:{height}:x='{x_expr}':y='{y_expr}'")

    # 5) White / black impact flash on entry
    if flash == "white":
        filters.append(f"fade=t=in:st=0:d={flash_duration:.3f}:color=white")
    elif flash == "black":
        filters.append(f"fade=t=in:st=0:d={flash_duration:.3f}:color=black")

    # 6) End freeze-frame (顿帧定格)
    if freeze_end > 0:
        filters.append(f"tpad=stop_mode=clone:stop_duration={freeze_end:.3f}")

    return filters


def build_atempo_chain(speed: float) -> str:
    """Build chained atempo filters for arbitrary positive speeds (FFmpeg accepts 0.5..2.0 per stage)."""
    if speed <= 0:
        raise ValueError("Speed must be > 0")
    stages: List[float] = []
    remaining = speed
    while remaining > 2.0:
        stages.append(2.0)
        remaining /= 2.0
    while remaining < 0.5:
        stages.append(0.5)
        remaining /= 0.5
    stages.append(remaining)
    return ",".join(f"atempo={s:.4f}" for s in stages)
