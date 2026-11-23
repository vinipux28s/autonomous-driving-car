"""Focused regression checks, independent of OpenSCAD and physical hardware."""

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import trimesh

from physics_engine import evaluate
from mechanical_checks import contains_points, boxes_overlap, inspect_wiring
from validate_chassis import assembly_envelope, baseline_decision, next_version, publish_snapshot, within_envelope

ROOT = Path(__file__).resolve().parents[1]


class PhysicsChecks(unittest.TestCase):
    def setUp(self):
        self.mesh = trimesh.creation.box(extents=[10, 10, 10])
        self.mesh.apply_translation([0, 0, 5])
        self.config = json.loads((ROOT / "hardware.json").read_text(encoding="utf-8"))
        self.layout = {
            "wheelbase_mm": 84, "track_width_mm": 100, "wheel_diameter_mm": 43,
            "component_positions_mm": [[name, [0, 0, 10]] for name in self.config["component_masses_g"]],
        }

    def test_vertical_ray_solid_and_clear_samples(self):
        self.assertEqual(contains_points(self.mesh, [[0,0,5],[4.9,4.9,5],[6,0,5],[0,0,11],[0,0,-1]]).tolist(),[True,True,False,False,False])

    def test_wire_insulation_collision_even_when_centerline_is_clear(self):
        mesh=trimesh.creation.box(extents=[10,10,10])
        layout={"track_width_mm":130,"wheelbase_mm":130,"gpio_map":[],
                "camera_ribbon":[[-20,0,20],[20,0,20]],"camera_ribbon_width_mm":15,
                "wiring":[["test","A","B",1.8,"red",[[-10,0,5.5],[10,0,5.5]]]]}
        label='All routed wire insulation samples clear exported printed parts'
        self.assertFalse(inspect_wiring({"obstacle":mesh},layout)[label])
        layout['wiring'][0][5]=[[-10,0,8],[10,0,8]]
        self.assertTrue(inspect_wiring({"obstacle":mesh},layout)[label])

    def test_side_extraction_checks_the_path_between_endpoints(self):
        # A post outside both endpoint boxes can still trap the moving battery.
        self.assertFalse(boxes_overlap([0,0,25], [95,80,25], [55,0,25], [4,4,20]))
        self.assertFalse(boxes_overlap([110,0,25], [95,80,25], [55,0,25], [4,4,20]))
        self.assertTrue(boxes_overlap([55,0,25], [205,80,25], [55,0,25], [4,4,20]))
        self.assertFalse(boxes_overlap([55,0,25], [205,80,25], [65,65,21.5], [19,43,43]))

    def test_volume_units_and_weighted_com(self):
        result = evaluate(self.mesh, self.config, self.layout)
        density = self.config["plastic_density_g_cm3"]
        self.assertAlmostEqual(result["plastic_mass_g"], density)
        payload = self.config["payload_mass_g"]
        self.assertAlmostEqual(result["total_mass_g"], payload + density)
        self.assertAlmostEqual(result["com_mm"][2], (density * 5 + payload * 10) / (payload + density))
        self.assertAlmostEqual(result["wheelbase_track_ratio"], 0.84)
        self.assertGreaterEqual(result["performance_score"], 0)
        self.assertLessEqual(result["performance_score"], 100)

    def test_one_driver_payload(self):
        self.assertEqual(self.config["payload_mass_g"], sum(self.config["component_masses_g"].values()))
        masses = self.config["component_masses_g"]
        self.assertEqual([name for name in masses if name.startswith("driver_")], ["driver_center"])
        self.assertIn("fasteners", masses)
        self.assertIn("wiring_straps", masses)
        self.assertEqual(len([key for key in masses if key.startswith("standoff_")]),4)

    def test_unreachable_speed_and_reachable_integration(self):
        slow = evaluate(self.mesh, self.config, self.layout)
        self.assertIsNone(slow["acceleration_0_to_1_s"])
        self.assertAlmostEqual(slow["no_load_speed_m_s"], 300 * np.pi * 0.043 / 60)
        self.config["motor_no_load_rpm"] = 1200
        fast = evaluate(self.mesh, self.config, self.layout)
        # Independent time-domain integration checks both traction and motor limits.
        dt, speed, elapsed = 0.00001, 0.0, 0.0
        mass = fast["total_mass_g"] / 1000
        while speed < 1 and elapsed < 5:
            force = min(4 * 0.02 * 0.75 / 0.0215 * (1 - speed / fast["no_load_speed_m_s"]),
                        0.8 * mass * 9.80665) - 0.03 * mass * 9.80665
            speed += force / mass * dt
            elapsed += dt
        self.assertAlmostEqual(fast["acceleration_0_to_1_s"], elapsed, delta=0.0001)

    def test_warnings_and_physical_input_rejection(self):
        high_layout = copy.deepcopy(self.layout)
        high_layout["wheelbase_mm"] = 120
        for component in high_layout["component_positions_mm"]:
            component[1][2] = 60
        result = evaluate(self.mesh, self.config, high_layout)
        self.assertTrue(any("25.0 mm" in message for message in result["warnings"]))
        self.assertTrue(any("scrubbing" in message for message in result["warnings"]))
        self.config["motor_no_load_rpm"] = float("nan")
        with self.assertRaises(ValueError):
            evaluate(self.mesh, self.config, self.layout)
        self.config["motor_no_load_rpm"] = 300
        self.config["component_masses_g"]["battery"] += 1
        with self.assertRaises(ValueError):
            evaluate(self.mesh, self.config, self.layout)

    def test_zero_traction_and_invalid_mesh(self):
        self.config["longitudinal_friction"] = 0
        result = evaluate(self.mesh, self.config, self.layout)
        self.assertEqual(result["max_straight_speed_m_s"], 0)
        self.assertIsNone(result["acceleration_0_to_1_s"])
        with self.assertRaises(ValueError):
            evaluate(trimesh.Trimesh(), self.config, self.layout)

    def test_envelope_uses_ground_and_centered_position(self):
        self.assertTrue(within_envelope(self.mesh, [120, 180, 140]))
        self.mesh.apply_translation([70, 0, 0])
        self.assertFalse(within_envelope(self.mesh, [120, 180, 140]))
        self.mesh.apply_translation([-70, 0, -1])
        self.assertFalse(within_envelope(self.mesh, [120, 180, 140]))

    def test_hardware_envelopes_include_wheel_width(self):
        layout = {"limits_mm": [120, 180, 140], "hardware_envelopes_mm": [
            ["wheel_left", [-50, 42, 21.5], [19, 43, 43]],
            ["wheel_right", [50, 42, 21.5], [19, 43, 43]],
        ]}
        result = assembly_envelope({"part": self.mesh}, layout)
        self.assertTrue(result["within_bounds"])
        self.assertAlmostEqual(result["extents_xyz_mm"][0], 119)
        layout["hardware_envelopes_mm"][1][1][0] = 52
        self.assertFalse(assembly_envelope({"part": self.mesh}, layout)["within_bounds"])


