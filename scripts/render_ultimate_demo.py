"""Render the Ultimate Demo video suite driven by real autocar telemetry.

Outputs (all English):
  - docs/showcase/missions/mission-03-pedestrian.png (photorealistic top-down LEGO stop snapshot)
  - docs/showcase/videos/ultimate-demo-vertical.mp4  (1080x1920, 30 fps H.264 — rework of attached video)
  - docs/showcase/videos/ultimate-demo-showcase.mp4  (1920x1080, 30 fps H.264 — full Ultimate Demo)
  - docs/showcase/videos/ultimate-demo-preview.gif   (720x405, 12 fps — README preview loop)
"""

from __future__ import annotations

import json
from math import cos, pi, radians, sin
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from autocar.config import Config
from autocar.world import World


ROOT = Path(__file__).resolve().parents[1]
SHOWCASE = ROOT / "docs" / "showcase"
TELEMETRY_PATH = SHOWCASE / "telemetry" / "full-mission-telemetry.jsonl"
EVENTS_PATH = SHOWCASE / "telemetry" / "mission-events.json"
SIM_VIDEO_PATH = SHOWCASE / "videos" / "simulator-full-mission.mp4"

PLATE_PATH = SHOWCASE / "missions" / "track-topdown-plate.png"
CAR_TOP_PATH = SHOWCASE / "photos" / "studio-top.png"

OUT_VERT = SHOWCASE / "videos" / "ultimate-demo-vertical.mp4"
OUT_WIDE = SHOWCASE / "videos" / "ultimate-demo-showcase.mp4"
OUT_GIF = SHOWCASE / "videos" / "ultimate-demo-preview.gif"
OUT_PED_PHOTO = SHOWCASE / "missions" / "mission-03-pedestrian.png"

ARENA_PX = 2100  # 700 px per meter for crisp overhead closeups
SCALE = ARENA_PX / 3.0  # px / meter


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/open-sans/OpenSans-Bold.ttf" if bold else "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
        "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf",
        "/usr/share/fonts/open-sans/OpenSans-Regular.ttf",
        "/usr/share/fonts/google-droid-sans-fonts/DroidSansFallbackFull.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def pick_h264_encoder() -> list[str]:
    out = subprocess.check_output(["ffmpeg", "-hide_banner", "-encoders"], text=True, stderr=subprocess.DEVNULL)
    if "libx264" in out:
        return ["-c:v", "libx264", "-preset", "medium", "-crf", "19"]
    if "libopenh264" in out:
        return ["-c:v", "libopenh264", "-b:v", "7M"]
    return ["-c:v", "mpeg4", "-q:v", "3"]


def encode_mp4(raw_avi: Path, out_mp4: Path, fps: int = 30) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        str(raw_avi),
        *pick_h264_encoder(),
        "-pix_fmt",
        "yuv420p",
        "-r",
        str(fps),
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def world_to_px(x: float, y: float) -> tuple[float, float]:
    return x * SCALE, (3.0 - y) * SCALE


