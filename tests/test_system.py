import json
from math import pi, sin, cos
from pathlib import Path
import tempfile
import threading
import time
import types
import unittest
from unittest.mock import patch

import cv2
import numpy as np

from autocar.app import Runtime, load_settings
from autocar.behavior import BehaviorEngine
from autocar.camera import CameraGeometry, SyntheticCamera, VideoCamera, CSICamera
from autocar.config import Config
from autocar.perception import Observation, Perception
from autocar.world import Vehicle, Pose, World, MissionObject

cv2.setNumThreads(1)


class PhysicsAndCameraTests(unittest.TestCase):
    def test_straight_reverse_and_exact_differential_arc(self):
        config = Config()
        vehicle = Vehicle(config, Pose(1, 1, 0))
        vehicle.drive(255, 255)
        vehicle.step(.1)
        self.assertAlmostEqual(vehicle.pose.x, 1+config.max_wheel_speed*.1)
        vehicle.drive(-255, -255)
        vehicle.step(.1)
        self.assertAlmostEqual(vehicle.pose.x, 1)
        vehicle.drive(0, 255)
        v, omega = vehicle.velocities
        vehicle.step(.1)
        self.assertAlmostEqual(vehicle.pose.x, 1+v/omega*sin(omega*.1))
        self.assertAlmostEqual(vehicle.pose.y, 1+v/omega*(1-cos(omega*.1)))
        self.assertAlmostEqual(vehicle.pose.theta, omega*.1)

    def test_invalid_input_is_rejected(self):
        vehicle = Vehicle()
        for pair in ((256, 0), (0, float("nan")), (0, float("inf"))):
            with self.assertRaises(ValueError):
                vehicle.drive(*pair)
        for dt in (0, -1, float("nan"), 1):
            with self.assertRaises(ValueError):
                vehicle.step(dt)
        with self.assertRaises(ValueError):
            Config(camera_pitch_deg=100)
        for settings in ({"width": 320.5}, {"kp": None}, {"fps": True}):
            with self.assertRaises(ValueError):
                Config(**settings)

    def test_camera_ground_projection_roundtrip(self):
        g = CameraGeometry()
        self.assertAlmostEqual(g.focal, 400/(2*np.tan(pi/3)))
        for row, col in ((160, 120), (239, 260), (180, 30)):
            result = g.project(g.forward[row, col], g.right[row, col])[0]
            np.testing.assert_allclose(result, [col, row], atol=.001)
        self.assertEqual(g.footprint().shape, (4, 2))

    def test_imx219_axis_calibration_and_ground_homography(self):
        config = Config(camera_horizontal_fov_deg=95, camera_vertical_fov_deg=70)
        geometry = CameraGeometry(config)
        self.assertAlmostEqual(geometry.fx, 320/(2*np.tan(np.deg2rad(95/2))))
        self.assertAlmostEqual(geometry.fy, 240/(2*np.tan(np.deg2rad(70/2))))
        self.assertNotEqual(geometry.fx, geometry.fy)
        forward, right = np.array([.1, .2, .4]), np.array([-.05, 0, .1])
        local = np.column_stack((forward, right)).astype(np.float32)
        warped = cv2.perspectiveTransform(local[None], geometry.ground_projection)[0]
        np.testing.assert_allclose(warped, geometry.project(forward, right), atol=.001)
        for row, col in ((160, 120), (239, 260)):
            projected = geometry.project(geometry.forward[row, col], geometry.right[row, col])[0]
            np.testing.assert_allclose(projected, [col, row], atol=.001)
        for settings in ({"camera_horizontal_fov_deg": 95},
                         {"camera_horizontal_fov_deg": 95, "camera_vertical_fov_deg": 180}):
            with self.assertRaises(ValueError):
                Config(**settings)

    def test_horizon_masks_are_finite_and_match_frame_bounds(self):
        for pitch in (1, 25, 85):
            config = Config(width=160, height=120, camera_pitch_deg=pitch,
                            camera_horizontal_fov_deg=95, camera_vertical_fov_deg=70)
            world, vehicle = World(config), Vehicle(config)
            camera = SyntheticCamera(world, vehicle)
            g = camera.geometry
            self.assertEqual(g.valid.shape, (120, 160))
            self.assertTrue(np.isfinite(g.forward).all())
            self.assertTrue(np.isfinite(g.right).all())
            self.assertTrue(g.valid.any())
            self.assertEqual(camera.read().shape, (120, 160, 3))
            if pitch == 85:
                self.assertLess(g.horizon_y, 0)
                self.assertTrue(g.valid[0].all())
                self.assertFalse(g.valid[-1, 80])  # Beyond nadir: ground behind the car.

    def test_elevated_objects_are_pixels_and_have_specified_heights(self):
        world = World(gap=0)
        vehicle = Vehicle()
        camera = SyntheticCamera(world, vehicle)
        empty = camera.read()
        for kind, state, height in (("lamp", "red", .08), ("barrier", "closed", .025), ("pedestrian", "present", .045)):
            world.objects.clear()
            obj = world.spawn(MissionObject(kind, 1.04, .50, state))
            self.assertEqual(obj.height, height)
            self.assertGreater(np.count_nonzero(camera.read() != empty), 0)
        with self.assertRaises(ValueError):
            MissionObject("lamp", 1, 1, "purple")


