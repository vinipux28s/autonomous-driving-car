import argparse
from collections import deque
from dataclasses import fields
import json
from pathlib import Path
import signal
import sys
import time

import cv2

from .behavior import BehaviorEngine
from .camera import SyntheticCamera, VideoCamera, CSICamera
from .config import Config
from .hardware import DEFAULT_MOTOR_PINS, DEFAULT_STANDBY_PIN, validate_motor_pins
from .perception import Perception
from .view import Viewport
from .world import World, Vehicle, MissionObject


class Runtime:
    def __init__(self, config=Config(), mode="simulate", source=None, scenario="loop",
                 hardware=False, template=None, pins=None):
        self.config, self.mode, self.hardware = config, mode, hardware
        self.world = self.vehicle = self.motor = self.sensor = self.camera = None
        self.command = (0, 0)
        self.elapsed = 0.0
        self.trail = deque(maxlen=1200)
        self.perception = Perception(config, template)
        self.engine = BehaviorEngine(config, self.perception.pixels_per_meter)
        if hardware and mode not in ("camera", "csi"):
            raise ValueError("Hardware motor output requires a live camera source")
        try:
            if mode == "simulate":
                self.world = World(config, gap=.15 if scenario == "gap" else (.20 if scenario == "loop" else 0), crosswalk=scenario == "red")
                self.vehicle = Vehicle(config)
                self.camera = SyntheticCamera(self.world, self.vehicle)
                if scenario == "red":
                    self.world.spawn(MissionObject("lamp", 1.86, .50, "red"))
                elif scenario == "barrier":
                    self.world.spawn(MissionObject("barrier", 1.55, .50, "closed"))
                elif scenario == "pedestrian":
                    self.world.spawn(MissionObject("pedestrian", 1.55, .50, "present"))
            elif mode == "video":
                if not source:
                    raise ValueError("--source is required for video mode")
                self.camera = VideoCamera(str(source), config)
            elif mode == "camera":
                self.camera = VideoCamera(int(source or 0), config)
            elif mode == "csi":
                self.camera = CSICamera(config)
            else:
                raise ValueError(f"Unknown mode: {mode}")
            if hardware:
                from .hardware import TB6612FNG, Ultrasonic
                pins = pins or {}
                self.motor = TB6612FNG(**{name: pins.get(name, default) for name, default in DEFAULT_MOTOR_PINS.items()},
                                      standby=pins.get("standby", DEFAULT_STANDBY_PIN), config=config)
                if config.ultrasonic_enabled:
                    self.sensor = Ultrasonic(echo=pins.get("echo", 24), trigger=pins.get("trigger", 23),
                                             gpio_chip=config.gpio_chip)
        except BaseException:
            self.close()
            raise

    def step(self, dt=None):
        dt = 1/self.config.fps if dt is None else dt
        frame = self.camera.read()
        if frame is None:
            self.stop()
            return None
        distance = self.world.proximity(self.vehicle.pose) if self.world else (self.sensor.read() if self.sensor else None)
        observation = self.perception.process(frame, distance)
        self.command = self.engine.tick(observation, dt)
        if self.motor:
            if self.command == (0, 0):
                self.motor.stop()
            else:
                self.motor.drive(*self.command)
        if self.vehicle:
            self.vehicle.drive(*self.command)
            self.vehicle.step(dt)
            self.trail.append((self.vehicle.pose.x, self.vehicle.pose.y))
        self.elapsed += dt
        return frame, observation

    def stop(self):
        self.command = (0, 0)
        if self.motor:
            self.motor.stop()
        if self.vehicle:
            self.vehicle.drive(0, 0)

    def close(self):
        # Disable motors first, even if later camera/sensor teardown fails.
        if self.vehicle:
            self.vehicle.drive(0, 0)
        try:
            if self.motor:
                self.motor.close()
                self.motor = None
        finally:
            try:
                if self.camera:
                    self.camera.close()
                    self.camera = None
            finally:
                if self.sensor:
                    self.sensor.close()
                    self.sensor = None

    def toggle(self, action):
        if not self.world:
            return
        kinds = {"l": ("lamp", "green", "red"), "b": ("barrier", "open", "closed"),
                 "p": ("pedestrian", "absent", "present")}
        if action not in kinds:
            return
        kind, clear, hazard = kinds[action]
        objects = [obj for obj in self.world.objects if obj.kind == kind]
        if objects:
            obj = objects[0]
            obj.state = clear if obj.state == hazard else hazard
        else:
            from math import cos, sin
            p = self.vehicle.pose
            self.world.spawn(MissionObject(kind, p.x+.19*cos(p.theta), p.y+.19*sin(p.theta), hazard, p.theta))


def load_settings(path):
    if not path:
        return Config(), {}
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Settings must be a JSON object")
    allowed = {f.name for f in fields(Config)}
    unknown = set(data)-allowed-{"pins"}
    if unknown:
        raise ValueError(f"Unknown settings: {', '.join(sorted(unknown))}")
    pins = data.get("pins", {})
    if not isinstance(pins, dict) or set(pins)-set(DEFAULT_MOTOR_PINS)-{"standby", "echo", "trigger"}:
        raise ValueError("Invalid pins settings")
    wiring = {name: pins.get(name, default) for name, default in DEFAULT_MOTOR_PINS.items()}
    all_pins = validate_motor_pins(wiring, pins.get("standby", DEFAULT_STANDBY_PIN))
    all_pins.extend([pins.get("echo", 24), pins.get("trigger", 23)])
    if any(type(pin) is not int or not 0 <= pin <= 27 for pin in all_pins) or len(set(all_pins)) != 9:
        raise ValueError("Motor and ultrasonic BCM pins must be distinct integers in [0, 27]")
    return Config(**{k: v for k, v in data.items() if k != "pins"}), pins


