"""Windows OpenSCAD runner. Run from iroc-chassis or any working directory."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import numpy as np
    from PIL import Image, ImageStat
    import trimesh
    from physics_engine import evaluate
    from mechanical_checks import inspect_safeguards
except ImportError as exc:
    raise SystemExit("Missing CAD dependency. Run: python -m pip install -r requirements.txt") from exc

ROOT = Path(__file__).resolve().parents[1]
PARTS = ("bottom_plate", "top_plate", "motor_caps", "buck_carrier",
         "driver_carrier", "driver_retainer", "camera_mast", "camera_carrier")
COUPONS = ("motor_fit_base", "motor_fit_cap", "battery_fit_gauge")
CAMERAS = {
    "iso": "322,420,308,0,0,35",
    "top": "0,0,650,0,0,0",
    "side": "630,0,45,0,0,45",
}
EXTRA_VIEWS = {
    "lower": ("lower_assembly", "322,420,314,0,0,20"),
    "wiring": ("wiring_only", "322,420,304,0,0,45"),
    "exploded": ("exploded", "364,490,380,0,0,65"),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_openscad(explicit: str | None = None) -> Path:
    candidates = [explicit] if explicit else [
        shutil.which("openscad.exe"), shutil.which("openscad"),
        r"C:\Program Files\OpenSCAD\openscad.exe",
        r"C:\Program Files (x86)\OpenSCAD\openscad.exe",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            executable = Path(candidate).resolve()
            # OpenSCAD's documented Windows console wrapper captures diagnostics.
            wrapper = executable.with_suffix(".com")
            return wrapper if sys.platform == "win32" and wrapper.is_file() else executable
    raise FileNotFoundError("OpenSCAD not found. Install OpenSCAD or pass --openscad PATH")


def next_version(history: Path) -> Path:
    history.mkdir(parents=True, exist_ok=True)
    versions = [int(match.group(1)) for path in history.iterdir()
                if path.is_dir() and (match := re.fullmatch(r"v(\d{3,})", path.name))]
    number = max(versions, default=0) + 1
    while True:
        version = history / f"v{number:03d}"
        try:
            version.mkdir()
            return version
        except FileExistsError:
            number += 1


def publish_snapshot(source: Path, builds: Path, name: str) -> None:
    """Copy completely before replacing latest/optimal; roll back failed swaps."""
    builds = builds.resolve()
    target = builds / name
    if name not in ("latest", "optimal") or target.resolve().parent != builds:
        raise ValueError("Snapshot destination must be builds/latest or builds/optimal")
    if target.is_symlink() or (hasattr(target, "is_junction") and target.is_junction()):
        raise ValueError("Refusing to replace a redirected snapshot directory")
    def copy_contents(snapshot):
        shutil.copytree(snapshot, target, dirs_exist_ok=True)
        # A locked Windows directory cannot be swapped. Prune stale files so
        # operational notes from an older version do not leak into the new one.
        for path in target.rglob("*"):
            if path.is_file() and not (snapshot / path.relative_to(target)).exists():
                if path.is_symlink() or not path.resolve().is_relative_to(target.resolve()):
                    raise ValueError("Refusing to prune a redirected snapshot file")
                path.unlink()
    with tempfile.TemporaryDirectory(prefix=f".{name}-", dir=builds) as temp:
        staged = Path(temp) / "new"
        backup = Path(temp) / "old"
        shutil.copytree(source, staged)
        if target.exists():
            try:
                target.rename(backup)
            except PermissionError:
                # Windows may hold the directory open while every file remains
                # writable (for example, an application's working directory).
                # Keep a complete backup and restore it if the file copy fails.
                shutil.copytree(target, backup)
                try:
                    copy_contents(staged)
                except OSError:
                    copy_contents(backup)
                    raise
                print(f"  Published {name} into its open Windows directory", flush=True)
                return
        try:
            staged.rename(target)
        except OSError:
            if backup.exists():
                backup.rename(target)
            raise


def compile_artifact(executable: Path, build: Path, mode: str, output: str,
                     timeout: float, *, camera: str | None = None) -> str:
    command = [str(executable), "--hardwarnings", "-o", str(build / output),
               "-D", f'render_mode="{mode}"',
               "-D", f"show_labels={'true' if camera else 'false'}"]
    if camera:
        values=[float(v) for v in camera.split(",")]
        delta=np.asarray(values[:3])-np.asarray(values[3:])
        tilt=math.degrees(math.acos(delta[2]/np.linalg.norm(delta)))
        azimuth=math.degrees(math.atan2(delta[1],delta[0]))+90 if np.linalg.norm(delta[:2])>1e-9 else 0
        command += ["-D", f"label_rotation=[{tilt},0,{azimuth}]",
                    "-D", "label_perspective=false",
                    "-D", f"label_view_target={values[3:]}",
                    "-D", f"label_view_distance={float(np.linalg.norm(delta))}"]
        command += ["--camera", camera, "--projection", "o",
                    "--imgsize", "1200,900", "--colorscheme", "Tomorrow"]
    else:
        command += ["--export-format", "binstl"]
    command += [str(build / "chassis.scad")]
    log_path = build / f"{Path(output).stem}.log"
    print(f"  OpenSCAD: {output}", flush=True)
    process = subprocess.Popen(command, cwd=build, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8", errors="replace")
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        # Killing openscad.com alone leaves its openscad.exe child running.
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=15)
        else:
            process.kill()
        stdout, stderr = process.communicate(timeout=15)
        log_path.write_text(f"Command: {command!r}\nInterrupted or timed out after {timeout}s\n"
                            + stdout + stderr, encoding="utf-8")
        if isinstance(exc, KeyboardInterrupt):
            raise
        raise RuntimeError(f"OpenSCAD timeout for {output}; see {log_path}") from exc
    log = stdout + stderr
    log_path.write_text(f"Command: {command!r}\n{log}", encoding="utf-8")
    if process.returncode or re.search(r"(?m)^\s*(ERROR|WARNING):", log):
        raise RuntimeError(f"OpenSCAD failed for {output}; see {log_path}")
    artifact = build / output
    if not artifact.is_file() or artifact.stat().st_size == 0:
        raise RuntimeError(f"OpenSCAD did not produce {output}; see {log_path}")
    if camera:
        with Image.open(artifact) as png:
            png.load()
            if png.size != (1200, 900) or max(ImageStat.Stat(png.convert("RGB")).stddev) < 2:
                raise ValueError(f"Invalid or blank render: {output}")
    return log


def read_layout(log: str) -> dict:
    for line in log.splitlines():
        prefix = 'ECHO: "IROC_META", '
        if line.startswith(prefix):
            return dict(json.loads(line[len(prefix):]))
    raise ValueError("chassis.scad did not emit IROC_META geometry metadata")


def load_mesh(path: Path) -> trimesh.Trimesh:
    mesh = trimesh.load_mesh(path, process=True)
    if not isinstance(mesh, trimesh.Trimesh) or mesh.is_empty or not np.isfinite(mesh.vertices).all():
        raise ValueError(f"Empty or invalid mesh: {path.name}")
    return mesh


def within_envelope(mesh: trimesh.Trimesh, limits: list[float]) -> bool:
    limits = np.asarray(limits, dtype=float)
    if limits.shape != (3,) or not np.isfinite(limits).all() or np.any(limits <= 0):
        raise ValueError("CAD limits must be three positive, finite dimensions")
    minimum = np.array([-limits[0]/2, -limits[1]/2, 0])
    maximum = np.array([limits[0]/2, limits[1]/2, limits[2]])
    return bool(np.all(mesh.bounds[0] >= minimum - 0.01)
                and np.all(mesh.bounds[1] <= maximum + 0.01))


def inspect_mesh(mesh: trimesh.Trimesh, limits: list[float]) -> dict:
    # Count connected pieces without optional scipy/networkx dependencies.
    parents = list(range(len(mesh.vertices)))
    def root(vertex):
        while parents[vertex] != vertex:
            parents[vertex] = parents[parents[vertex]]
            vertex = parents[vertex]
        return vertex
    for a, b in mesh.edges_unique:
        parents[root(int(a))] = root(int(b))
    return {
        "connected_pieces": len({root(i) for i in range(len(parents))}),
        "watertight": bool(mesh.is_watertight),
        "positive_volume": bool(math.isfinite(float(mesh.volume)) and mesh.volume > 0),
        "consistent_winding": bool(mesh.is_winding_consistent),
        "within_bounds": within_envelope(mesh, limits),
        "extents_xyz_mm": mesh.extents.tolist(),
        "bounds_xyz_mm": mesh.bounds.tolist(),
        "volume_mm3": float(mesh.volume),
    }


def assembly_envelope(meshes: dict[str, trimesh.Trimesh], layout: dict) -> dict:
    bounds = [mesh.bounds for mesh in meshes.values()]
    envelopes = layout["hardware_envelopes_mm"]
    if not envelopes:
        raise ValueError("CAD must export the hardware envelopes")
    for name, center, size in envelopes:
        center, size = np.asarray(center, dtype=float), np.asarray(size, dtype=float)
        if (center.shape != (3,) or size.shape != (3,) or not np.isfinite(center).all()
                or not np.isfinite(size).all() or np.any(size <= 0)):
            raise ValueError(f"Invalid hardware envelope: {name}")
        bounds.append(np.array([center-size/2, center+size/2]))
    # Preview-only harness still contributes to the physical vehicle envelope.
    for wire in layout.get("wiring", []):
        points, radius = np.asarray(wire[5]), wire[3]/2
        bounds.append(np.array([points.min(axis=0)-radius,points.max(axis=0)+radius]))
    if layout.get("camera_ribbon"):
        points=np.asarray(layout["camera_ribbon"])
        margin=np.array([layout["camera_ribbon_width_mm"]/2,.2,.2])
        bounds.append(np.array([points.min(axis=0)-margin,points.max(axis=0)+margin]))
    minimum = np.min([bound[0] for bound in bounds], axis=0)
    maximum = np.max([bound[1] for bound in bounds], axis=0)
    box = trimesh.creation.box(extents=maximum-minimum)
    box.apply_translation((minimum+maximum)/2)
    return {
        "source": "Printable STL bounds plus CAD-exported hardware envelopes (no text tags)",
        "watertight": "n/a", "consistent_winding": "n/a", "positive_volume": "n/a",
        "within_bounds": within_envelope(box, layout["limits_mm"]),
        "extents_xyz_mm": box.extents.tolist(), "bounds_xyz_mm": box.bounds.tolist(),
    }


def baseline_decision(optimal: Path, score: float, comparison_key: str,
                      eligible: bool, required_mechanical: bool = False) -> tuple[bool, str]:
    if not eligible:
        return False, "Not promoted: at least one required validation check failed."
    try:
        previous = float((optimal / "score.txt").read_text(encoding="utf-8").strip())
        if not math.isfinite(previous) or not 0 <= previous <= 100:
            raise ValueError("Invalid baseline")
    except (OSError, ValueError):
        return True, "Promoted: no valid optimal baseline exists."
    note = ""
    try:
        details = json.loads((optimal / "validation.json").read_text(encoding="utf-8"))
        if required_mechanical and (not details.get("mechanical_checks") or not all(details["mechanical_checks"].values())):
            return True, "Promoted: previous optimal is ineligible under the new mandatory mechanical safeguards; its source remains in history."
        if details["comparison_key"] != comparison_key:
            note = " Hardware constants/model/calibration differ; scores may not be comparable."
    except (OSError, ValueError, KeyError, TypeError):
        note = " Baseline provenance is unavailable."
    if score > previous:
        return True, f"Promoted: {score:.6f} > previous {previous:.6f}." + note
    return False, f"Optimal retained: {score:.6f} <= previous {previous:.6f}." + note


def write_report(build: Path, result: dict, hardware: dict) -> None:
    physics = result["physics"]
    checks = result["checks"]
    lines = ["# Chassis validation report", "", f"Build: `{result['version']}`  ",
             f"UTC: {result['created_utc']}  ",
             f"Result: **{'PASS' if result['passed'] else 'FAIL'}**", "",
             "## Pass/Fail Checklist", ""]
    for label, passed in checks.items():
        lines.append(f"- [{'x' if passed else ' '}] {'PASS' if passed else 'FAIL'}: {label}")
    lines += ["", "## Metrics", "", "| Metric | Value |", "| --- | ---: |"]
    extents = result["meshes"]["full_assembly"]["extents_xyz_mm"]
    acceleration = physics["acceleration_0_to_1_s"]
    rows = [
        ("Plastic mass (solid material estimate)", f"{physics['plastic_mass_g']:.2f} g"),
        ("Payload mass", f"{physics['payload_mass_g']:.2f} g"),
        ("Total weight (mass)", f"{physics['total_mass_g']:.2f} g"),
        ("L/W ratio", f"{physics['wheelbase_track_ratio']:.3f}"),
        ("CoM X / Y / Z (ground datum)", " / ".join(f"{v:.2f}" for v in physics['com_mm']) + " mm"),
        ("Z CoM / ratio", "Diagnostics only for the practical prototype"),
        ("Assembly width / length / height", " / ".join(f"{v:.2f}" for v in extents) + " mm"),
        ("No-load speed ceiling", f"{physics['no_load_speed_m_s']:.3f} m/s"),
        ("Top straight speed (estimated loaded)", f"{physics['max_straight_speed_m_s']:.3f} m/s"),
        ("0 to 1 m/s", "Unreachable" if acceleration is None else f"{acceleration:.3f} s"),
        ("Initial acceleration", f"{physics['initial_acceleration_m_s2']:.3f} m/s^2"),
        ("Pivot scrubbing drag torque", f"{physics['scrubbing_drag_torque_nm']:.4f} N m"),
        ("Available pivot yaw torque", f"{physics['available_yaw_torque_nm']:.4f} N m"),
        ("Legacy performance score (not a release criterion)", f"{physics['performance_score']:.4f} / 100"),
    ]
    lines += [f"| {label} | {value} |" for label, value in rows]
    lines += ["", "## Mesh diagnostics", "",
              "| Mesh | Watertight | Winding | Positive volume | Within envelope |",
              "| --- | --- | --- | --- | --- |"]
    for name, mesh in result["meshes"].items():
        lines.append(f"| {name} | {mesh['watertight']} | {mesh['consistent_winding']} | "
                     f"{mesh['positive_volume']} | {mesh['within_bounds']} |")
    if result.get("mechanical_checks"):
        lines += ["", "## Mechanical geometry safeguards", ""]
        for label, passed in result["mechanical_checks"].items():
            lines.append(f"- [{'x' if passed else ' '}] {'PASS' if passed else 'FAIL'}: {label}")
        lines += ["", "These checks combine CAD dimensions and occupied/clear samples in the exported STLs. They do not simulate loads, layer adhesion, fatigue or cable forces."]
    lines += ["", "Printable integrity is checked on every assembly part STL. Fit coupons are checked separately and excluded from vehicle mass. The full assembly "
              "row combines those mesh bounds with CAD-exported hardware envelopes; it is a "
              "bounds check, not another STL. Text tags are excluded.",
              "", "## Physical validation", "",
              "**PENDING.** Digital PASS covers sampled geometry and nominal envelopes only. "
              "It does not establish real component fit, stiffness, clamp holding force, thermal "
              "behavior, loaded clearance, electrical capacity or turning performance. "
              "Follow the physical-test checklist before a full print or driving release.",
              "", "## Model assumptions", "", hardware["assumptions"], "",
              f"Motor: {hardware['motor_no_load_rpm']:g} RPM, "
              f"{hardware['motor_stall_torque_nm']:g} N m per motor, "
              f"efficiency {hardware['drivetrain_efficiency']:g}. "
              f"Friction (longitudinal/lateral/rolling): {hardware['longitudinal_friction']:g} / "
              f"{hardware['lateral_friction']:g} / {hardware['rolling_resistance']:g}.", "",
              "Volume is measured in mm^3, divided by 1000 for cm^3, then multiplied by "
              f"{hardware['plastic_density_g_cm3']:g} g/cm^3. CoM weights solid-plastic "
              "mesh mass properties and each payload mass at its CAD-exported position. "
              "Plastic properties sum all assembly part meshes without a Boolean union. "
              "The practical safeguards sample selected occupied and clear regions; this is not exhaustive collision detection. "
              "X is width, +Y is forward, and Z=0 is the tire contact plane.", "",
              "Speed uses a linear DC torque-speed curve and rolling resistance. Acceleration "
              "integrates that curve with a longitudinal traction cap. Pivot drag assumes "
              "four equally loaded tire contacts and Coulomb lateral friction; neither "
              "traction estimate models tire deformation, current limits or dynamic load transfer.", "",
              "Score = 35 * clamp((400 - mass_g) / 215) + "
              "40 * clamp((50 - Z_mm) / 35) + 25 * ratio_quality. "
              "ratio_quality is 1 inside [0.60, 0.85], falling linearly to 0 at a "
              "distance of 0.40 from that interval. clamp limits each term to [0, 1].", "",
              "Manufacturer verification scope and sources: [README](README.md#hardware-provenance). "
              "This report does not establish exhaustive component clearance, structural strength, "
              "printability without supports, electrical compatibility or physical handling.", "",
              "## Warnings", ""]
    lines += [f"- {warning}" for warning in physics["warnings"]] or ["None."]
    lines += ["", "## Versioning", "", result["optimal_decision"], "",
              "`score.txt` stores the unrounded score. Only builds passing every checklist item "
              "can become optimal. Ties retain the existing optimal build. Changed constants, "
              "physics code or calibration are flagged in the comparison; prior runs remain in history.",
              "", "## Views", "", "![Isometric assembly](iso.png)", "",
              "![Top assembly](top.png)", "", "![Side assembly](side.png)", "",
              "![Lower assembly](lower.png)", "", "![Complete harness](wiring.png)", "",
              "![Exploded assembly](exploded.png)", "",
              "PNG views use colored OpenCSG previews; STL diagnostics use CGAL solid exports.",
              "", "## AI Changes Summary", ""]
    (build / "validation_report.md").write_text("\n".join(lines), encoding="utf-8")


def run(executable: Path, builds: Path, timeout: float) -> tuple[Path, bool]:
    checksum = (ROOT / "params.sha256").read_text(encoding="ascii").split()
    if not checksum or not re.fullmatch(r"[0-9a-f]{64}", checksum[0]):
        raise ValueError("Invalid params.sha256 revision checksum")
    expected = checksum[0]
    if digest(ROOT / "params.scad") != expected:
        raise ValueError("params.scad differs from its recorded revision; review the change and update params.sha256 deliberately")
    build = next_version(builds / "history")
    print(f"Build: {build.name}", flush=True)
    try:
        # Compile the archived source so every output is reproducible from its snapshot.
        for name in ("params.scad", "params.sha256", "chassis.scad", "wiring.scad", "hardware.json", "requirements.txt", "README.md", "redesign-decisions.json"):
            shutil.copyfile(ROOT / name, build / name)
        (build / "scripts").mkdir()
        for source in (ROOT / "scripts").glob("*.py"):
            shutil.copyfile(source, build / "scripts" / source.name)
        if digest(build / "params.scad") != expected:
            raise ValueError("Hardware constants changed during source capture")
        # Refuse a concurrent physics-code edit after Python imported the module.
        if digest(build / "scripts" / "physics_engine.py") != LOADED_PHYSICS_HASH:
            raise ValueError("Physics engine changed during execution; rerun validation")
        hardware = json.loads((build / "hardware.json").read_text(encoding="utf-8"))
        log = ""
        for mode in PARTS:
            current_log = compile_artifact(executable, build, mode, f"{mode}.stl", timeout)
            if not log:
                log = current_log
        layout = read_layout(log)
        limits = layout["limits_mm"]
        meshes = {mode: load_mesh(build / f"{mode}.stl") for mode in PARTS}
        coupon_diagnostics = {}
        for mode in COUPONS:
            compile_artifact(executable, build, mode, f"{mode}.stl", timeout)
            coupon_diagnostics[mode] = inspect_mesh(load_mesh(build / f"{mode}.stl"), limits)
        diagnostics = {name: inspect_mesh(mesh, limits) for name, mesh in meshes.items()}
        integrity = all(all(diagnostics[name][key] for key in
                           ("watertight", "consistent_winding", "positive_volume")) for name in PARTS)
        if not integrity:
            raise ValueError("Printable mesh is not a closed, consistently oriented solid; inspect STL logs")
        diagnostics["full_assembly"] = assembly_envelope(meshes, layout)
        physics = evaluate(trimesh.util.concatenate(list(meshes.values())), hardware, layout)
        for name, camera in CAMERAS.items():
            compile_artifact(executable, build, "full_assembly", f"{name}.png", timeout, camera=camera)
        for name, (mode, camera) in EXTRA_VIEWS.items():
            compile_artifact(executable, build, mode, f"{name}.png", timeout, camera=camera)
        checks = {
            "Watertight printable STLs, positive volume and consistent winding": integrity,
            "Each printable part connected; motor_caps contains exactly four clamps": all(
                d["connected_pieces"] == (4 if name == "motor_caps" else 1)
                for name, d in diagnostics.items() if name != "full_assembly"),
            "Assembled dimensions and position within conservative 180 mm on every axis": all(d["within_bounds"] for d in diagnostics.values()),
            "Fit samples are closed, positive solids within printing envelope": all(
                all(d[k] for k in ("watertight", "consistent_winding", "positive_volume", "within_bounds"))
                for d in coupon_diagnostics.values()),
        }
        hashes = {str(path.relative_to(build)).replace("\\", "/"): digest(path)
                  for path in sorted(build.rglob("*")) if path.is_file() and path.suffix in (".scad", ".py", ".json")}
        comparison_key = hashlib.sha256("".join(hashes[name] for name in
                                               ("params.scad", "hardware.json", "scripts/physics_engine.py")).encode()).hexdigest()
        mechanical_checks = inspect_safeguards(meshes, layout)
        if layout.get("wiring"):
            (build / "wiring-netlist.json").write_text(json.dumps({
                "scope":"Preview routing / proposed one-driver pin map; verify actual breakout silkscreen",
                "gpio_map":layout["gpio_map"],"wires":layout["wiring"],
                "camera_ribbon":layout["camera_ribbon"]},indent=2)+"\n",encoding="utf-8")
        passed = all(checks.values()) and all(mechanical_checks.values())
        promote, decision = baseline_decision(builds / "optimal", physics["performance_score"], comparison_key, passed,
                                              required_mechanical=bool(mechanical_checks))
        version_info = subprocess.run([str(executable), "--version"], capture_output=True, text=True, timeout=15)
        result = {
            "version": build.name, "created_utc": datetime.now(timezone.utc).isoformat(),
            "passed": passed, "checks": checks, "meshes": diagnostics, "layout": layout,
            "physics": physics, "comparison_key": comparison_key, "source_sha256": hashes,
            "mechanical_checks": mechanical_checks,
            "fit_samples": coupon_diagnostics,
            "physical_validation": "PENDING: see physical-test checklist; digital checks are not physical certification",
            "openscad": (version_info.stdout + version_info.stderr).strip(),
            "python": sys.version,
            "dependencies": {name: importlib.metadata.version(name) for name in ("numpy", "trimesh", "Pillow")},
            "optimal_decision": decision,
        }
        (build / "score.txt").write_text(f"{physics['performance_score']:.17g}\n", encoding="ascii")
        (build / "validation.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        write_report(build, result, hardware)
        publish_snapshot(build, builds, "latest")
        if promote:
            publish_snapshot(build, builds, "optimal")
        print(f"{'PASS' if passed else 'FAIL'}: {physics['total_mass_g']:.2f} g, "
              f"Z CoM {physics['com_mm'][2]:.2f} mm, score {physics['performance_score']:.4f}/100")
        print(decision)
        for warning in physics["warnings"]:
            print(f"Warning: {warning}")
        print(f"Report: {builds / 'latest' / 'validation_report.md'}")
        return build, passed
    except Exception as exc:
        (build / "failure.txt").write_text(f"{type(exc).__name__}: {exc}\n", encoding="utf-8")
        failure_report = ["# Chassis validation report", "", f"Build: `{build.name}`", "",
                          "Result: **FAIL**", "", f"{type(exc).__name__}: {exc}", "",
                          "Compilation/solid inspection did not complete; physics and score are unavailable.", ""]
        if "diagnostics" in locals():
            failure_report += ["## Mesh diagnostics", "", "```json", json.dumps(diagnostics, indent=2), "```", ""]
        failure_report += ["## AI Changes Summary", ""]
        (build / "validation_report.md").write_text("\n".join(failure_report), encoding="utf-8")
        raise


LOADED_PHYSICS_HASH = digest(ROOT / "scripts" / "physics_engine.py")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--openscad", help="Override the OpenSCAD executable path")
    parser.add_argument("--builds-dir", type=Path, default=ROOT / "builds" / "practical", help="Alternate artifact directory; practical builds are separate from legacy optimization history")
    parser.add_argument("--timeout", type=float, default=900, help="Per-artifact OpenSCAD timeout in seconds (default: 900)")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be positive and finite")
    builds = args.builds_dir.resolve()
    lock = builds / ".validation-lock"
    acquired = False
    try:
        executable = find_openscad(args.openscad)
        builds.mkdir(parents=True, exist_ok=True)
        try:
            lock.mkdir()
        except FileExistsError as exc:
            raise RuntimeError(f"Validation already running. If a previous process crashed, remove {lock}") from exc
        acquired = True
        _, passed = run(executable, builds, args.timeout)
        return 0 if passed else 1
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, subprocess.SubprocessError) as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        return 2
    finally:
        if acquired:
            lock.rmdir()


if __name__ == "__main__":
    raise SystemExit(main())