class PerceptionAndTreeTests(unittest.TestCase):
    def test_proximity_gate_and_pixel_lane_error(self):
        runtime = Runtime(scenario="straight")
        try:
            frame = runtime.camera.read()
            p = runtime.perception
            self.assertAlmostEqual(p.process(frame, float("inf")).lane_error, 0, delta=1)
            self.assertEqual(p.heavy_checks, 0)
            self.assertFalse(p.process(frame, .20).candidates_checked)
            self.assertTrue(p.process(frame, .199).candidates_checked)
            self.assertTrue(p.process(frame, None).candidates_checked)
            self.assertEqual(p.heavy_checks, 2)
            runtime.vehicle.pose.y += .01
            error = p.process(runtime.camera.read(), 1).lane_error
            self.assertGreater(error, 0)
            self.assertLess(error, 10)
        finally:
            runtime.close()

    def test_roi_and_both_red_hue_bands(self):
        p = Perception()
        for hue in (0, 179):
            hsv = np.zeros((240, 320, 3), np.uint8)
            hsv[25:35, 150:160] = (hue, 255, 255)
            obs = p.process(cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR), 1)
            self.assertTrue(obs.red)
        frame = np.zeros((240, 320, 3), np.uint8)
        frame[190:210, 150:170] = (0, 0, 255)
        self.assertFalse(p.process(frame, 1).red)

    def test_tree_priority_latching_and_clearance(self):
        b = BehaviorEngine()
        o = Observation(lane_error=5, lane_confidence=1, red=True, barrier_closed=True, candidates_checked=True)
        self.assertEqual(b.tick(o, 1/60), (0, 0))
        self.assertEqual(b.active, "Emergency stop")
        self.assertEqual(b.tick(Observation(lane_error=0), 1/60), (0, 0))
        o.red, o.green = False, True
        self.assertEqual(b.tick(o, 1/60), (0, 0))
        self.assertEqual(b.active, "Barrier wait")
        o.barrier_closed, o.barrier_clear = False, True
        for _ in range(3):
            b.tick(o, 1/60)
        self.assertEqual(b.active, "PID lane follower")

    def test_missing_lane_holds_last_turn_then_stops(self):
        b = BehaviorEngine()
        previous = b.tick(Observation(lane_error=7, lane_confidence=1), 1/60)
        self.assertNotEqual(previous[0], previous[1])
        for _ in range(50):
            self.assertEqual(b.tick(Observation(), 1/60), previous)
        self.assertEqual(b.active, "Missing lane hold")
        for _ in range(55):
            command = b.tick(Observation(), 1/60)
        self.assertEqual(command, (0, 0))
        self.assertEqual(b.active, "Lane lost - stopped")
        for _ in range(2):
            self.assertEqual(b.tick(Observation(lane_error=0, lane_confidence=1), 1/60), (0, 0))
        self.assertNotEqual(b.tick(Observation(lane_error=0, lane_confidence=1), 1/60), (0, 0))
        self.assertEqual(BehaviorEngine().tick(Observation(), 1/60), (0, 0))

    def test_motor_mix_sign_and_saturation(self):
        b = BehaviorEngine()
        left, right = b.tick(Observation(lane_error=10, lane_confidence=1), 1/60)
        self.assertGreater(left, right)  # Road lies right; turn clockwise.
        for omega in (-100, 100):
            pair = b.motor_command(.2, omega)
            self.assertLessEqual(max(abs(x) for x in pair), 255)

    def test_all_mission_objects_stop_and_recover(self):
        from autocar.validation import mission
        for scenario in ("red", "barrier", "pedestrian"):
            with self.subTest(scenario=scenario):
                self.assertTrue(mission(scenario)["passed"])

    def test_partial_gap_edges_do_not_generate_steering(self):
        runtime = Runtime()
        try:
            runtime.vehicle.pose = Pose(1.18, .50, .03)
            observation = runtime.perception.process(runtime.camera.read(), float("inf"))
            self.assertIsNone(observation.lane_error)
        finally:
            runtime.close()

    def test_weak_or_flashing_lane_does_not_reset_blind_driving_timeout(self):
        b = BehaviorEngine()
        last_safe = b.tick(Observation(lane_error=0, lane_confidence=1), 1/60)
        # Large, low-confidence corrections must never become the held command.
        for i in range(105):
            observation = (Observation(lane_error=0, lane_confidence=1) if i % 10 == 0
                           else Observation(lane_error=100, lane_confidence=.2))
            command = b.tick(observation, 1/60)
            if i < 90:
                self.assertEqual(command, last_safe)
        self.assertEqual(command, (0, 0))
        self.assertEqual(b.last_drive, last_safe)

    def test_default_gap_is_safe_on_second_lap(self):
        from autocar.validation import navigation
        result = navigation("loop", 60)
        self.assertTrue(result["passed"], result)


