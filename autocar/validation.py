"""Deterministic, pixel-in-the-loop acceptance scenarios and throughput report."""
from collections import Counter
from platform import platform, python_version
import time

import cv2
import numpy as np

from .app import Runtime
from .view import Viewport


def navigation(scenario, seconds):
    runtime = Runtime(scenario=scenario)
    states = Counter()
    max_center_offset = 0.0
    all_wheels_inside = True
    hold_commands = []
    reacquired = False
    reacquisitions = 0
    previous_state = ""
    try:
        for _ in range(round(seconds*runtime.config.fps)):
            _, observation = runtime.step()
            states[runtime.engine.active] += 1
            vehicle, world = runtime.vehicle, runtime.world
            max_center_offset = max(max_center_offset, world.lane_distance(vehicle.pose.x, vehicle.pose.y))
            all_wheels_inside &= world.wheels_inside(vehicle)
            if runtime.engine.active == "Missing lane hold":
                hold_commands.append(runtime.command)
            if hold_commands and runtime.engine.active == "PID lane follower":
                reacquired = True
            if previous_state == "Missing lane hold" and runtime.engine.active == "PID lane follower":
                reacquisitions += 1
            previous_state = runtime.engine.active
        progressed = runtime.vehicle.distance >= .95*runtime.config.cruise_speed*seconds
        result = {"duration_s": seconds, "distance_m": round(runtime.vehicle.distance, 4),
                  "max_center_offset_m": round(max_center_offset, 5),
                  "all_wheels_inside": bool(all_wheels_inside), "states": dict(states),
                  "gap_reacquisitions": reacquisitions, "maintained_progress": progressed}
        if scenario == "gap":
            result.update(gap_m=.15, reacquired=reacquired,
                          hold_moving=bool(hold_commands) and all(min(cmd) > 0 for cmd in hold_commands),
                          hold_constant=len(set(hold_commands)) == 1)
            result["passed"] = all_wheels_inside and reacquired and result["hold_moving"] and result["hold_constant"]
        else:
            # One lap is approximately 7.54 m, including four quarter-circle bends.
            result["passed"] = all_wheels_inside and progressed and runtime.vehicle.distance > 7.55
        return result
    finally:
        runtime.close()


def mission(scenario):
    runtime = Runtime(scenario=scenario)
    required = "Barrier wait" if scenario == "barrier" else "Emergency stop"
    try:
        stopped = False
        for _ in range(450):
            runtime.step()
            if runtime.engine.active == required:
                stopped = runtime.command == (0, 0)
                break
        stop_x = runtime.vehicle.pose.x
        for _ in range(12):
            runtime.step()
        held = runtime.vehicle.pose.x == stop_x and runtime.command == (0, 0)
        boundary = runtime.world.stop_x if scenario == "red" else runtime.world.objects[0].x
        # Chassis front lies 8 cm ahead of the axle in the viewport model.
        before_boundary = stop_x + .08 < boundary
        runtime.toggle({"red": "l", "barrier": "b", "pedestrian": "p"}[scenario])
        for _ in range(20):
            runtime.step()
        resumed = runtime.vehicle.pose.x > stop_x and runtime.command != (0, 0)
        return {"stopped": stopped, "held": held, "front_before_boundary": before_boundary,
                "stop_x_m": round(stop_x, 4), "boundary_x_m": boundary, "resumed": resumed,
                "passed": stopped and held and before_boundary and resumed}
    finally:
        runtime.close()


def benchmark(frames=300):
    runtime = Runtime(scenario="loop")
    view = Viewport()
    samples = []
    try:
        for i in range(frames+30):
            start = time.perf_counter()
            frame, observation = runtime.step()
            view.render(runtime, frame, observation)
            duration = time.perf_counter()-start
            if i >= 30:
                samples.append(duration)
        p95 = float(np.percentile(samples, 95))
        return {"frames": frames, "mean_fps_capacity": round(1/np.mean(samples), 1),
                "p95_frame_ms": round(p95*1000, 3), "budget_ms": round(1000/runtime.config.fps, 3),
                "passed": p95 < 1/runtime.config.fps,
                "scope": "physics + camera + perception + tree + viewport composition; excludes OS window presentation"}
    finally:
        runtime.close()


def verify():
    cv2.setNumThreads(1)
    cases = {"track_navigation": navigation("straight", 50), "gap_15cm": navigation("gap", 8),
             "default_course_20cm_gap": navigation("loop", 160),
             "red_light": mission("red"), "barrier": mission("barrier"),
             "pedestrian": mission("pedestrian"), "render_budget": benchmark()}
    return {"passed": all(case["passed"] for case in cases.values()),
            "environment": {"platform": platform(), "python": python_version(), "opencv": cv2.__version__},
            "cases": cases,
            "limits": ["Raspberry Pi 5 throughput, PWM timing and physical motor/camera operation require on-device verification.",
                       "Simulation caps requested PWM but does not model GPIO ramps, motor current, wheel stalls or thermal limits; motor adapter tests use GPIO doubles.",
                       "Synthetic toy pedestrian classification uses blue silhouette contours; arbitrary pedestrians require calibrated templates or a local detector.",
                       "Wheel checks measure contact point centers; tire width and chassis slip are not modeled."]}
