"""Assemble Google Flow / Veo 3 handheld clips with native audio preserved.

Drop clip_01.mp4 .. clip_04.mp4 (and optional clip_05.mp4) into:
    docs/showcase/i2v-kit/clips/

Optional trim manifest at docs/showcase/i2v-kit/clips/manifest.json:
    {
      "clip_01.mp4": {"start": 0.2, "end": 7.8},
      "clip_03.mp4": {"start": 0.0, "end": 8.0}
    }

Run:
    .venv/bin/python scripts/assemble_i2v_demo.py

Outputs (preserving original realistic motor/servo audio with smooth crossfades):
  1. docs/showcase/videos/ultimate-demo-phone.mp4     (100% raw handheld phone cut, zero overlays)
  2. docs/showcase/videos/ultimate-demo-showcase.mp4  (handheld cut + subtle OpenCV Vision PiP HUD)
  3. docs/showcase/videos/ultimate-demo-preview.gif   (720p README highlight loop)
"""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
CLIPS_DIR = ROOT / "docs" / "showcase" / "i2v-kit" / "clips"
MANIFEST_PATH = CLIPS_DIR / "manifest.json"
SIM_VIDEO = ROOT / "docs" / "showcase" / "videos" / "simulator-full-mission.mp4"
OUT_PHONE = ROOT / "docs" / "showcase" / "videos" / "ultimate-demo-phone.mp4"
OUT_SHOWCASE = ROOT / "docs" / "showcase" / "videos" / "ultimate-demo-showcase.mp4"
OUT_GIF = ROOT / "docs" / "showcase" / "videos" / "ultimate-demo-preview.gif"

SHOT_SPECS = [
    ("clip_01.mp4", "BLOCKBAR WAIT & LAUNCH", "IROC Clause 3.4.3 / 5.2  •  Gate Recognition", 0.9),
    ("clip_02.mp4", "15 cm LANE GAP & CURVE", "IROC Clause 3.3.3  •  Missing-Lane Hold", 4.1),
    ("clip_03.mp4", "CROSSWALK RED -> GREEN", "IROC Clause 3.4.1  •  Traffic Light Latch", 8.2),
    ("clip_04.mp4", "SUDDEN LEGO PEDESTRIAN", "IROC Clause 3.4.2  •  <20 cm Emergency Stop", 18.0),
    ("clip_05.mp4", "AUTONOMOUS FINISH", "IROC Vienna 2026/27  •  Mission Complete", 26.0),
]


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/open-sans/OpenSans-Bold.ttf" if bold else "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
        "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
        "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def pick_h264_encoder() -> list[str]:
    out = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True, stderr=subprocess.DEVNULL)
    if "libx264" in out:
        return ["-c:v", "libx264", "-preset", "medium", "-crf", "18"]
    if "libopenh264" in out:
        return ["-c:v", "libopenh264", "-b:v", "8M"]
    return ["-c:v", "mpeg4", "-q:v", "3"]


def probe_clip(path: Path) -> tuple[float, bool]:
    """Return (duration_s, has_audio)."""
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type",
            "-of",
            "json",
            str(path),
        ],
        text=True,
    )
    data = json.loads(out)
    dur = float(data.get("format", {}).get("duration", 0.0))
    has_audio = any(s.get("codec_type") == "audio" for s in data.get("streams", []))
    return dur, has_audio


def normalize_clip(src: Path, dst: Path, start: float | None, end: float | None) -> float:
    """Normalize a clip to 1920x1080 30fps + 48kHz stereo AAC audio (adding silent track if missing)."""
    dur, has_audio = probe_clip(src)
    trim_args: list[str] = []
    if start is not None and start > 0:
        trim_args += ["-ss", f"{start:.3f}"]
    if end is not None and end > 0:
        trim_args += ["-to", f"{end:.3f}"]

    cmd = ["ffmpeg", "-y", "-loglevel", "error", *trim_args, "-i", str(src)]
    vf = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p"
    if has_audio:
        cmd += ["-vf", vf, "-af", "aresample=48000,aformat=channel_layouts=stereo"]
    else:
        cmd += [
            "-f",
            "lavfi",
            "-i",
            "anullsrc=channel_layout=stereo:sample_rate=48000",
            "-vf",
            vf,
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
        ]
    cmd += [*pick_h264_encoder(), "-c:a", "aac", "-b:a", "192k", str(dst)]
    subprocess.run(cmd, check=True)
    norm_dur, _ = probe_clip(dst)
    return norm_dur


