"""Optional Pi 5 GPIO adapters; importing the simulator never imports GPIO."""
import threading
import time
from contextlib import ExitStack
from math import copysign

from .config import Config
from .world import validated_pwm


DEFAULT_MOTOR_PINS = {"left": (5, 6, 12), "right": (21, 26, 13)}
DEFAULT_STANDBY_PIN = 22


def validate_motor_pins(channels, standby):
    if set(channels) != set(DEFAULT_MOTOR_PINS):
        raise ValueError("Two named motor channels (left and right) are required")
    pins = [standby]
    for name, channel in channels.items():
        if not isinstance(channel, (list, tuple)) or len(channel) != 3:
            raise ValueError(f"{name} requires forward, reverse, and PWM BCM pins")
        pins.extend(channel)
    if any(type(pin) is not int or not 0 <= pin <= 27 for pin in pins) or len(set(pins)) != 7:
        raise ValueError("Motor channels and standby require seven distinct BCM pins in [0, 27]")
    return pins


class MotorRamp:
    """Time-based two-channel slew and reversal guard, independent of GPIO."""
    def __init__(self, config, now):
        self.config = config
        self.updated = now
        self.values = [0.0, 0.0]
        self.direction = [0, 0]
        self.zero_since = [now, now]

    def stop(self, now):
        for i, value in enumerate(self.values):
            if value:
                self.zero_since[i] = now
        self.values[:] = [0.0, 0.0]
        self.updated = now
        # Preserve the last powered direction: stop() must not bypass reversal delay.

    def advance(self, targets, now):
        # A delayed worker must not jump straight to full duty when it resumes.
        dt = min(.02, max(0.0, now-self.updated))
        self.updated = now
        c = self.config
        for i, target in enumerate(targets):
            target = max(-c.motor_max_pwm, min(c.motor_max_pwm, target))
            value = self.values[i]
            sign = (target > 0)-(target < 0)
            reversing = sign and self.direction[i] and sign != self.direction[i]
            if reversing:
                if value:
                    target = 0.0
                elif now-self.zero_since[i] < c.motor_reverse_pause_s:
                    continue
            duration = c.motor_deceleration_s if abs(target) < abs(value) else c.motor_acceleration_s
            change = c.motor_max_pwm*dt/duration
            value += max(-change, min(change, target-value))
            if abs(value) < 1e-12:
                value = 0.0
            if value:
                self.direction[i] = int(copysign(1, value))
            elif self.values[i]:
                self.zero_since[i] = now
            self.values[i] = value
        return tuple(self.values)


