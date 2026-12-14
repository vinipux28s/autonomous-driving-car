"""Prepare numbered Start/End conditioning frames for Google Flow (Veo 3).

Outputs in docs/showcase/i2v-kit/frames/:
  - 01_barrier_start.png          (v009 stopped behind single closed barrier)
  - 02_gap_curve_start.png        (v009 crossing 15 cm unmarked lane gap into curve)
  - 03a_red_light_start.png       (v009 stopped at crosswalk facing RED RGB LED)
  - 03b_green_light_end.png       (pixel-aligned GREEN RGB LED end frame)
  - 04_pedestrian_clean_start.png (v009 on clean empty straight cardboard lane for LEGO drop)
"""

from __future__ import annotations

import shutil
from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
MISSIONS = ROOT / "docs" / "showcase" / "missions"
FRAMES_DIR = ROOT / "docs" / "showcase" / "i2v-kit" / "frames"


def create_clean_pedestrian_start(src_barrier: Path, dst_clean: Path) -> None:
    """Remove the barrier arm, servo post, wire, and shadow via road-axis clone stamping."""
    img = cv2.imread(str(src_barrier))
    if img is None:
        raise FileNotFoundError(f"Missing source frame: {src_barrier}")
    h, w = img.shape[:2]

    def pt(xn: float, yn: float) -> list[int]:
        return [int(round(xn * w)), int(round(yn * h))]

    # 1. Remove barrier arm + servo post by shifting along the exact road axis from (+dx, +dy)
    dx = int(round(0.096 * w))
    dy = int(round(0.065 * h))
    road_mask = np.zeros((h, w), dtype=np.uint8)
    arm_poly = np.array(
        [
            pt(0.612, 0.720),
            pt(0.815, 0.455),
            pt(0.848, 0.512),
            pt(0.646, 0.822),
        ],
        dtype=np.int32,
    )
    post_poly = np.array(
        [
            pt(0.788, 0.365),
            pt(0.874, 0.365),
            pt(0.880, 0.610),
            pt(0.785, 0.602),
        ],
        dtype=np.int32,
    )
    cv2.fillConvexPoly(road_mask, arm_poly, 255)
    cv2.fillConvexPoly(road_mask, post_poly, 255)
    road_mask = cv2.dilate(road_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)), iterations=1)

    # First remove the thin orange wire on the wood laminate floor by shifting clean wood floor down by +32 px
    wire_mask = np.zeros((h, w), dtype=np.uint8)
    wire_poly = np.array(
        [
            pt(0.858, 0.452),
            pt(0.922, 0.468),
            pt(0.922, 0.518),
            pt(0.858, 0.512),
        ],
        dtype=np.int32,
    )
    cv2.fillConvexPoly(wire_mask, wire_poly, 255)
    wire_mask = cv2.dilate(wire_mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)), iterations=1)
    wood_shift = cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, 36]]), (w, h), flags=cv2.INTER_CUBIC)
    a_wire = cv2.GaussianBlur(wire_mask.astype(np.float32) / 255.0, (13, 13), 0)[..., None]
    step1 = np.clip(img.astype(np.float32) * (1.0 - a_wire) + wood_shift.astype(np.float32) * a_wire, 0, 255).astype(np.uint8)

    # Now shift wire-free step1 backward by (-dx, -dy) onto barrier arm & servo post
    M_pos = np.float32([[1, 0, -dx], [0, 1, -dy]])
    shifted = cv2.warpAffine(step1, M_pos, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
    alpha = cv2.GaussianBlur(road_mask.astype(np.float32) / 255.0, (15, 15), 0)[..., None]
    out = np.clip(step1.astype(np.float32) * (1.0 - alpha) + shifted.astype(np.float32) * alpha, 0, 255).astype(np.uint8)

    dst_clean.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dst_clean), out)


def main() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)

    copies = [
        (MISSIONS / "mission-01-barrier.png", FRAMES_DIR / "01_barrier_start.png"),
        (MISSIONS / "mission-04-gap-curve.png", FRAMES_DIR / "02_gap_curve_start.png"),
        (MISSIONS / "mission-02-traffic-light.png", FRAMES_DIR / "03a_red_light_start.png"),
        (MISSIONS / "mission-02b-traffic-light-green.png", FRAMES_DIR / "03b_green_light_end.png"),
    ]
    for src, dst in copies:
        if not src.exists():
            raise FileNotFoundError(f"Missing required mission image: {src}")
        shutil.copy2(src, dst)
        print(f"Copied   {dst.relative_to(ROOT)}")

    ped_dst = FRAMES_DIR / "04_pedestrian_clean_start.png"
    create_clean_pedestrian_start(MISSIONS / "mission-01-barrier.png", ped_dst)
    print(f"Created  {ped_dst.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