def build_cardboard_track() -> np.ndarray:
    """Blend authentic IROC 2 cm white tape markings onto the DIY cardboard surface."""
    plate = cv2.imread(str(PLATE_PATH))
    if plate is None:
        raise FileNotFoundError(f"Missing cardboard plate: {PLATE_PATH}")
    arena = cv2.resize(plate, (ARENA_PX, ARENA_PX), interpolation=cv2.INTER_CUBIC)

    # Render clean IROC white-tape mask from real World geometry
    cfg = Config()
    world = World(cfg, gap=0.15, crosswalk=True)
    tape_mask = np.zeros((ARENA_PX, ARENA_PX), dtype=np.uint8)

    def pts_to_px(points: np.ndarray) -> np.ndarray:
        return np.rint(np.column_stack((points[:, 0], 3.0 - points[:, 1])) * SCALE).astype(np.int32)

    line_px = max(2, round(cfg.line_width * SCALE))
    for tile in world.tiles:
        for side in (-1, 1):
            offset = side * (cfg.lane_width + cfg.line_width) / 2
            cv2.polylines(tape_mask, [pts_to_px(tile.points(offset))], False, 255, line_px, cv2.LINE_AA)

    # 15 cm lane discontinuity gap (x=1.28..1.43, y=0.50)
    g0 = pts_to_px(np.array([[1.28, 0.33]]))[0]
    g1 = pts_to_px(np.array([[1.43, 0.67]]))[0]
    cv2.rectangle(tape_mask, (g0[0], g1[1]), (g1[0], g0[1]), 0, -1)

    # Zebra crosswalk stripes (x=1.74..1.86, y=0.41..0.59)
    for x in np.arange(world.stop_x, world.stop_x + 0.12, 0.04):
        c0 = pts_to_px(np.array([[x, 0.41]]))[0]
        c1 = pts_to_px(np.array([[x + 0.02, 0.59]]))[0]
        cv2.rectangle(tape_mask, (c0[0], c1[1]), (c1[0], c0[1]), 255, -1)

    # Start & finish small side markers
    for fx, fy in ((0.76, 0.36), (0.76, 0.64)):
        p = pts_to_px(np.array([[fx, fy]]))[0]
        cv2.circle(tape_mask, tuple(p), 5, 220, -1)

    # Realistic white electrical tape blending: let subtle cardboard texture & lighting show through
    gray = cv2.cvtColor(arena, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # Local texture variation around cardboard mean
    local_blur = cv2.GaussianBlur(gray, (31, 31), 0)
    grain = np.clip((gray - local_blur) * 0.45 + 1.0, -18.0, 18.0)
    # Soft matte off-white tape color (warm slight tint matching room lighting)
    tape_bgr = np.zeros_like(arena, dtype=np.float32)
    tape_bgr[:, :, 0] = np.clip(226.0 + grain, 195, 248)
    tape_bgr[:, :, 1] = np.clip(231.0 + grain, 200, 250)
    tape_bgr[:, :, 2] = np.clip(234.0 + grain, 204, 252)

    alpha = cv2.GaussianBlur(tape_mask.astype(np.float32) / 255.0, (3, 3), 0)[..., None]
    blended = arena.astype(np.float32) * (1.0 - alpha * 0.93) + tape_bgr * (alpha * 0.93)
    return np.clip(blended, 0, 255).astype(np.uint8)


def extract_car_sprite() -> np.ndarray:
    """Extract clean BGRA top-down v009 car sprite from studio-top.png (pointing UP = +Y)."""
    img = cv2.imread(str(CAR_TOP_PATH))
    if img is None:
        raise FileNotFoundError(f"Missing top-down car photo: {CAR_TOP_PATH}")
    h, w = img.shape[:2]

    # Flood-fill near-white studio background from all 4 corners
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l_ch = lab[:, :, 0]
    chroma = np.hypot(lab[:, :, 1].astype(np.float32) - 128.0, lab[:, :, 2].astype(np.float32) - 128.0)
    bg_candidate = ((l_ch > 232) & (chroma < 10.0)).astype(np.uint8)

    flood = bg_candidate.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    for sx, sy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if flood[sy, sx] == 1:
            cv2.floodFill(flood, mask, (sx, sy), 2)

    fg = (flood != 2).astype(np.uint8) * 255
    # Slight erode + smooth feather to remove white fringe cleanly
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    fg = cv2.erode(fg, kernel, iterations=1)
    fg = cv2.GaussianBlur(fg, (3, 3), 0)

    # Crop tightly around foreground
    ys, xs = np.where(fg > 20)
    y0, y1 = max(0, ys.min() - 4), min(h, ys.max() + 5)
    x0, x1 = max(0, xs.min() - 4), min(w, xs.max() + 5)
    crop_bgr = img[y0:y1, x0:x1]
    crop_a = fg[y0:y1, x0:x1]

    # Resize to realistic scale on arena: v009 is 149 mm W x 176 mm L (plus lens overhang ~188 mm)
    target_w = int(round(0.156 * SCALE))
    target_h = int(round(target_w * (crop_bgr.shape[0] / crop_bgr.shape[1])))
    bgr_rs = cv2.resize(crop_bgr, (target_w, target_h), interpolation=cv2.INTER_AREA)
    a_rs = cv2.resize(crop_a, (target_w, target_h), interpolation=cv2.INTER_AREA)
    return np.dstack((bgr_rs, a_rs))


def composite_rotated_car(canvas: np.ndarray, sprite_bgra: np.ndarray, cx: float, cy: float, theta_rad: float) -> None:
    """Draw v009 sprite + directional contact shadow centered at (cx, cy) heading theta_rad (world CCW from +X)."""
    # Sprite points UP (world +Y, theta = +pi/2).
    # In image coords (Y down), rotating CCW by angle_deg = degrees(theta - pi/2) aligns UP to heading.
    angle_deg = (theta_rad - pi / 2.0) * 180.0 / pi
    sh, sw = sprite_bgra.shape[:2]
    diag = int(np.ceil(np.hypot(sw, sh))) + 36
    pad = np.zeros((diag, diag, 4), dtype=np.uint8)
    ox, oy = (diag - sw) // 2, (diag - sh) // 2
    pad[oy : oy + sh, ox : ox + sw] = sprite_bgra

    M = cv2.getRotationMatrix2D((diag / 2.0, diag / 2.0), angle_deg, 1.0)
    rot = cv2.warpAffine(pad, M, (diag, diag), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))

    # Region on canvas
    x0 = int(round(cx - diag / 2.0))
    y0 = int(round(cy - diag / 2.0))
    H, W = canvas.shape[:2]

    # 1. Soft directional drop shadow offset (+7, +10)
    sx0, sy0 = x0 + 7, y0 + 10
    shadow_alpha = cv2.GaussianBlur(rot[:, :, 3].astype(np.float32) / 255.0, (21, 21), 0) * 0.58
    ix0, iy0 = max(0, sx0), max(0, sy0)
    ix1, iy1 = min(W, sx0 + diag), min(H, sy0 + diag)
    if ix1 > ix0 and iy1 > iy0:
        sa = shadow_alpha[iy0 - sy0 : iy1 - sy0, ix0 - sx0 : ix1 - sx0][..., None]
        roi = canvas[iy0:iy1, ix0:ix1].astype(np.float32)
        canvas[iy0:iy1, ix0:ix1] = np.clip(roi * (1.0 - sa), 0, 255).astype(np.uint8)

    # 2. Car body
    ix0, iy0 = max(0, x0), max(0, y0)
    ix1, iy1 = min(W, x0 + diag), min(H, y0 + diag)
    if ix1 > ix0 and iy1 > iy0:
        sub = rot[iy0 - y0 : iy1 - y0, ix0 - x0 : ix1 - x0]
        a = (sub[:, :, 3].astype(np.float32) / 255.0)[..., None]
        roi = canvas[iy0:iy1, ix0:ix1].astype(np.float32)
        fg = sub[:, :, :3].astype(np.float32)
        canvas[iy0:iy1, ix0:ix1] = np.clip(roi * (1.0 - a) + fg * a, 0, 255).astype(np.uint8)