class TB6612FNG:
    """One driver: A=two parallel left motors, B=two parallel right motors.

    drive() accepts signed [-255, 255] targets. A worker ramps capped duty at
    100 Hz without blocking camera processing; stop() immediately coasts.
    """
    def __init__(self, left=DEFAULT_MOTOR_PINS["left"], right=DEFAULT_MOTOR_PINS["right"],
                 standby=DEFAULT_STANDBY_PIN, config=None):
        self.config = config or Config()
        wiring = {"left": left, "right": right}
        validate_motor_pins(wiring, standby)
        from gpiozero import DigitalOutputDevice, PWMOutputDevice
        from gpiozero.pins.lgpio import LGPIOFactory
        self.resources = ExitStack()
        self.resources_closed = False
        self.lock = threading.Lock()
        self.closed = threading.Event()
        self.wake = threading.Event()
        self.failure = None
        self.targets = (0.0, 0.0)
        self.devices = []
        self.channels = {}
        self.updated = time.monotonic()
        self.ramp = MotorRamp(self.config, self.updated)
        try:
            options = {} if self.config.gpio_chip is None else {"chip": self.config.gpio_chip}
            self.pin_factory = LGPIOFactory(**options)
            self.resources.callback(self.pin_factory.close)
            self.standby = DigitalOutputDevice(standby, initial_value=False, pin_factory=self.pin_factory)
            self.devices.append(self.standby)
            self.resources.callback(self.standby.close)
            for name, (forward, backward, pwm) in wiring.items():
                channel = []
                for pin, factory in ((forward, DigitalOutputDevice), (backward, DigitalOutputDevice), (pwm, PWMOutputDevice)):
                    options = {"frequency": self.config.motor_pwm_frequency} if factory is PWMOutputDevice else {}
                    device = factory(pin, initial_value=0, pin_factory=self.pin_factory, **options)
                    self.devices.append(device)
                    self.resources.callback(device.close)
                    channel.append(device)
                self.channels[name] = tuple(channel)
            self.thread = threading.Thread(target=self._run, name="motor-ramp-watchdog", daemon=True)
            self.thread.start()
        except BaseException:
            self.resources.close()
            raise

    @property
    def applied_duty(self):
        with self.lock:
            return tuple(self.ramp.values)

    def _stop(self, now):
        self.standby.off()
        for forward, backward, pwm in self.channels.values():
            pwm.value = 0
            forward.off()
            backward.off()
        self.targets = (0.0, 0.0)
        self.ramp.stop(now)

    def _write(self, values):
        if not any(values):
            self.standby.off()
        for value, (forward, backward, pwm) in zip(values, self.channels.values()):
            direction = (value > 0, value < 0)
            if (bool(forward.value), bool(backward.value)) != direction:
                pwm.value = 0
                forward.value, backward.value = direction
            # With STBY high, a stopped channel needs IN1=IN2=LOW and PWM=HIGH
            # to coast. PWM=LOW selects short brake (Toshiba truth table).
            pwm.value = abs(value) if value else float(any(values))
        if any(values):
            self.standby.on()

    def _tick(self, now):
        if now-self.updated >= self.config.motor_watchdog_s:
            self._stop(now)
        else:
            self._write(self.ramp.advance(self.targets, now))

    def _run(self):
        while not self.closed.is_set():
            with self.lock:
                if self.closed.is_set():
                    return
                try:
                    self._tick(time.monotonic())
                except BaseException as exc:
                    self.failure = exc
                    try:
                        self._stop(time.monotonic())
                    finally:
                        self.closed.set()
                    return
            self.wake.wait(.01)
            self.wake.clear()

    def drive(self, left, right):
        with self.lock:
            if self.failure is not None:
                raise RuntimeError("Motor GPIO worker failed") from self.failure
            if self.closed.is_set():
                raise RuntimeError("Motor driver is closed")
            try:
                values = validated_pwm(left, right)
                limit = self.config.motor_max_pwm
                now = time.monotonic()
                if now-self.updated >= self.config.motor_watchdog_s:
                    self._stop(now)
                self.targets = tuple(max(-limit, min(limit, v/255)) for v in values)
                self.updated = now
                self.wake.set()
            except BaseException:
                self._stop(time.monotonic())
                raise

    def stop(self):
        """Immediate coast for pause, hazards, EOF and cancellation; no ramp."""
        with self.lock:
            if self.failure is not None:
                raise RuntimeError("Motor GPIO worker failed") from self.failure
            if self.closed.is_set():
                raise RuntimeError("Motor driver is closed")
            now = time.monotonic()
            self._stop(now)
            self.updated = now
            self.wake.set()

    def close(self):
        try:
            with self.lock:
                if self.resources_closed:
                    return
                self.closed.set()
                self.wake.set()
                self._stop(time.monotonic())
        finally:
            self.thread.join()
            with self.lock:
                if not self.resources_closed:
                    self.resources_closed = True
                    self.resources.close()


class Ultrasonic:
    def __init__(self, echo=24, trigger=23, gpio_chip=None):
        from gpiozero import DistanceSensor
        from gpiozero.pins.lgpio import LGPIOFactory
        self.resources = ExitStack()
        try:
            factory = LGPIOFactory(**({} if gpio_chip is None else {"chip": gpio_chip}))
            self.resources.callback(factory.close)
            self.sensor = DistanceSensor(echo=echo, trigger=trigger, max_distance=2,
                                         queue_len=3, pin_factory=factory)
            self.resources.callback(self.sensor.close)
        except BaseException:
            self.resources.close()
            raise

    def read(self):
        distance = self.sensor.distance
        return distance if 0 < distance < self.sensor.max_distance else None

    def close(self):
        self.resources.close()