def main(argv=None):
    parser = argparse.ArgumentParser(description="Local autonomous vehicle simulator and behavior tree engine")
    parser.add_argument("--mode", choices=["simulate", "video", "camera", "csi"], default="simulate")
    parser.add_argument("--source", help="Video file or numeric camera index")
    parser.add_argument("--scenario", choices=["loop", "straight", "red", "gap", "barrier", "pedestrian"], default="loop")
    parser.add_argument("--config", help="JSON calibration and BCM pin settings")
    parser.add_argument("--hardware", action="store_true", help="Route live-camera motor commands to TB6612FNG")
    parser.add_argument("--pedestrian-template", help="Optional grayscale target template")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--frames", type=int, default=0, help="Stop after N frames (0: unlimited)")
    parser.add_argument("--realtime", action="store_true", help="Pace headless runs to the configured frame rate")
    parser.add_argument("--pwm-stream", action="store_true", help="Print every (left, right) tuple to stdout")
    parser.add_argument("--telemetry", help="Write per-tick JSONL telemetry")
    parser.add_argument("--snapshot", help="Save the last diagnostic viewport as PNG")
    parser.add_argument("--verify", action="store_true", help="Run deterministic acceptance scenarios and benchmark")
    args = parser.parse_args(argv)
    if args.frames < 0:
        parser.error("--frames must be nonnegative")
    cv2.setNumThreads(1)
    if args.verify:
        from .validation import verify
        report = verify()
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    runtime = None
    telemetry = None
    count, paused = 0, False
    started = time.perf_counter()
    view = Viewport()
    last = None
    loop_started = None
    presented = 0
    interrupted = False

    def request_stop(signum, frame):
        nonlocal interrupted
        interrupted = True

    old_handlers = {sig: signal.signal(sig, request_stop) for sig in (signal.SIGINT, signal.SIGTERM)}
    try:
        config, pins = load_settings(args.config)
        runtime = Runtime(config, args.mode, args.source, args.scenario, args.hardware, args.pedestrian_template, pins)
        if args.telemetry:
            telemetry = open(args.telemetry, "w", encoding="utf-8")
        if not args.headless:
            cv2.namedWindow(view.title, cv2.WINDOW_AUTOSIZE)
            cv2.setMouseCallback(view.title, view.mouse)
        previous = time.perf_counter()
        loop_started = previous
        next_deadline = previous
        while not interrupted and (not args.frames or count < args.frames):
            tick_start = time.perf_counter()
            dt = 1/config.fps if runtime.world else min(.25, max(.001, tick_start-previous))
            previous = tick_start
            if not paused:
                last = runtime.step(dt)
                if last is None:
                    break
                count += 1
                if args.pwm_stream:
                    print(runtime.command, flush=True)
                if telemetry:
                    row = {"time": runtime.elapsed, "pwm": runtime.command, "behavior": runtime.engine.active,
                           "lane_error_px": last[1].lane_error, "candidate_checks": last[1].candidates_checked}
                    if runtime.vehicle:
                        row["pose"] = vars(runtime.vehicle.pose).copy()
                    telemetry.write(json.dumps(row)+"\n")
            if not args.headless and last:
                elapsed = time.perf_counter()-started
                cv2.imshow(view.title, view.render(runtime, *last, count/max(elapsed, .001), paused))
                presented += 1
                key = cv2.waitKey(1) & 0xff
                actions = view.actions[:]
                view.actions.clear()
                if key != 255:
                    actions.append(chr(key))
                for action in actions:
                    if action in ("q", chr(27)):
                        interrupted = True
                    elif action == " ":
                        paused = not paused
                        runtime.stop()
                    elif action == "r" and runtime.world:
                        runtime.close()
                        runtime = Runtime(config, scenario=args.scenario, template=args.pedestrian_template)
                        last = None
                    else:
                        runtime.toggle(action)
                if cv2.getWindowProperty(view.title, cv2.WND_PROP_VISIBLE) < 1:
                    break
            if args.realtime or not args.headless:
                next_deadline += 1/config.fps
                remaining = next_deadline-time.perf_counter()
                if remaining > 0:
                    time.sleep(remaining)
                elif remaining < -.25:
                    next_deadline = time.perf_counter()
        if args.snapshot and last:
            if not cv2.imwrite(args.snapshot, view.render(runtime, *last, count/max(time.perf_counter()-started, .001), paused)):
                raise RuntimeError("Cannot write snapshot")
        ended = time.perf_counter()
        print(json.dumps({"frames": count, "wall_seconds": round(ended-started, 3),
                          "loop_seconds": round(ended-loop_started, 3),
                          "presented_frames": presented,
                          "presentation_fps": round(presented/max(ended-loop_started, .001), 2),
                          "behavior": runtime.engine.active}), file=sys.stderr)
        return 0
    except (ValueError, RuntimeError, OSError, ImportError, cv2.error) as exc:
        print(f"autocar: {exc}", file=sys.stderr)
        return 1
    finally:
        try:
            if runtime:
                runtime.close()
        finally:
            if telemetry:
                telemetry.close()
            if not args.headless:
                cv2.destroyAllWindows()
            for sig, handler in old_handlers.items():
                signal.signal(sig, handler)


if __name__ == "__main__":
    raise SystemExit(main())