class AdapterTests(unittest.TestCase):
    def test_video_provider_eof_and_runtime_stop(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory)/"sample.avi")
            writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 30, (160, 120))
            self.assertTrue(writer.isOpened())
            for _ in range(3):
                writer.write(np.zeros((120, 160, 3), np.uint8))
            writer.release()
            provider = VideoCamera(path)
            try:
                for _ in range(3):
                    self.assertEqual(provider.read().shape, (240, 320, 3))
                self.assertIsNone(provider.read())
            finally:
                provider.close()
            runtime = Runtime(mode="video", source=path)
            try:
                for _ in range(3):
                    runtime.step()
                self.assertIsNone(runtime.step())
                self.assertEqual(runtime.command, (0, 0))
            finally:
                runtime.close()

    def test_hardware_requires_live_camera_and_unknown_settings_fail(self):
        with self.assertRaises(ValueError):
            Runtime(mode="video", source="sample.avi", hardware=True)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"settings.json"
            path.write_text(json.dumps({"typo": 1}))
            with self.assertRaises(ValueError):
                load_settings(path)
            for settings in ([], {"pins": {"left": [5, 6]}}, {"pins": {"echo": 5}},
                             {"pins": {"rear_left": [16, 20]}},
                             {"pins": {"rear_right": [19, 25, 18]}}):
                path.write_text(json.dumps(settings))
                with self.assertRaises(ValueError):
                    load_settings(path)

    def test_tb6612_direction_pwm_watchdog_and_cleanup(self):
        from autocar.hardware import TB6612FNG

        class Pin:
            def __init__(self, pin, initial_value=0, frequency=None):
                self.pin, self.value, self.closed = pin, initial_value, False
                self.frequency = frequency

            def on(self):
                self.value = 1

            def off(self):
                self.value = 0

            def close(self):
                self.closed = True

        fake = types.SimpleNamespace(DigitalOutputDevice=Pin, PWMOutputDevice=Pin)
        with patch.dict("sys.modules", {"gpiozero": fake}):
            driver = TB6612FNG(timeout=.04)
            try:
                self.assertEqual({name: tuple(pin.pin for pin in channel) for name, channel in driver.channels.items()}, {
                    "front_left": (5, 6, 12), "rear_left": (16, 20, 18),
                    "front_right": (21, 26, 13), "rear_right": (19, 25, 17)})
                self.assertEqual(driver.standby.pin, 22)
                driver.drive(128, -255)
                for name in ("front_left", "rear_left"):
                    a1, a2, pwm = driver.channels[name]
                    self.assertEqual((a1.value, a2.value), (True, False))
                    self.assertAlmostEqual(pwm.value, 128/255)
                    self.assertEqual(pwm.frequency, 1000)
                for name in ("front_right", "rear_right"):
                    a1, a2, pwm = driver.channels[name]
                    self.assertEqual((a1.value, a2.value, pwm.value), (False, True, 1))
                driver.drive_4wd(255, -128, 64, 0)
                for expected, channel in zip((255, -128, 64, 0), driver.channels.values()):
                    self.assertEqual((channel[0].value, channel[1].value), (expected > 0, expected < 0))
                    self.assertAlmostEqual(channel[2].value, abs(expected)/255)
                self.assertEqual(driver.standby.value, 1)
                time.sleep(.09)
                self.assertEqual(driver.standby.value, 0)
                self.assertTrue(all(pwm.value == 0 for _, _, pwm in driver.channels.values()))
                driver.drive(100, 100)
                with self.assertRaises(ValueError):
                    driver.drive_4wd(100, 100, float("nan"), 100)
                self.assertEqual(driver.standby.value, 0)
                driver.drive_4wd(0, 0, 0, 0)
                self.assertTrue(all(pin.value == 0 for pin in driver.devices))
                driver.drive_4wd(80, -80, 80, -80)
            finally:
                driver.close()
            self.assertTrue(all(pin.closed for pin in driver.devices))
            self.assertTrue(all(pin.value == 0 for pin in driver.devices))
            self.assertFalse(driver.thread.is_alive())
            driver.close()
            with self.assertRaises(RuntimeError):
                driver.drive_4wd(10, 10, 10, 10)

    def test_live_runtime_uses_four_channel_mapping_and_keeps_pair_commands(self):
        frame = SyntheticCamera(World(gap=0), Vehicle()).read()
        with patch("autocar.app.CSICamera") as camera, patch("autocar.hardware.TB6612FNG") as motor, \
                patch("autocar.hardware.Ultrasonic") as sensor:
            camera.return_value.read.return_value = frame
            sensor.return_value.read.return_value = None
            runtime = Runtime(mode="csi", hardware=True)
            try:
                motor.assert_called_once_with(front_left=(5, 6, 12), rear_left=(16, 20, 18),
                                              front_right=(21, 26, 13), rear_right=(19, 25, 17), standby=22)
                sensor.assert_called_once_with(echo=24, trigger=23)
                runtime.step()
                self.assertNotEqual(runtime.command, (0, 0))
                motor.return_value.drive.assert_called_once_with(*runtime.command)
            finally:
                runtime.close()
            motor.return_value.close.assert_called_once()

    def test_motor_allocation_failure_and_concurrent_close_release_all_pins(self):
        from autocar.hardware import TB6612FNG
        created = []
        fail_setup = True

        class Pin:
            def __init__(self, pin, initial_value=0, frequency=None):
                if fail_setup and pin == 13:
                    raise OSError("PWM allocation failed")
                self.closed = False
                self.value = initial_value
                created.append(self)

            @property
            def value(self):
                return self._value

            @value.setter
            def value(self, value):
                if self.closed:
                    raise RuntimeError("Access to a closed GPIO pin")
                self._value = value

            def on(self):
                self.value = 1

            def off(self):
                self.value = 0

            def close(self):
                self.closed = True

        with patch.dict("sys.modules", {"gpiozero": types.SimpleNamespace(DigitalOutputDevice=Pin, PWMOutputDevice=Pin)}):
            with self.assertRaises(OSError):
                TB6612FNG()
            self.assertTrue(created)
            self.assertTrue(all(pin.closed for pin in created))
            fail_setup = False
            driver = TB6612FNG()
            errors = []
            ready = threading.Barrier(4)

            def update():
                ready.wait()
                for _ in range(100):
                    try:
                        driver.drive_4wd(100, -100, 50, -50)
                    except RuntimeError as exc:
                        if str(exc) != "Motor driver is closed":
                            errors.append(str(exc))
                        return

            workers = [threading.Thread(target=update) for _ in range(3)]
            for worker in workers:
                worker.start()
            ready.wait()
            driver.close()
            for worker in workers:
                worker.join(timeout=1)
                self.assertFalse(worker.is_alive())
            self.assertEqual(errors, [])
            self.assertTrue(all(pin.closed for pin in created))

    def test_simulation_requires_neither_gpio_nor_picamera2(self):
        with patch.dict("sys.modules", {"gpiozero": None, "picamera2": None}):
            runtime = Runtime()
            try:
                self.assertIsNotNone(runtime.step())
            finally:
                runtime.close()

    def test_csi_rgb888_bgr_frame_and_cleanup(self):
        from unittest.mock import MagicMock
        device = MagicMock()
        frame = np.zeros((240, 320, 3), np.uint8)
        frame[0, 0] = (255, 0, 0)  # Picamera2 RGB888 bytes are already OpenCV blue.
        device.capture_array.return_value = frame
        fake = types.SimpleNamespace(Picamera2=lambda: device)
        with patch.dict("sys.modules", {"picamera2": fake}):
            camera = CSICamera()
            device.create_video_configuration.assert_called_once_with(
                main={"size": (320, 240), "format": "RGB888"}, controls={"FrameRate": 60})
            self.assertIs(camera.read(), frame)
            device.capture_array.assert_called_once_with("main")
            device.stop.side_effect = RuntimeError("stop failed")
            with self.assertRaises(RuntimeError):
                camera.close()
            device.close.assert_called_once()
            camera.close()
            with self.assertRaises(RuntimeError):
                camera.read()

    def test_csi_startup_failure_closes_camera(self):
        from unittest.mock import MagicMock
        device = MagicMock()
        device.start.side_effect = RuntimeError("camera unavailable")
        with patch.dict("sys.modules", {"picamera2": types.SimpleNamespace(Picamera2=lambda: device)}):
            with self.assertRaises(RuntimeError):
                CSICamera()
            device.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
