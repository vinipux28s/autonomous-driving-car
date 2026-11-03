from dataclasses import dataclass, field
from math import cos, sin, pi, hypot

import cv2
import numpy as np

from .config import Config


@dataclass
class Pose:
    x: float = 0.85
    y: float = 0.50
    theta: float = 0.0


def validated_pwm(left, right):
    values = np.asarray([left, right], dtype=float)
    if not np.isfinite(values).all() or np.any(np.abs(values) > 255):
        raise ValueError("PWM values must be finite and inside [-255, 255]")
    return tuple(int(round(v)) for v in values)


class Vehicle:
    def __init__(self, config=Config(), pose=None):
        self.config = config
        self.pose = pose or Pose()
        self.pwm = (0, 0)
        self.distance = 0.0

    def drive(self, left, right):
        self.pwm = validated_pwm(left, right)

    @property
    def velocities(self):
        left, right = (v / 255 * self.config.max_wheel_speed for v in self.pwm)
        return (left + right) / 2, (right - left) / self.config.wheel_track

    def step(self, dt):
        if not np.isfinite(dt) or dt <= 0 or dt > 0.25:
            raise ValueError("Physics timestep must be in (0, 0.25] seconds")
        v, omega = self.velocities
        p = self.pose
        end = p.theta + omega * dt
        if abs(omega) < 1e-9:
            p.x += v * cos(p.theta) * dt
            p.y += v * sin(p.theta) * dt
        else:
            p.x += v / omega * (sin(end) - sin(p.theta))
            p.y -= v / omega * (cos(end) - cos(p.theta))
        p.theta = (end + pi) % (2 * pi) - pi
        self.distance += abs(v) * dt

    def wheels(self):
        p, half = self.pose, self.config.wheel_track / 2
        return [(p.x - sin(p.theta) * side * half, p.y + cos(p.theta) * side * half)
                for side in (-1, 1)]


@dataclass(frozen=True)
class Straight:
    start: tuple[float, float]
    end: tuple[float, float]

    def points(self, offset=0.0):
        a, b = np.array(self.start), np.array(self.end)
        normal = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
        return np.linspace(a, b, max(2, int(np.linalg.norm(b - a) * 600))) + offset * normal


@dataclass(frozen=True)
class Curve:
    center: tuple[float, float]
    radius: float
    start_angle: float
    sweep: float = pi / 2

    def points(self, offset=0.0):
        angles = np.linspace(self.start_angle, self.start_angle + self.sweep, 480)
        radius = self.radius - offset * np.sign(self.sweep)
        return np.array(self.center) + radius * np.column_stack((np.cos(angles), np.sin(angles)))


@dataclass
class MissionObject:
    kind: str
    x: float
    y: float
    state: str = "red"
    heading: float = 0.0
    height: float = field(init=False)

    def __post_init__(self):
        heights = {"lamp": 0.08, "barrier": 0.025, "pedestrian": 0.045}
        if self.kind not in heights:
            raise ValueError(f"Unknown mission object: {self.kind}")
        if not np.isfinite([self.x, self.y, self.heading]).all():
            raise ValueError("Object position must be finite")
        allowed = {"lamp": {"red", "green"}, "barrier": {"closed", "open"},
                   "pedestrian": {"present", "absent"}}
        if self.state not in allowed[self.kind]:
            raise ValueError(f"Invalid {self.kind} state: {self.state}")
        self.height = heights[self.kind]


class World:
    """Reusable metric tiles; boundary offsets leave 20 cm of clear road."""
    scale = 400

    def __init__(self, config=Config(), gap=0.20, crosswalk=False):
        if not 0 <= gap <= 0.30:
            raise ValueError("Gap length must be between zero and 30 cm")
        self.config, self.gap = config, gap
        self.tiles = [
            Straight((0.8, 0.5), (2.0, 0.5)), Curve((2.0, 1.0), .5, -pi/2),
            Straight((2.5, 1.0), (2.5, 2.0)), Curve((2.0, 2.0), .5, 0),
            Straight((2.0, 2.5), (.8, 2.5)), Curve((.8, 2.0), .5, pi/2),
            Straight((.3, 2.0), (.3, 1.0)), Curve((.8, 1.0), .5, pi),
        ]
        self.objects: list[MissionObject] = []
        self.crosswalk = crosswalk
        self.stop_x = 1.74
        self.centerline = np.concatenate([t.points() for t in self.tiles])
        self.surface = self.render_surface()

    def pixel(self, points):
        points = np.asarray(points)
        return np.rint(np.column_stack((points[:, 0], self.config.arena_size - points[:, 1])) * self.scale).astype(np.int32)

    def render_surface(self):
        size = round(self.config.arena_size * self.scale)
        surface = np.zeros((size, size, 3), np.uint8)
        for tile in self.tiles:
            for side in (-1, 1):
                offset = side * (self.config.lane_width + self.config.line_width) / 2
                cv2.polylines(surface, [self.pixel(tile.points(offset))], False, (245, 245, 245), round(self.config.line_width * self.scale), cv2.LINE_AA)
        if self.gap:
            corners = self.pixel([(1.28, .33), (1.28 + self.gap, .67)])
            cv2.rectangle(surface, tuple(corners[0]), tuple(corners[1]), (0, 0, 0), -1)
        if self.crosswalk:
            for x in np.arange(self.stop_x, self.stop_x + .12, .04):
                corners = self.pixel([(x, .41), (x + .02, .59)])
                cv2.rectangle(surface, tuple(corners[0]), tuple(corners[1]), (245, 245, 245), -1)
        return surface

    def spawn(self, obj):
        if not 0 <= obj.x <= self.config.arena_size or not 0 <= obj.y <= self.config.arena_size:
            raise ValueError("Mission object must lie inside the arena")
        self.objects.append(obj)
        return obj

    def proximity(self, pose):
        distances = []
        for obj in self.objects:
            if obj.state in ("absent", "open"):
                continue
            dx, dy = obj.x - pose.x, obj.y - pose.y
            forward = dx * cos(pose.theta) + dy * sin(pose.theta)
            lateral = -dx * sin(pose.theta) + dy * cos(pose.theta)
            if forward > 0 and abs(lateral) < .18:
                distances.append(hypot(dx, dy))
        return min(distances, default=float("inf"))

    def lane_distance(self, x, y):
        return float(np.sqrt(np.min(np.sum((self.centerline - [x, y]) ** 2, axis=1))))

    def wheels_inside(self, vehicle):
        return all(self.lane_distance(x, y) <= self.config.lane_width / 2 for x, y in vehicle.wheels())