def stitch_with_audio_crossfade(norm_clips: list[tuple[Path, float]], out_mp4: Path, fade_s: float = 0.25) -> None:
    """Splice normalized clips with smooth video + audio crossfades via FFmpeg filter_complex."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    if len(norm_clips) == 1:
        shutil.copy2(norm_clips[0][0], out_mp4)
        return

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for p, _ in norm_clips:
        cmd += ["-i", str(p)]

    v_filters: list[str] = []
    a_filters: list[str] = []
    cur_v = "[0:v]"
    cur_a = "[0:a]"
    cum_dur = norm_clips[0][1]

    for i in range(1, len(norm_clips)):
        offset = max(0.05, cum_dur - fade_s)
        nv = f"[v{i}]" if i < len(norm_clips) - 1 else "[vout]"
        na = f"[a{i}]" if i < len(norm_clips) - 1 else "[aout]"
        v_filters.append(f"{cur_v}[{i}:v]xfade=transition=fade:duration={fade_s:.3f}:offset={offset:.3f}{nv}")
        a_filters.append(f"{cur_a}[{i}:a]acrossfade=d={fade_s:.3f}:c1=tri:c2=tri{na}")
        cur_v, cur_a = nv, na
        cum_dur = offset + norm_clips[i][1]

    fc = ";".join(v_filters + a_filters)
    cmd += [
        "-filter_complex",
        fc,
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        *pick_h264_encoder(),
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def render_hud_showcase(
    phone_mp4: Path,
    clip_windows: list[tuple[float, float, str, str, float]],
    out_showcase: Path,
    out_gif: Path,
) -> None:
    """Overlay clean mission badge + synced autocar OpenCV Vision PiP while keeping original audio."""
    f_title = load_font(28, bold=True)
    f_sub = load_font(18, bold=False)
    f_tag = load_font(15, bold=True)

    sim_frames: list[np.ndarray] = []
    if SIM_VIDEO.exists():
        sc = cv2.VideoCapture(str(SIM_VIDEO))
        while True:
            ok, frm = sc.read()
            if not ok:
                break
            sim_frames.append(frm)
        sc.release()

    cap = cv2.VideoCapture(str(phone_mp4))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    raw_avi = out_showcase.with_suffix(".tmp.avi")
    vw = cv2.VideoWriter(str(raw_avi), cv2.VideoWriter_fourcc(*"MJPG"), float(fps), (1920, 1080))
    gif_frames: list[Image.Image] = []

    idx = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            t = idx / fps
            # Identify active shot window
            title, subtitle, sim_t0 = clip_windows[-1][2], clip_windows[-1][3], clip_windows[-1][4]
            shot_local_t = 0.0
            for t0, t1, st, ss, sim_off in clip_windows:
                if t0 <= t <= t1:
                    title, subtitle, sim_t0 = st, ss, sim_off
                    shot_local_t = max(0.0, t - t0)
                    break

            out = frame.copy()
            # Top-right live OpenCV HUD PiP
            if sim_frames:
                # For Shot 2 (Gap & Curve), show real 15 cm gap hold (4.1..6.2s) then real 90-deg left curve (11.6s+)
                if "LANE GAP" in title and shot_local_t >= 2.1:
                    sim_t = 11.6 + (shot_local_t - 2.1)
                else:
                    sim_t = sim_t0 + shot_local_t
                s_idx = min(len(sim_frames) - 1, max(0, int(round(sim_t * 60.0))))
                pane = sim_frames[s_idx][70:785, 706:1142]
                pip_w, pip_h = 330, 485
                pip = cv2.resize(pane, (pip_w, pip_h), interpolation=cv2.INTER_AREA)
                x0, y0 = 1920 - pip_w - 32, 56
                cv2.rectangle(out, (x0 - 4, y0 - 30), (x0 + pip_w + 4, y0 + pip_h + 4), (15, 23, 42), -1)
                out[y0 : y0 + pip_h, x0 : x0 + pip_w] = pip
                pip_header_pos = (x0 + 8, y0 - 24)
            else:
                pip_header_pos = None

            # Crisp typography via Pillow
            pil = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB))
            draw = ImageDraw.Draw(pil, "RGBA")
            if pip_header_pos is not None:
                draw.text(pip_header_pos, "LIVE AUTOCAR OPENCV VISION", fill=(56, 189, 248, 255), font=f_tag)

            # Bottom-left glass mission caption
            draw.rounded_rectangle((36, 946, 700, 1042), radius=14, fill=(15, 23, 42, 206), outline=(56, 189, 248, 210), width=2)
            draw.rectangle((36, 946, 46, 1042), fill=(56, 189, 248, 255))
            draw.text((64, 958), title, fill=(248, 250, 252, 255), font=f_title)
            draw.text((64, 998), subtitle, fill=(148, 163, 184, 255), font=f_sub)

            composed = cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)
            vw.write(composed)

            if idx % 6 == 0 and len(gif_frames) < 110:
                gif_frames.append(Image.fromarray(cv2.cvtColor(cv2.resize(composed, (720, 405)), cv2.COLOR_BGR2RGB)))
            idx += 1
    finally:
        cap.release()
        vw.release()

    # Mux rendered HUD video with original crossfaded smartphone audio from phone_mp4!
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(raw_avi),
        "-i",
        str(phone_mp4),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        *pick_h264_encoder(),
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "copy",
        "-shortest",
        "-movflags",
        "+faststart",
        str(out_showcase),
    ]
    subprocess.run(cmd, check=True)
    raw_avi.unlink(missing_ok=True)

    if gif_frames:
        gif_frames[0].save(out_gif, save_all=True, append_images=gif_frames[1:], duration=95, loop=0, optimize=True)


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")) if MANIFEST_PATH.exists() else {}

    found = [
        (CLIPS_DIR / name, f"{idx:02d}  |  {title}", sub, sim_off)
        for idx, (name, title, sub, sim_off) in enumerate(
            [(n, t, s, o) for n, t, s, o in SHOT_SPECS if (CLIPS_DIR / n).exists()],
            start=1,
        )
    ]
    if not found:
        print(f"No clips found in {CLIPS_DIR}.", file=sys.stderr)
        print("Generate clip_01.mp4 .. clip_04.mp4 in Google Flow using docs/showcase/i2v-kit/PROMPTS.md and retry.", file=sys.stderr)
        sys.exit(1)

    fade_s = 0.25
    with tempfile.TemporaryDirectory(prefix="autocar_i2v_") as tmp:
        tmp_dir = Path(tmp)
        norm_clips: list[tuple[Path, float]] = []
        clip_windows: list[tuple[float, float, str, str, float]] = []
        cursor = 0.0

        for i, (clip_path, title, sub, sim_off) in enumerate(found):
            cfg = manifest.get(clip_path.name, {})
            dst = tmp_dir / f"norm_{i:02d}.mp4"
            dur = normalize_clip(clip_path, dst, cfg.get("start"), cfg.get("end"))
            norm_clips.append((dst, dur))
            t0 = cursor if i == 0 else max(0.0, cursor - fade_s)
            t1 = t0 + dur
            clip_windows.append((t0, t1, title, sub, sim_off))
            cursor = t1
            print(f"Normalized {clip_path.name} -> {dur:.2f} s")

        stitch_with_audio_crossfade(norm_clips, OUT_PHONE, fade_s=fade_s)
        print(f"Created raw handheld phone cut:  {OUT_PHONE}")

        render_hud_showcase(OUT_PHONE, clip_windows, OUT_SHOWCASE, OUT_GIF)
        print(f"Created HUD showcase cut:        {OUT_SHOWCASE}")
        print(f"Updated README preview GIF:      {OUT_GIF}")


if __name__ == "__main__":
    main()