class ArchiveChecks(unittest.TestCase):
    def test_snapshot_to_open_windows_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            builds = Path(temp)
            source, target = builds / "source", builds / "optimal"
            source.mkdir()
            target.mkdir()
            (source / "score.txt").write_text("80")
            (target / "score.txt").write_text("70")
            (target / "failure.txt").write_text("older build only")
            original_rename = Path.rename
            def locked_directory(path, destination):
                if path == target:
                    raise PermissionError("Directory is held open")
                return original_rename(path, destination)
            with patch.object(Path, "rename", locked_directory):
                publish_snapshot(source, builds, "optimal")
            self.assertEqual((target / "score.txt").read_text(), "80")
            self.assertFalse((target / "failure.txt").exists())

    def test_versions_and_transactional_snapshots(self):
        with tempfile.TemporaryDirectory() as temp:
            builds = Path(temp)
            first = next_version(builds / "history")
            self.assertEqual(first.name, "v001")
            (builds / "history" / "v007").mkdir()
            (builds / "history" / "unrelated").mkdir()
            (builds / "history" / "v900").touch()  # Files are not version directories.
            self.assertEqual(next_version(builds / "history").name, "v008")
            (first / "marker.txt").write_text("first", encoding="ascii")
            publish_snapshot(first, builds, "latest")
            (first / "marker.txt").write_text("second", encoding="ascii")
            publish_snapshot(first, builds, "latest")
            self.assertEqual((builds / "latest" / "marker.txt").read_text(), "second")
            with self.assertRaises(ValueError):
                publish_snapshot(first, builds, "history")

    def test_optimal_scores_ties_and_failed_builds(self):
        with tempfile.TemporaryDirectory() as temp:
            optimal = Path(temp)
            self.assertTrue(baseline_decision(optimal, 60, "same", True)[0])
            (optimal / "score.txt").write_text("60", encoding="ascii")
            (optimal / "validation.json").write_text(json.dumps({"passed": True, "comparison_key": "same"}))
            self.assertFalse(baseline_decision(optimal, 60, "same", True)[0])
            self.assertFalse(baseline_decision(optimal, 59, "same", True)[0])
            self.assertTrue(baseline_decision(optimal, 61, "same", True)[0])
            self.assertTrue(baseline_decision(optimal, 55, "same", True, required_mechanical=True)[0])
            (optimal / "validation.json").write_text(json.dumps({"passed": True, "comparison_key": "same", "mechanical_checks": {"safe": True}}))
            self.assertFalse(baseline_decision(optimal, 55, "same", True, required_mechanical=True)[0])
            self.assertFalse(baseline_decision(optimal, 100, "same", False)[0])
            self.assertFalse(baseline_decision(optimal, 40, "changed", True)[0])
            (optimal / "validation.json").unlink()
            self.assertFalse(baseline_decision(optimal, 40, "changed", True)[0])
            (optimal / "score.txt").write_text("nan", encoding="ascii")
            self.assertTrue(baseline_decision(optimal, 60, "same", True)[0])


if __name__ == "__main__":
    unittest.main()