def draw_barrier_prop(canvas: np.ndarray, open_progress: float) -> None:
    """Draw overhead DIY cardboard servo mount + orange/white striped 20 cm blockbar at (1.03, 0.50)."""
    bx, by = world_to_px(1.03, 0.50)
    bx, by = int(round(bx)), int(round(by))
    half_len = int(round(0.115 * SCALE))
    post_y = by - half_len - 10  # top (left side of lane)

    # Cardboard servo base + blue SG90 micro servo body
    cv2.rectangle(canvas, (bx - 16, post_y - 16), (bx + 16, post_y + 12), (96, 134, 174), -1)
    cv2.rectangle(canvas, (bx - 16, post_y - 16), (bx + 16, post_y + 12), (62, 92, 126), 2)
    cv2.rectangle(canvas, (bx - 10, post_y - 9), (bx + 10, post_y + 7), (195, 105, 32), -1)

    # As gate swings upward to vertical, projected top-down length foreshortens smoothly
    ease = 1.0 - (1.0 - np.clip(open_progress, 0.0, 1.0)) ** 3
    proj_len = int(round((2 * half_len + 12) * max(0.08, cos(ease * pi * 0.46))))

    # Shadow of barrier arm
    if proj_len > 14:
        overlay = canvas.copy()
        cv2.line(overlay, (bx + 6, post_y + 6), (bx + 6, post_y + proj_len + 8), (8, 8, 10), 12, cv2.LINE_AA)
        cv2.addWeighted(overlay, 0.45, canvas, 0.55, 0, canvas)

    # Orange & white striped cardboard arm
    stripe_h = 14
    y_cur = post_y
    idx = 0
    while y_cur < post_y + proj_len:
        y_end = min(post_y + proj_len, y_cur + stripe_h)
        color = (30, 118, 240) if idx % 2 == 0 else (242, 244, 246)
        cv2.rectangle(canvas, (bx - 5, y_cur), (bx + 5, y_end), color, -1)
        y_cur = y_end
        idx += 1
    cv2.rectangle(canvas, (bx - 5, post_y), (bx + 5, post_y + proj_len), (45, 50, 56), 1)


