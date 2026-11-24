import json
from math import pi, sin, cos
from pathlib import Path
import tempfile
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
            self.assertLessEqual(max(abs(x) for x in pair), 127)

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
                             {"pins": {"left": [5, 6, 13]}},
                             {"pins": {"rear_right": [19, 25, 18]}}):
                path.write_text(json.dumps(settings))
                with self.assertRaises(ValueError):
                    load_settings(path)

    def test_live_runtime_uses_one_driver_and_optional_ultrasonic(self):
        frame = SyntheticCamera(World(gap=0), Vehicle()).read()
        with patch("autocar.app.CSICamera") as camera, patch("autocar.hardware.TB6612FNG") as motor, \
                patch("autocar.hardware.Ultrasonic") as sensor:
            camera.return_value.read.return_value = frame
            config = Config()
            runtime = Runtime(config=config, mode="csi", hardware=True)
            try:
                motor.assert_called_once_with(left=(5, 6, 12), right=(21, 26, 13),
                                              standby=22, config=config)
                sensor.assert_not_called()
                runtime.step()
                self.assertNotEqual(runtime.command, (0, 0))
                self.assertLessEqual(max(map(abs, runtime.command)), 127)
                motor.return_value.drive.assert_called_once_with(*runtime.command)
                runtime.stop()
                motor.return_value.stop.assert_called_once()
                camera.return_value.read.return_value = None
                self.assertIsNone(runtime.step())
                self.assertEqual(motor.return_value.stop.call_count, 2)
            finally:
                runtime.close()
            motor.return_value.close.assert_called_once()
            sensor.return_value.read.return_value = None
            runtime = Runtime(config=Config(ultrasonic_enabled=True, gpio_chip=0), mode="csi", hardware=True)
            sensor.assert_called_once_with(echo=24, trigger=23, gpio_chip=0)
            runtime.close()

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
