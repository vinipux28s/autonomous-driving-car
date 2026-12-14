"""Run a continuous multi-mission IROC showcase in the real autocar simulator.

Exercises all four autonomous behaviors in a single deterministic run:
  1. Start behind a closed blockbar -> Barrier wait -> opens -> smooth launch
  2. 15 cm lane discontinuity -> Missing lane hold -> clean reacquisition
  3. Crosswalk + elevated red RGB traffic light -> Emergency stop -> turns green
  4. 90-degree curve + sudden pedestrian -> Emergency stop -> clears -> finish

Outputs:
  - docs/showcase/videos/simulator-full-mission.mp4 (60 FPS H.264)
  - docs/showcase/telemetry/full-mission-telemetry.jsonl
  - docs/showcase/telemetry/mission-events.json
"""

from __future__ import annotations

import json
from math import pi
from pathlib import Path
import subprocess
import time

import cv2
import numpy as np

from autocar.app import Runtime
from autocar.config import Config
from autocar.view import Viewport
from autocar.world import MissionObject, World


ROOT = Path(__file__).resolve().parents[1]
OUT_VIDEO = ROOT / "docs" / "showcase" / "videos" / "simulator-full-mission.mp4"
OUT_TELEMETRY = ROOT / "docs" / "showcase" / "telemetry" / "full-mission-telemetry.jsonl"
OUT_EVENTS = ROOT / "docs" / "showcase" / "telemetry" / "mission-events.json"


def encode_h264(raw_avi: Path, target_mp4: Path, fps: int = 60) -> None:
    target_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(raw_avi),
            "-c:v",
            "libopenh264",
            "-b:v",
            "6M",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(fps),
            "-movflags",
            "+faststart",
            str(target_mp4),
        ],
        check=True,
    )