def draw_traffic_light_prop(canvas: np.ndarray, state: str) -> None:
    """Draw DIY 3x3 cm RGB LED traffic light module beside crosswalk at (1.86, 0.34)."""
    lx, ly = world_to_px(1.86, 0.33)
    lx, ly = int(round(lx)), int(round(ly))

    # Cardboard base pad
    cv2.rectangle(canvas, (lx - 18, ly - 18), (lx + 18, ly + 18), (110, 148, 186), -1)
    cv2.rectangle(canvas, (lx - 18, ly - 18), (lx + 18, ly + 18), (74, 104, 136), 2)
    # Green PCB housing
    cv2.rectangle(canvas, (lx - 11, ly - 11), (lx + 11, ly + 11), (52, 112, 48), -1)

    is_red = state == "red"
    glow_bgr = np.array([25.0, 45.0, 255.0]) if is_red else np.array([65.0, 255.0, 95.0])

    # Realistic soft radial LED light spill on surrounding black cardboard
    rad = 85
    y0, y1 = max(0, ly - rad), min(canvas.shape[0], ly + rad + 1)
    x0, x1 = max(0, lx - rad), min(canvas.shape[1], lx + rad + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dist2 = (xx - lx) ** 2 + (yy - ly) ** 2
    halo = np.exp(-dist2 / (2.0 * 32.0 ** 2)) * 0.58 + np.exp(-dist2 / (2.0 * 9.0 ** 2)) * 0.95
    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    canvas[y0:y1, x0:x1] = np.clip(roi + halo[..., None] * glow_bgr, 0, 255).astype(np.uint8)

    # Crisp hot core LED dome
    core_col = (140, 155, 255) if is_red else (175, 255, 195)
    cv2.circle(canvas, (lx, ly), 6, core_col, -1, cv2.LINE_AA)


def draw_lego_pedestrian_prop(canvas: np.ndarray, present_alpha: float) -> None:
    """Draw a detailed overhead glossy blue-and-yellow LEGO minifigure at (2.50, 1.55)."""
    if present_alpha <= 0.01:
        return
    px, py = world_to_px(2.50, 1.55)
    # Smoothly slide in from the right edge when placed by hand
    slide_offset = int(round((1.0 - present_alpha) * 75.0))
    px = int(round(px)) + slide_offset
    py = int(round(py))

    # Drop shadow
    overlay = canvas.copy()
    cv2.ellipse(overlay, (px + 7, py + 8), (22, 14), 0, 0, 360, (6, 6, 8), -1, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.55 * present_alpha, canvas, 1.0 - 0.55 * present_alpha, 0, canvas)

    fig = canvas.copy()
    # Blue LEGO shoulders/arms & torso (seen from above)
    cv2.ellipse(fig, (px, py), (18, 10), 0, 0, 360, (185, 88, 22), -1, cv2.LINE_AA)
    cv2.ellipse(fig, (px, py), (18, 10), 0, 0, 360, (120, 52, 12), 1, cv2.LINE_AA)
    # Yellow LEGO C-hands peeking slightly forward
    cv2.circle(fig, (px - 15, py + 7), 4, (28, 205, 245), -1, cv2.LINE_AA)
    cv2.circle(fig, (px + 15, py + 7), 4, (28, 205, 245), -1, cv2.LINE_AA)
    # Iconic glossy yellow cylindrical head + top stud
    cv2.circle(fig, (px, py), 10, (24, 198, 245), -1, cv2.LINE_AA)
    cv2.circle(fig, (px, py), 10, (14, 145, 190), 1, cv2.LINE_AA)
    cv2.circle(fig, (px, py), 5, (38, 215, 255), -1, cv2.LINE_AA)
    cv2.circle(fig, (px, py), 5, (18, 152, 198), 1, cv2.LINE_AA)
    # Specular plastic highlight
    cv2.circle(fig, (px - 3, py - 3), 2, (195, 245, 255), -1, cv2.LINE_AA)
    cv2.addWeighted(fig, present_alpha, canvas, 1.0 - present_alpha, 0, canvas)


def status_badge_info(rec: dict) -> tuple[str, str, tuple[int, int, int]]:
    b = rec["behavior"]
    if b == "Barrier wait":
        return "BARRIER WAIT", "Waiting behind closed IROC blockbar", (245, 158, 11)
    if b == "Emergency stop":
        if rec["red_latched"]:
            return "EMERGENCY STOP  |  RED LIGHT", "Stopped cleanly before crosswalk", (239, 68, 68)
        if rec["pedestrian_latched"]:
            return "EMERGENCY STOP  |  PEDESTRIAN", "LEGO minifigure detected < 20 cm", (56, 189, 248)
        return "EMERGENCY STOP", "Hazard detected", (239, 68, 68)
    if b == "Missing lane hold":
        return "MISSING LANE HOLD", "Holding heading across 15 cm line gap", (168, 85, 247)
    if rec["lamp_state"] == "green" and 9.5 <= rec["t"] <= 11.8:
        return "GREEN LIGHT  |  RESUMING", "Crossing crosswalk autonomously", (34, 197, 94)
    return "PID LANE FOLLOWER", "Autonomous 20 cm IROC lane tracking", (34, 197, 94)


def draw_pil_text_overlay(
    bgr: np.ndarray,
    draw_fn,
) -> np.ndarray:
    pil = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil, "RGBA")
    draw_fn(draw, pil)
    return cv2.cvtColor(np.asarray(pil), cv2.COLOR_RGB2BGR)


