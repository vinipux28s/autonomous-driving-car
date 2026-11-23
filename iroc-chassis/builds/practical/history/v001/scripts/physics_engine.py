"""SI kinematics and mm/g mass properties; no CAD generation or file mutation."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import trimesh

MODEL_VERSION = "iroc-physics-1"


def _number(config: dict, name: str, *, zero_ok: bool = False) -> float:
    value = float(config[name])
    if not math.isfinite(value) or (value < 0 if zero_ok else value <= 0):
        raise ValueError(f"{name} must be finite and {'nonnegative' if zero_ok else 'positive'}")
    return value


def evaluate(mesh: trimesh.Trimesh, hardware: dict, layout: dict) -> dict[str, Any]:
    """Evaluate a closed, solid plastic assembly mesh in assembly coordinates.

    Payload positions are exported by chassis.scad; masses and motor/friction
    calibration are separate. Mesh volume assumes solid PLA, not slicer infill.
    """
    if (mesh.is_empty or not mesh.is_watertight or not mesh.is_winding_consistent
            or not math.isfinite(float(mesh.volume)) or mesh.volume <= 0):
        raise ValueError("Physics requires a watertight, positively oriented plastic mesh")
    density = _number(hardware, "plastic_density_g_cm3")
    payload_mass = _number(hardware, "payload_mass_g")
    positions = dict(layout["component_positions_mm"])
    masses = hardware["component_masses_g"]
    if set(positions) != set(masses):
        raise ValueError("Component masses must match the CAD component names exactly")
    weights = np.array([_number(masses, name) for name in positions])
    coordinates = np.array(list(positions.values()), dtype=float)
    if coordinates.shape != (len(weights), 3) or not np.isfinite(coordinates).all():
        raise ValueError("Each component requires a finite XYZ position in mm")
    if not math.isclose(float(weights.sum()), payload_mass, abs_tol=1e-6):
        raise ValueError("Component mass split must sum to payload_mass_g")
    plastic_mass = float(mesh.volume) / 1000 * density
    total_mass = plastic_mass + payload_mass
    plastic_com = np.asarray(mesh.center_mass)
    if not np.isfinite(plastic_com).all():
        raise ValueError("Plastic center of mass must be finite")
    com = (plastic_com * plastic_mass + (coordinates * weights[:, None]).sum(axis=0)) / total_mass
    wheelbase = _number(layout, "wheelbase_mm")
    track = _number(layout, "track_width_mm")
    radius = _number(layout, "wheel_diameter_mm") / 2000
    ratio = wheelbase / track
    rpm = _number(hardware, "motor_no_load_rpm")
    torque = _number(hardware, "motor_stall_torque_nm")
    motors = _number(hardware, "motor_count")
    if motors != 4:
        raise ValueError("This chassis requires exactly four drive motors")
    efficiency = _number(hardware, "drivetrain_efficiency")
    if efficiency > 1:
        raise ValueError("drivetrain_efficiency must be <= 1")
    mu = _number(hardware, "longitudinal_friction", zero_ok=True)
    lateral_mu = _number(hardware, "lateral_friction", zero_ok=True)
    rolling = _number(hardware, "rolling_resistance", zero_ok=True)
    kg = total_mass / 1000
    gravity = kg * 9.80665
    no_load_speed = rpm * 2 * math.pi * radius / 60
    stall_force = motors * torque * efficiency / radius
    traction_force = mu * gravity
    rolling_force = rolling * gravity
    initial_force = min(stall_force, traction_force) - rolling_force
    max_speed = (max(0.0, no_load_speed * (1 - rolling_force / stall_force))
                 if initial_force > 0 else 0.0)

    # Linear DC torque-speed curve plus a Coulomb traction cap, level ground.
    # Analytic integration avoids a time-step-dependent acceleration estimate.
    acceleration_time = None
    target = 1.0
    if max_speed > target and initial_force > 0:
        transition_speed = max(0.0, no_load_speed * (1 - traction_force / stall_force))
        constant_end = min(target, transition_speed)
        acceleration_time = constant_end * kg / initial_force
        if constant_end < target:
            force_start = stall_force * (1 - constant_end / no_load_speed) - rolling_force
            force_end = stall_force * (1 - target / no_load_speed) - rolling_force
            acceleration_time += kg * no_load_speed / stall_force * math.log(force_start / force_end)

    # Four equally loaded contacts, quasi-static pivot turn: sum(mu*N*|y|).
    scrubbing_torque = lateral_mu * gravity * wheelbase / 2000
    available_yaw_torque = max(0.0, initial_force) * track / 2000
    clamp = lambda value: max(0.0, min(1.0, value))
    mass_quality = clamp((400 - total_mass) / (400 - 185))
    com_quality = clamp((50 - float(com[2])) / (50 - 15))
    distance_from_target = max(0.6 - ratio, 0, ratio - 0.85)
    ratio_quality = clamp(1 - distance_from_target / 0.4)
    score = 35 * mass_quality + 40 * com_quality + 25 * ratio_quality
    warnings = []
    if com[2] > 25:
        warnings.append("Center of mass exceeds 25.0 mm above the ground")
    if ratio > 1:
        warnings.append("L/W exceeds 1.0: increased tire scrubbing")
    elif not 0.6 <= ratio <= 0.85:
        warnings.append("L/W lies outside the 0.60-0.85 target")
    if acceleration_time is None:
        warnings.append("1 m/s is unreachable with this motor/friction configuration")
    if scrubbing_torque > available_yaw_torque:
        warnings.append("Estimated pivot scrubbing torque exceeds available yaw torque")
    return {
        "model_version": MODEL_VERSION,
        "plastic_volume_mm3": float(mesh.volume),
        "plastic_mass_g": plastic_mass,
        "payload_mass_g": payload_mass,
        "total_mass_g": total_mass,
        "plastic_com_mm": plastic_com.tolist(),
        "com_mm": com.tolist(),
        "wheelbase_track_ratio": ratio,
        "no_load_speed_m_s": no_load_speed,
        "max_straight_speed_m_s": max_speed,
        "initial_acceleration_m_s2": max(0.0, initial_force / kg),
        "acceleration_0_to_1_s": acceleration_time,
        "scrubbing_drag_torque_nm": scrubbing_torque,
        "available_yaw_torque_nm": available_yaw_torque,
        "performance_score": score,
        "warnings": warnings,
    }