def main() -> None:
    OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)
    OUT_TELEMETRY.parent.mkdir(parents=True, exist_ok=True)

    config = Config()
    runtime = Runtime(config=config, mode="simulate", scenario="straight")
    runtime.world = World(config, gap=0.15, crosswalk=True)
    runtime.camera.world = runtime.world

    barrier = runtime.world.spawn(MissionObject("barrier", 1.03, 0.50, "closed", heading=0.0))
    lamp = runtime.world.spawn(MissionObject("lamp", 1.86, 0.50, "green", heading=0.0))
    pedestrian = runtime.world.spawn(MissionObject("pedestrian", 2.50, 1.55, "absent", heading=pi / 2))
    lamp_armed = False
    ped_armed = False

    viewport = Viewport()
    raw_avi = OUT_VIDEO.with_suffix(".tmp.avi")
    writer = cv2.VideoWriter(
        str(raw_avi),
        cv2.VideoWriter_fourcc(*"MJPG"),
        float(config.fps),
        (viewport.width, viewport.height),
    )
    if not writer.isOpened():
        raise RuntimeError(f"Could not open VideoWriter at {raw_avi}")

    events: dict[str, dict] = {}
    barrier_stopped_at: float | None = None
    red_stopped_at: float | None = None
    ped_stopped_at: float | None = None
    gap_entered_at: float | None = None
    gap_exited_at: float | None = None

    telemetry_records: list[dict] = []
    max_ticks = 2600  # up to ~43.3 s simulated time
    min_stop_hold_s = 2.6
    all_wheels_inside = True
    max_center_offset_mm = 0.0

    try:
        for tick in range(max_ticks):
            t0 = time.perf_counter()
            step_result = runtime.step()
            if step_result is None:
                break
            frame, obs = step_result
            step_ms = (time.perf_counter() - t0) * 1000.0
            fps_instant = 1000.0 / max(step_ms, 0.2)

            p = runtime.vehicle.pose
            active = runtime.engine.active
            wheels_ok = runtime.world.wheels_inside(runtime.vehicle)
            if not wheels_ok:
                all_wheels_inside = False
            center_offset_mm = runtime.world.lane_distance(p.x, p.y) * 1000.0
            max_center_offset_mm = max(max_center_offset_mm, center_offset_mm)

            # 1. Start barrier logic
            if barrier.state == "closed":
                if active == "Barrier wait" and barrier_stopped_at is None:
                    barrier_stopped_at = runtime.elapsed
                    events["barrier_stop"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}
                if barrier_stopped_at is not None and (runtime.elapsed - barrier_stopped_at) >= 2.4:
                    barrier.state = "open"
                    events["barrier_open"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}

            # 2. Lane discontinuity gap tracking
            if 1.20 <= p.x <= 1.55 and abs(p.y - 0.50) < 0.15:
                if active == "Missing lane hold" and gap_entered_at is None:
                    gap_entered_at = runtime.elapsed
                    events["gap_hold_start"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}
                elif gap_entered_at is not None and gap_exited_at is None and active == "PID lane follower" and p.x > 1.38:
                    gap_exited_at = runtime.elapsed
                    events["gap_reacquired"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}

            # 3. Red traffic light at crosswalk (arms as robot approaches crosswalk zone after gap)
            if not lamp_armed and p.x >= 1.56 and abs(p.y - 0.50) < 0.15:
                lamp.state = "red"
                lamp_armed = True
            if lamp_armed and lamp.state == "red" and p.x > 1.45 and abs(p.y - 0.50) < 0.15:
                if runtime.engine.red_latched and red_stopped_at is None:
                    red_stopped_at = runtime.elapsed
                    events["red_light_stop"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}
                if red_stopped_at is not None and (runtime.elapsed - red_stopped_at) >= min_stop_hold_s:
                    lamp.state = "green"
                    events["green_light_go"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}

            # 4. Sudden pedestrian placed on right straightaway once robot exits first curve
            if not ped_armed and p.x > 2.35 and p.y > 1.00:
                pedestrian.state = "present"
                ped_armed = True
            if ped_armed and pedestrian.state == "present" and p.x > 2.20:
                if runtime.engine.pedestrian_latched and ped_stopped_at is None:
                    ped_stopped_at = runtime.elapsed
                    events["pedestrian_stop"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}
                if ped_stopped_at is not None and (runtime.elapsed - ped_stopped_at) >= min_stop_hold_s:
                    pedestrian.state = "absent"
                    events["pedestrian_clear"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}

            canvas = viewport.render(runtime, frame, obs, fps=min(fps_instant, 350.0), paused=False)
            writer.write(canvas)

            telemetry_records.append(
                {
                    "tick": tick,
                    "t": round(runtime.elapsed, 4),
                    "x": round(p.x, 5),
                    "y": round(p.y, 5),
                    "theta": round(p.theta, 5),
                    "pwm_l": int(runtime.command[0]),
                    "pwm_r": int(runtime.command[1]),
                    "behavior": active,
                    "red_latched": bool(runtime.engine.red_latched),
                    "pedestrian_latched": bool(runtime.engine.pedestrian_latched),
                    "barrier_latched": bool(runtime.engine.barrier_latched),
                    "barrier_state": barrier.state,
                    "lamp_state": lamp.state,
                    "pedestrian_state": pedestrian.state,
                    "lane_error_px": None if obs.lane_error is None else round(float(obs.lane_error), 3),
                    "lane_confidence": round(float(obs.lane_confidence), 3),
                    "center_offset_mm": round(center_offset_mm, 3),
                    "wheels_inside": bool(wheels_ok),
                    "step_ms": round(step_ms, 3),
                }
            )

            # Finish cleanly on top straightaway after completing all 4 missions
            if ped_stopped_at is not None and pedestrian.state == "absent" and p.y > 2.35 and p.x < 1.55:
                events["finish"] = {"t": round(runtime.elapsed, 3), "tick": tick, "x": round(p.x, 4), "y": round(p.y, 4)}
                break
    finally:
        writer.release()
        runtime.close()

    encode_h264(raw_avi, OUT_VIDEO, fps=config.fps)
    raw_avi.unlink(missing_ok=True)

    with OUT_TELEMETRY.open("w", encoding="utf-8") as fh:
        for rec in telemetry_records:
            fh.write(json.dumps(rec) + "\n")

    summary = {
        "total_ticks": len(telemetry_records),
        "duration_s": round(telemetry_records[-1]["t"], 3) if telemetry_records else 0.0,
        "distance_m": round(runtime.vehicle.distance, 4),
        "all_wheels_inside": all_wheels_inside,
        "max_center_offset_mm": round(max_center_offset_mm, 3),
        "mean_step_ms": round(float(np.mean([r["step_ms"] for r in telemetry_records])), 3),
        "p95_step_ms": round(float(np.percentile([r["step_ms"] for r in telemetry_records], 95)), 3),
        "events": events,
    }
    OUT_EVENTS.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