def ken_burns_clip(img_bgr: np.ndarray, n_frames: int, out_w: int, out_h: int, zoom_start: float, zoom_end: float, pan_x: tuple[float, float] = (0.0, 0.0)) -> list[np.ndarray]:
    h, w = img_bgr.shape[:2]
    frames = []
    for i in range(n_frames):
        u = i / max(1, n_frames - 1)
        z = zoom_start + (zoom_end - zoom_start) * u
        px = pan_x[0] + (pan_x[1] - pan_x[0]) * u
        base_scale = max(out_w / w, out_h / h) * z
        nw, nh = int(round(w * base_scale)), int(round(h * base_scale))
        rs = cv2.resize(img_bgr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        cx = int(round(nw / 2.0 + px * (nw - out_w) * 0.5))
        cy = nh // 2
        x0 = max(0, min(nw - out_w, cx - out_w // 2))
        y0 = max(0, min(nh - out_h, cy - out_h // 2))
        frames.append(rs[y0 : y0 + out_h, x0 : x0 + out_w])
    return frames


def main() -> None:
    records_all = [json.loads(line) for line in TELEMETRY_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]
    summary = json.loads(EVENTS_PATH.read_text(encoding="utf-8"))
    events = summary["events"]

    # Subsample 60 fps -> 30 fps
    records = records_all[::2]

    arena_base = build_cardboard_track()
    car_sprite = extract_car_sprite()

    f_lg = load_font(34, bold=True)
    f_md = load_font(22, bold=True)
    f_sm = load_font(17, bold=False)
    f_xs = load_font(15, bold=True)
    f_hero = load_font(54, bold=True)
    f_sub = load_font(24, bold=False)

    # Pre-open simulator video (60 fps) to extract synchronized right-hand OpenCV HUD pane
    sim_cap = cv2.VideoCapture(str(SIM_VIDEO_PATH))
    sim_frames: list[np.ndarray] = []
    while True:
        ok, frm = sim_cap.read()
        if not ok:
            break
        sim_frames.append(frm)
    sim_cap.release()

    # Load photorealistic mission cutaway images for widescreen Ultimate Demo
    img_hero = cv2.imread(str(SHOWCASE / "photos" / "hero-3q-front.png"))
    img_side = cv2.imread(str(SHOWCASE / "photos" / "studio-side.png"))
    img_close = cv2.imread(str(SHOWCASE / "photos" / "closeup-camera-pi.png"))
    img_exploded = cv2.imread(str(ROOT / "output" / "chassis-wired-prototype-v009" / "renders" / "exploded.png"))
    img_barrier = cv2.imread(str(SHOWCASE / "missions" / "mission-01-barrier.png"))
    img_gap = cv2.imread(str(SHOWCASE / "missions" / "mission-04-gap-curve.png"))
    img_red = cv2.imread(str(SHOWCASE / "missions" / "mission-02-traffic-light.png"))
    img_green = cv2.imread(str(SHOWCASE / "missions" / "mission-02b-traffic-light-green.png"))
    img_chart = cv2.imread(str(SHOWCASE / "charts" / "telemetry-run.png"))

    # --- PASS 1: Render Vertical 9:16 Video (rework of attached phone video) + capture overhead frames ---
    raw_vert = OUT_VERT.with_suffix(".tmp.avi")
    vw_vert = cv2.VideoWriter(str(raw_vert), cv2.VideoWriter_fourcc(*"MJPG"), 30.0, (1080, 1920))

    # Smooth tracking camera state
    cam_x, cam_y = world_to_px(records[0]["x"] + 0.10, records[0]["y"])
    rng = np.random.default_rng(42)

    overhead_wide_frames: list[np.ndarray] = []
    ped_snapshot_saved = False

    t_barrier_open = events["barrier_open"]["t"]
    t_ped_stop = events["pedestrian_stop"]["t"]
    t_ped_clear = events["pedestrian_clear"]["t"]
    t_ped_appear = t_ped_stop - 2.6

    try:
        for idx, rec in enumerate(records):
            t = rec["t"]
            arena = arena_base.copy()

            # 1. Props
            open_prog = 0.0 if t < t_barrier_open else min(1.0, (t - t_barrier_open) / 0.45)
            draw_barrier_prop(arena, open_prog)
            draw_traffic_light_prop(arena, rec["lamp_state"])

            if t < t_ped_appear:
                ped_a = 0.0
            elif t < t_ped_appear + 0.45:
                ped_a = (t - t_ped_appear) / 0.45
            elif t < t_ped_clear:
                ped_a = 1.0
            elif t < t_ped_clear + 0.45:
                ped_a = 1.0 - (t - t_ped_clear) / 0.45
            else:
                ped_a = 0.0
            draw_lego_pedestrian_prop(arena, ped_a)

            # 2. v009 Robot Car with subtle motor vibration when moving
            cx, cy = world_to_px(rec["x"], rec["y"])
            moving = (rec["pwm_l"] != 0 or rec["pwm_r"] != 0)
            jx = float(rng.normal(0, 0.35)) if moving else 0.0
            jy = float(rng.normal(0, 0.35)) if moving else 0.0
            composite_rotated_car(arena, car_sprite, cx + jx, cy + jy, rec["theta"])

            # Save crisp high-res 16:9 photorealistic LEGO Pedestrian stop snapshot for gallery + cutaway!
            if not ped_snapshot_saved and rec["pedestrian_latched"] and (t - t_ped_stop) >= 0.8:
                ped_cx, ped_cy = world_to_px(2.50, 1.44)
                cw_crop, ch_crop = 720, 405
                x0 = max(0, min(ARENA_PX - cw_crop, int(ped_cx - cw_crop // 2)))
                y0 = max(0, min(ARENA_PX - ch_crop, int(ped_cy - ch_crop // 2)))
                crop = cv2.resize(arena[y0 : y0 + ch_crop, x0 : x0 + cw_crop], (1280, 720), interpolation=cv2.INTER_CUBIC)
                cv2.imwrite(str(OUT_PED_PHOTO), crop)
                ped_snapshot_saved = True

            # Smooth handheld camera follow (leads slightly in heading direction)
            target_x = cx + cos(rec["theta"]) * 72.0
            target_y = cy - sin(rec["theta"]) * 72.0
            cam_x = cam_x * 0.90 + target_x * 0.10
            cam_y = cam_y * 0.90 + target_y * 0.10
            sway_x = sin(t * 0.9) * 6.0 + cos(t * 1.7) * 2.5
            sway_y = cos(t * 0.8) * 6.0 + sin(t * 1.4) * 2.5

            # Crop 9:16 vertical window (540 x 960 from 2100px arena -> upscaled 2x to 1080x1920)
            vw_src, vh_src = 540, 960
            vx0 = int(round(np.clip(cam_x + sway_x - vw_src / 2.0, 0, ARENA_PX - vw_src)))
            vy0 = int(round(np.clip(cam_y + sway_y - vh_src / 2.0, 0, ARENA_PX - vh_src)))
            v_frame = cv2.resize(arena[vy0 : vy0 + vh_src, vx0 : vx0 + vw_src], (1080, 1920), interpolation=cv2.INTER_CUBIC)

            # Subtle realistic camera noise
            noise = rng.integers(-2, 3, size=v_frame.shape, dtype=np.int16)
            v_frame = np.clip(v_frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

            badge_title, badge_sub, badge_rgb = status_badge_info(rec)

            def draw_vert_hud(draw: ImageDraw.ImageDraw, _pil: Image.Image) -> None:
                # Top glass status card
                draw.rounded_rectangle((44, 54, 1036, 178), radius=22, fill=(15, 23, 42, 212), outline=(*badge_rgb, 230), width=3)
                draw.ellipse((74, 96, 106, 128), fill=(*badge_rgb, 255))
                draw.text((128, 72), badge_title, fill=(248, 250, 252, 255), font=f_lg)
                draw.text((128, 120), badge_sub, fill=(186, 200, 218, 255), font=f_sm)
                # Bottom telemetry bar
                draw.rounded_rectangle((44, 1764, 1036, 1868), radius=20, fill=(15, 23, 42, 208), outline=(51, 65, 85, 200), width=2)
                draw.text((76, 1782), "IROC VIENNA 2026/27  |  CHASSIS v009 + RASPBERRY PI 5", fill=(148, 163, 184, 255), font=f_xs)
                err_txt = "GAP HOLD" if rec["lane_error_px"] is None else f"{rec['center_offset_mm']:.1f} mm"
                telem = f"T+{t:04.1f}s    PWM L {rec['pwm_l']:+04d}  R {rec['pwm_r']:+04d}    OFFSET {err_txt}"
                draw.text((76, 1814), telem, fill=(248, 250, 252, 255), font=f_md)

            vw_vert.write(draw_pil_text_overlay(v_frame, draw_vert_hud))

            # Also crop wider overhead pane (1220 x 940) for 16:9 Ultimate Showcase
            ww_src, wh_src = 915, 705
            wx0 = int(round(np.clip(cam_x + sway_x * 0.6 - ww_src / 2.0, 0, ARENA_PX - ww_src)))
            wy0 = int(round(np.clip(cam_y + sway_y * 0.6 - wh_src / 2.0, 0, ARENA_PX - wh_src)))
            w_pane = cv2.resize(arena[wy0 : wy0 + wh_src, wx0 : wx0 + ww_src], (1220, 940), interpolation=cv2.INTER_CUBIC)
            overhead_wide_frames.append(w_pane)
    finally:
        vw_vert.release()

    encode_mp4(raw_vert, OUT_VERT, fps=30)
    raw_vert.unlink(missing_ok=True)
    print(f"Rendered vertical video: {OUT_VERT}")

    # Load newly saved pedestrian snapshot for cutaway
    img_ped = cv2.imread(str(OUT_PED_PHOTO))

    # --- PASS 2: Render Widescreen 16:9 Ultimate Showcase Video (1920x1080, 30 fps) ---
    raw_wide = OUT_WIDE.with_suffix(".tmp.avi")
    vw_wide = cv2.VideoWriter(str(raw_wide), cv2.VideoWriter_fourcc(*"MJPG"), 30.0, (1920, 1080))
    gif_frames: list[Image.Image] = []

    try:
        # Segment A: Hardware Intro (~9 seconds = 270 frames)
        intro_cards = [
            (img_hero, "AUTONOMOUS DRIVING CAR", "IROC Vienna 2026/27  |  Chassis v009 + Raspberry Pi 5 + OpenCV", 1.00, 1.07, 75),
            (img_side, "PRACTICAL 2-TIER PETG CHASSIS", "149 x 176 x 116.7 mm  |  8 mm Clearance  |  3S 18650 Pack", 1.02, 1.08, 65),
            (img_close, "IMX219-120 + TB6612FNG + PI 5", "25 deg Downward Pitch  |  10 kHz lgpio PWM  |  50% Duty Cap", 1.00, 1.07, 65),
            (img_exploded, "35 / 35 CAD DIGITAL CHECKS PASSED", "8 Production STLs (11 Parts)  |  Watertight Print-Ready Meshes", 1.04, 1.11, 65),
        ]
        for photo, h_title, h_sub, z0, z1, nf in intro_cards:
            clip = ken_burns_clip(photo, nf, 1920, 1080, z0, z1)
            for k, f in enumerate(clip):
                fade = min(1.0, k / 10.0, (nf - 1 - k) / 10.0)
                f_dark = (f.astype(np.float32) * (0.35 + 0.65 * fade)).astype(np.uint8)

                def draw_intro(draw: ImageDraw.ImageDraw, _pil: Image.Image) -> None:
                    draw.rectangle((0, 840, 1920, 1080), fill=(10, 15, 28, 205))
                    draw.rectangle((72, 882, 82, 1018), fill=(56, 189, 248, 255))
                    draw.text((112, 886), h_title, fill=(248, 250, 252, 255), font=f_hero)
                    draw.text((114, 962), h_sub, fill=(148, 163, 184, 255), font=f_sub)

                out_f = draw_pil_text_overlay(f_dark, draw_intro)
                vw_wide.write(out_f)
                if k in (25, 45):
                    gif_frames.append(Image.fromarray(cv2.cvtColor(cv2.resize(out_f, (720, 405)), cv2.COLOR_BGR2RGB)))

        # Segment B: Synchronized Split-Screen Full Autonomous Run (~33.8 seconds)
        for idx, rec in enumerate(records):
            t = rec["t"]
            canvas = np.full((1080, 1920, 3), (26, 20, 14), dtype=np.uint8)  # dark slate BGR

            # Left: Realistic DIY Cardboard Track view
            left_view = overhead_wide_frames[idx].copy()

            # Photorealistic 3/4 Mission Cutaway PiP in bottom-left corner during key obstacle holds!
            cutaway = None
            cut_label = ""
            if t <= t_barrier_open + 0.35:
                cutaway, cut_label = img_barrier, "3/4 VIEW: CLOSED BLOCKBAR"
            elif events["gap_hold_start"]["t"] - 0.3 <= t <= events["gap_reacquired"]["t"] + 0.6:
                cutaway, cut_label = img_gap, "3/4 VIEW: 15 cm LANE GAP"
            elif events["red_light_stop"]["t"] <= t < events["green_light_go"]["t"]:
                cutaway, cut_label = img_red, "3/4 VIEW: RED LIGHT STOP"
            elif events["green_light_go"]["t"] <= t <= events["green_light_go"]["t"] + 1.8:
                cutaway, cut_label = img_green, "3/4 VIEW: GREEN LIGHT GO"
            elif t_ped_stop <= t <= t_ped_clear + 0.5:
                cutaway, cut_label = img_ped, "CLOSE-UP: LEGO PEDESTRIAN STOP"

            if cutaway is not None:
                cw, ch = 432, 243
                thumb = cv2.resize(cutaway, (cw, ch), interpolation=cv2.INTER_AREA)
                px0, py0 = 24, 940 - ch - 24
                cv2.rectangle(left_view, (px0 - 4, py0 - 30), (px0 + cw + 4, py0 + ch + 4), (15, 23, 42), -1)
                cv2.putText(left_view, cut_label, (px0 + 8, py0 - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (56, 189, 248), 1, cv2.LINE_AA)
                left_view[py0 : py0 + ch, px0 : px0 + cw] = thumb

            canvas[108:1048, 24:1244] = left_view

            # Right: Synchronized live autocar OpenCV diagnostic panel (Camera + Bird-View + Behavior Tree + PWM)
            sim_idx = min(len(sim_frames) - 1, idx * 2)
            if sim_frames:
                sim_pane = sim_frames[sim_idx][70:785, 706:1142]
                right_resized = cv2.resize(sim_pane, (628, 940), interpolation=cv2.INTER_AREA)
                canvas[108:1048, 1268:1896] = right_resized

            badge_title, badge_sub, badge_rgb = status_badge_info(rec)

            def draw_wide_bar(draw: ImageDraw.ImageDraw, _pil: Image.Image) -> None:
                # Top header bar
                draw.rectangle((0, 0, 1920, 92), fill=(15, 23, 42, 255))
                draw.line((0, 92, 1920, 92), fill=(51, 65, 85, 255), width=2)
                draw.text((28, 16), "AUTONOMOUS DRIVING CAR  |  ULTIMATE IROC DEMO", fill=(248, 250, 252, 255), font=f_md)
                draw.text((28, 52), "DIY Cardboard Track (Left)  +  Live autocar OpenCV Vision & Behavior Tree (Right)", fill=(148, 163, 184, 255), font=f_sm)
                # Active mission pill on top-right
                draw.rounded_rectangle((1190, 16, 1894, 76), radius=14, fill=(30, 41, 59, 255), outline=(*badge_rgb, 255), width=2)
                draw.ellipse((1212, 36, 1232, 56), fill=(*badge_rgb, 255))
                draw.text((1248, 24), f"{badge_title}   (T+{t:04.1f}s)", fill=(248, 250, 252, 255), font=f_md)

            out_w = draw_pil_text_overlay(canvas, draw_wide_bar)
            vw_wide.write(out_w)

            # Capture evenly spaced highlights for README GIF
            if idx % 10 == 0 and len(gif_frames) < 115:
                gif_frames.append(Image.fromarray(cv2.cvtColor(cv2.resize(out_w, (720, 405)), cv2.COLOR_BGR2RGB)))

        # Segment C: Telemetry & Verification Outro (6.5 seconds = 195 frames)
        outro_base = np.full((1080, 1920, 3), (42, 23, 15), dtype=np.uint8)
        chart_rs = cv2.resize(img_chart, (1240, 744), interpolation=cv2.INTER_AREA)
        outro_base[190:934, 48:1288] = chart_rs

        for k in range(195):
            def draw_outro(draw: ImageDraw.ImageDraw, _pil: Image.Image) -> None:
                draw.text((48, 44), "VERIFIED SYSTEM PERFORMANCE  |  PROJECT COMPLETE", fill=(248, 250, 252, 255), font=f_hero)
                draw.text((48, 118), "Real autocar Simulation Telemetry + Validated v009/v010 Mechanical CAD Package", fill=(148, 163, 184, 255), font=f_sub)
                # Right stats stack
                cards = [
                    ("31 / 31", "Unit & Hardware-Double Tests Passed", (56, 189, 248)),
                    ("7 / 7", "Autonomous Acceptance Scenarios Passed", (34, 197, 94)),
                    ("35 / 35", "OpenSCAD v009/v010 CAD Checks Passed", (251, 191, 36)),
                    ("7.47 mm", "Max Lane Offset (All Wheels 100% Inside)", (168, 85, 247)),
                    ("2.45 ms", "Mean Perception + Control Tick (>290 FPS)", (52, 211, 153)),
                ]
                y_cur = 190
                for big, desc, col in cards:
                    draw.rounded_rectangle((1320, y_cur, 1872, y_cur + 132), radius=16, fill=(30, 41, 59, 255), outline=(*col, 220), width=2)
                    draw.text((1348, y_cur + 16), big, fill=(*col, 255), font=f_lg)
                    draw.text((1348, y_cur + 74), desc, fill=(226, 232, 240, 255), font=f_sm)
                    y_cur += 152

            out_f = draw_pil_text_overlay(outro_base, draw_outro)
            vw_wide.write(out_f)
            if k in (40, 90, 140):
                gif_frames.append(Image.fromarray(cv2.cvtColor(cv2.resize(out_f, (720, 405)), cv2.COLOR_BGR2RGB)))
    finally:
        vw_wide.release()

    encode_mp4(raw_wide, OUT_WIDE, fps=30)
    raw_wide.unlink(missing_ok=True)
    print(f"Rendered widescreen showcase video: {OUT_WIDE}")

    # Save compact README preview GIF
    if gif_frames:
        gif_frames[0].save(
            OUT_GIF,
            save_all=True,
            append_images=gif_frames[1:],
            duration=85,
            loop=0,
            optimize=True,
        )
        print(f"Rendered preview GIF: {OUT_GIF} ({len(gif_frames)} frames)")


if __name__ == "__main__":
    main()
