"""Optional Raspberry Pi adapters. Importing the simulator never imports GPIO."""
import threading
import time
from contextlib import ExitStack
from math import isfinite

from .world import validated_pwm


DEFAULT_MOTOR_PINS = {
    "front_left": (5, 6, 12),
    "rear_left": (16, 20, 18),
    "front_right": (21, 26, 13),
    "rear_right": (19, 25, 17),
}
DEFAULT_STANDBY_PIN = 22


def validate_motor_pins(channels, standby):
    if set(channels) != set(DEFAULT_MOTOR_PINS):
        raise ValueError("Four named motor channels are required")
    pins = [standby]
    for name, channel in channels.items():
        if not isinstance(channel, (list, tuple)) or len(channel) != 3:
            raise ValueError(f"{name} requires forward, reverse, and PWM BCM pins")
        pins.extend(channel)
    if any(type(pin) is not int or not 0 <= pin <= 27 for pin in pins) or len(set(pins)) != 13:
        raise ValueError("Motor channels and shared standby require 13 distinct BCM pins in [0, 27]")
    return pins


class TB6612FNG:
    """Two TB6612FNG boards, four independent channels, shared active-high STBY.

    Speeds use [-255, 255]. Each tuple is (forward, reverse, PWM) in BCM numbering.
    PWMOutputDevice supports software PWM on all four specified speed pins.
    """
    def __init__(self, front_left=DEFAULT_MOTOR_PINS["front_left"],
                 rear_left=DEFAULT_MOTOR_PINS["rear_left"],
                 front_right=DEFAULT_MOTOR_PINS["front_right"],
                 rear_right=DEFAULT_MOTOR_PINS["rear_right"],
                 standby=DEFAULT_STANDBY_PIN, timeout=.25, pwm_frequency=1000):
        wiring = dict(zip(DEFAULT_MOTOR_PINS, (front_left, rear_left, front_right, rear_right)))
        validate_motor_pins(wiring, standby)
        if not isfinite(timeout) or timeout <= 0 or not isfinite(pwm_frequency) or pwm_frequency <= 0:
            raise ValueError("Watchdog timeout and PWM frequency must be finite and positive")
        from gpiozero import DigitalOutputDevice, PWMOutputDevice
        self.devices = []
        self.resources = ExitStack()
        self.resources_closed = False
        self.lock = threading.Lock()
        self.closed = threading.Event()
        self.wake = threading.Event()
        self.timeout, self.updated = timeout, time.monotonic()
        try:
            self.standby = DigitalOutputDevice(standby, initial_value=False)
            self.devices.append(self.standby)
            self.resources.callback(self.standby.close)
            self.channels = {}
            for name, (forward, backward, pwm) in wiring.items():
                channel = []
                for pin, factory in ((forward, DigitalOutputDevice), (backward, DigitalOutputDevice), (pwm, PWMOutputDevice)):
                    options = {"frequency": pwm_frequency} if factory is PWMOutputDevice else {}
                    device = factory(pin, initial_value=0, **options)
                    self.devices.append(device)
                    self.resources.callback(device.close)
                    channel.append(device)
                self.channels[name] = tuple(channel)
                setattr(self, name, self.channels[name])
            self.thread = threading.Thread(target=self._watchdog, name="motor-watchdog", daemon=True)
            self.thread.start()
        except BaseException:
            self.resources.close()
            raise

    def _stop(self):
        self.standby.off()
        for forward, backward, pwm in self.channels.values():
            pwm.value = 0
            forward.off()
            backward.off()

    def _watchdog(self):
        while not self.closed.is_set():
            with self.lock:
                remaining = self.timeout-(time.monotonic()-self.updated)
                if remaining <= 0:
                    self._stop()
                    remaining = self.timeout
            self.wake.wait(remaining)
            self.wake.clear()

    def drive(self, left, right):
        self.drive_4wd(left, left, right, right)

    def drive_4wd(self, fl, rl, fr, rr):
        with self.lock:
            if self.closed.is_set():
                raise RuntimeError("Motor driver is closed")
            try:
                values = (*validated_pwm(fl, rl), *validated_pwm(fr, rr))
                self.standby.off()
                for value, (forward, backward, pwm) in zip(values, self.channels.values()):
                    pwm.value = 0
                    forward.value = value > 0
                    backward.value = value < 0
                    pwm.value = abs(value)/255
                self.updated = time.monotonic()
                if any(values):
                    self.standby.on()
                self.wake.set()
            except BaseException:
                self._stop()
                raise

    def close(self):
        # Stop under the same lock as drive(), then wake and join the watchdog.
        # Repeated/concurrent closes must never touch already released pins.
        try:
            with self.lock:
                if self.resources_closed:
                    return
                self.closed.set()
                self.wake.set()
                self._stop()
        finally:
            self.thread.join()
            with self.lock:
                if not self.resources_closed:
                    self.resources_closed = True
                    self.resources.close()


class Ultrasonic:
    def __init__(self, echo=24, trigger=23):
        from gpiozero import DistanceSensor
        self.sensor = DistanceSensor(echo=echo, trigger=trigger, max_distance=2, queue_len=3)

    def read(self):
        # gpiozero's distance property is in meters; no echo is treated as unknown.
        distance = self.sensor.distance
        return distance if 0 < distance < self.sensor.max_distance else None

    def close(self):
        self.sensor.close()
