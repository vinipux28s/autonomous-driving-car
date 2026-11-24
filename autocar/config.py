from dataclasses import dataclass
from math import isfinite, radians, tan, hypot
from numbers import Real


@dataclass(frozen=True)
class Config:
    arena_size: float = 3.0
    lane_width: float = 0.20
    line_width: float = 0.02
    wheel_track: float = 0.16
    wheel_radius: float = 0.0325
    max_wheel_rpm: float = 110.0
    camera_height: float = 0.12
    camera_pitch_deg: float = 25.0
    camera_diagonal_fov_deg: float = 120.0
    camera_horizontal_fov_deg: float | None = None
    camera_vertical_fov_deg: float | None = None
    width: int = 320
    height: int = 240
    roi_split: float = 0.60
    fps: int = 60
    cruise_speed: float = 0.16
    proximity_threshold: float = 0.20
    hold_seconds: float = 1.6
    lane_min_confidence: float = 0.55
    kp: float = 12.5
    ki: float = 0.15
    kd: float = 0.25
    lookahead: float = 0.16
    motor_max_pwm: float = 0.50
    motor_pwm_frequency: float = 10000
    motor_acceleration_s: float = 0.20
    motor_deceleration_s: float = 0.375
    motor_reverse_pause_s: float = 0.25
    motor_watchdog_s: float = 0.25
    gpio_chip: int | None = None
    ultrasonic_enabled: bool = False

    def __post_init__(self):
        for name, value in vars(self).items():
            if name == "ultrasonic_enabled":
                if type(value) is not bool:
                    raise ValueError("ultrasonic_enabled must be a boolean")
                continue
            if name == "gpio_chip":
                if value is not None and (type(value) is not int or value < 0):
                    raise ValueError("gpio_chip must be a nonnegative integer or null")
                continue
            if name in ("camera_horizontal_fov_deg", "camera_vertical_fov_deg") and value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
                raise ValueError(f"{name} must be a finite number")
        for name in ("arena_size", "lane_width", "line_width", "wheel_track",
                     "wheel_radius", "max_wheel_rpm", "camera_height", "cruise_speed",
                     "proximity_threshold", "hold_seconds", "lookahead"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")
        if not 1/255 <= self.motor_max_pwm <= .50:
            raise ValueError("motor_max_pwm must lie in [1/255, 0.50] for the 3S motor supply")
        if not .1 <= self.motor_pwm_frequency <= 10000:
            raise ValueError("lgpio PWM frequency must lie in [0.1, 10000] Hz; 15-20 kHz needs another backend")
        for name in ("motor_acceleration_s", "motor_deceleration_s", "motor_reverse_pause_s", "motor_watchdog_s"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be positive")
        if any(type(value) is not int for value in (self.width, self.height, self.fps)):
            raise ValueError("Frame dimensions and frame rate must be integers")
        if self.width < 64 or self.height < 48 or self.fps <= 0:
            raise ValueError("Invalid frame dimensions or frame rate")
        if not 0 < self.roi_split < 1:
            raise ValueError("roi_split must lie between zero and one")
        if not 0 < self.lane_min_confidence <= 1:
            raise ValueError("lane_min_confidence must lie in (0, 1]")
        if not 0 < self.camera_pitch_deg < 90 or not 0 < self.camera_diagonal_fov_deg < 180:
            raise ValueError("Invalid camera angles")
        axes = (self.camera_horizontal_fov_deg, self.camera_vertical_fov_deg)
        if (axes[0] is None) != (axes[1] is None):
            raise ValueError("Horizontal and vertical camera FOV must be calibrated together")
        if axes[0] is not None and any(not 0 < angle < 180 for angle in axes):
            raise ValueError("Camera axis FOV angles must lie in (0, 180)")
        if self.wheel_track >= self.lane_width:
            raise ValueError("Wheel track must fit inside the lane")
        if self.arena_size != 3.0:
            raise ValueError("The supplied modular arena is 3 x 3 meters")
        if any(not isfinite(v) or v < 0 for v in (self.kp, self.ki, self.kd)):
            raise ValueError("PID gains must be finite and nonnegative")

    @property
    def focal(self):
        """Nominal focal length for a rectilinear diagonal-FOV calibration."""
        return hypot(self.width, self.height) / (2 * tan(radians(self.camera_diagonal_fov_deg) / 2))

    @property
    def focal_x(self):
        if self.camera_horizontal_fov_deg is None:
            return self.focal
        return self.width / (2*tan(radians(self.camera_horizontal_fov_deg)/2))

    @property
    def focal_y(self):
        if self.camera_vertical_fov_deg is None:
            return self.focal
        return self.height / (2*tan(radians(self.camera_vertical_fov_deg)/2))

    @property
    def max_wheel_speed(self):
        return self.max_wheel_rpm * 2 * 3.141592653589793 * self.wheel_radius / 60
