"""3S/Pi 5 regression tests; GPIO doubles do not certify real timing/current."""
from contextlib import contextmanager
from dataclasses import replace
import json
from pathlib import Path
import tempfile
import threading
import time
import types
import unittest
from unittest.mock import patch

from autocar.app import load_settings
from autocar.config import Config
from autocar.hardware import MotorRamp, TB6612FNG


@contextmanager
def gpio_doubles(fail_pin=None):
    devices = []
    factories = []

    class Factory:
        def __init__(self, **options):
            self.options, self.closed = options, False
            factories.append(self)

        def close(self):
            assert all(d.closed for d in devices if d.factory is self)
            self.closed = True

    class Pin:
        def __init__(self, pin, initial_value=0, frequency=None, pin_factory=None):
            if pin == fail_pin:
                raise OSError("PWM allocation failed")
            self.pin, self.frequency, self.factory = pin, frequency, pin_factory
            self.closed, self._value = False, initial_value
            self.history = [initial_value]
            devices.append(self)

        @property
        def value(self):
            return self._value

        @value.setter
        def value(self, value):
            if self.closed or self.factory.closed:
                raise RuntimeError("Access to a closed GPIO pin")
            self._value = value
            self.history.append(value)

        def on(self):
            self.value = 1

        def off(self):
            self.value = 0

        def close(self):
            self.closed = True

    modules = {"gpiozero": types.SimpleNamespace(DigitalOutputDevice=Pin, PWMOutputDevice=Pin),
               "gpiozero.pins": types.ModuleType("gpiozero.pins"),
               "gpiozero.pins.lgpio": types.SimpleNamespace(LGPIOFactory=Factory)}
    with patch.dict("sys.modules", modules):
        yield devices, factories


def wait_until(predicate, timeout=.6):
    deadline = time.monotonic()+timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        threading.Event().wait(.002)
    return False


class RampTests(unittest.TestCase):
    def test_startup_cap_and_deceleration(self):
        ramp = MotorRamp(Config(), 0)
        for tick in range(1, 21):
            left, right = ramp.advance((1, -1), tick*.01)
            self.assertAlmostEqual(left, min(.5, tick*.025))
            self.assertAlmostEqual(right, -left)
            self.assertLessEqual(abs(left), .5)
        for tick in range(1, 40):
            left, right = ramp.advance((0, 0), .2+tick*.01)
            if tick < 37:
                self.assertGreater(left, 0)
            self.assertAlmostEqual(right, -left)
        self.assertEqual(ramp.values, [0, 0])

    def test_reverse_requires_ramp_down_and_neutral_wait(self):
        ramp = MotorRamp(Config(), 0)
        for tick in range(1, 21):
            ramp.advance((.5, .5), tick*.01)
        for tick in range(1, 39):
            value = ramp.advance((-.5, .5), .2+tick*.01)
            self.assertGreaterEqual(value[0], 0)
            self.assertEqual(value[1], .5)
        zero_at = ramp.zero_since[0]
        for tick in range(1, 25):
            self.assertEqual(ramp.advance((-.5, .5), zero_at+tick*.01)[0], 0)
        self.assertLess(ramp.advance((-.5, .5), zero_at+.26)[0], 0)

    def test_immediate_stop_cannot_bypass_reversal_guard(self):
        ramp = MotorRamp(Config(), 0)
        ramp.advance((.5, .5), .01)
        ramp.stop(.02)
        ramp.stop(.03)  # Repeated hazard stops must not reset the neutral timer.
        self.assertEqual(ramp.values, [0, 0])
        self.assertEqual(ramp.advance((-.5, -.5), .26), (0, 0))
        self.assertLess(ramp.advance((-.5, -.5), .28)[0], 0)

    def test_worker_delay_cannot_jump_to_full_power(self):
        ramp = MotorRamp(Config(), 0)
        for value in ramp.advance((.5, .5), 10):
            self.assertAlmostEqual(value, .05)


class GPIOTests(unittest.TestCase):
    @contextmanager
    def driver(self, config=None):
        with gpio_doubles() as doubles, patch("autocar.hardware.threading.Thread"), \
                patch("autocar.hardware.time.monotonic", return_value=0):
            driver = TB6612FNG(config=config)
            try:
                yield driver, doubles
            finally:
                driver.close()

    def tick(self, driver, now):
        driver.updated = now
        with driver.lock:
            driver._tick(now)

    def test_one_driver_map_factory_cap_and_coasting_side(self):
        with self.driver(Config(gpio_chip=0)) as (driver, (devices, factories)):
            self.assertEqual({name: tuple(p.pin for p in pins) for name, pins in driver.channels.items()},
                             {"left": (5, 6, 12), "right": (21, 26, 13)})
            self.assertEqual(driver.standby.pin, 22)
            self.assertEqual(len(devices), 7)
            self.assertEqual(factories[0].options, {"chip": 0})
            self.assertTrue(all(pin.factory is factories[0] for pin in devices))
            driver.drive(255, -255)  # Direct callers cannot bypass the cap.
            for tick in range(1, 21):
                self.tick(driver, tick*.01)
            self.assertEqual(driver.applied_duty, (.5, -.5))
            for channel in driver.channels.values():
                self.assertEqual(channel[2].frequency, 10000)
                self.assertEqual(channel[2].value, .5)
            self.assertEqual(tuple(pin.value for pin in driver.channels['right'][:2]), (False, True))
            driver.stop()
            self.assertTrue(all(pin.value == 0 for pin in devices))
            driver.drive(255, 0)
            self.tick(driver, .21)
            self.assertEqual(driver.standby.value, 1)
            right = driver.channels['right']
            self.assertEqual(tuple(pin.value for pin in right), (False, False, 1))
            self.assertEqual(driver.applied_duty[1], 0)  # PWM high is coast, not motor power.
            driver.close()
            self.assertTrue(all(pin.closed for pin in devices))
            self.assertTrue(factories[0].closed)
            driver.close()
            with self.assertRaises(RuntimeError):
                driver.drive(1, 1)

    def test_watchdog_invalid_commands_and_late_refresh_stop(self):
        with self.driver() as (driver, (devices, _)):
            driver.drive(255, 255)
            self.tick(driver, .01)
            self.assertGreater(driver.applied_duty[0], 0)
            with self.assertRaises(ValueError):
                driver.drive(float('nan'), 0)
            self.assertTrue(all(pin.value == 0 for pin in devices))
            driver.drive(255, 255)
            self.tick(driver, .02)
            driver._tick(.30)
            self.assertTrue(all(pin.value == 0 for pin in devices))
            driver.drive(255, 255)
            self.tick(driver, .31)
            with patch('autocar.hardware.time.monotonic', return_value=1):
                driver.drive(255, 255)
            self.assertEqual(driver.applied_duty, (0, 0))
            self.assertEqual(driver.standby.value, 0)

    def test_allocation_failure_closes_devices_before_factory(self):
        with gpio_doubles(fail_pin=13) as (devices, factories):
            with self.assertRaises(OSError):
                TB6612FNG()
            self.assertTrue(devices)
            self.assertTrue(all(pin.closed for pin in devices))
            self.assertTrue(factories[0].closed)

    def test_real_worker_watchdog_and_concurrent_close(self):
        with gpio_doubles() as (devices, factories):
            driver = TB6612FNG(config=Config(motor_watchdog_s=.08))
            try:
                driver.drive(255, 255)
                self.assertTrue(wait_until(lambda: driver.standby.value == 1))
                self.assertTrue(wait_until(lambda: driver.standby.value == 0))
                self.assertEqual(driver.applied_duty, (0, 0))
                driver.drive(100, 100)
                ready = threading.Barrier(4)
                errors = []

                def update():
                    ready.wait()
                    for _ in range(100):
                        try:
                            driver.drive(100, -100)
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
                self.assertFalse(driver.thread.is_alive())
                self.assertTrue(all(pin.closed for pin in devices))
                self.assertTrue(all(pin.value == 0 for pin in devices))
                self.assertTrue(factories[0].closed)
            finally:
                driver.close()

    def test_worker_fault_propagates_and_disables_output(self):
        with gpio_doubles():
            driver = TB6612FNG()
            try:
                with driver.lock:
                    driver._write = lambda values: (_ for _ in ()).throw(OSError('GPIO disconnected'))
                    driver.targets = (.5, .5)
                driver.wake.set()
                self.assertTrue(wait_until(lambda: driver.failure is not None))
                self.assertEqual(driver.standby.value, 0)
                with self.assertRaisesRegex(RuntimeError, 'worker failed'):
                    driver.drive(1, 1)
            finally:
                driver.close()


class SettingsTests(unittest.TestCase):
    def test_invalid_limits_and_legacy_wiring_fail_before_gpio(self):
        for change in ({'motor_max_pwm': .51}, {'motor_max_pwm': 0}, {'motor_max_pwm': .001},
                       {'motor_pwm_frequency': 15000}, {'motor_pwm_frequency': float('nan')},
                       {'motor_acceleration_s': 0}, {'motor_reverse_pause_s': -1},
                       {'motor_watchdog_s': 0}, {'gpio_chip': True}, {'ultrasonic_enabled': 1}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                replace(Config(), **change)
        config, pins = load_settings('config.example.json')
        self.assertEqual(pins['left'], [5, 6, 12])
        self.assertEqual(config.wheel_radius, .0215)
        self.assertEqual(config.motor_max_pwm, .5)
        self.assertFalse(config.ultrasonic_enabled)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'config.json'
            for data in ({'pins': {'front_left': [5, 6, 12]}},
                         {'pins': {'left': [5, 6, 13]}}, {'pins': {'echo': 5}}):
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    load_settings(path)


if __name__ == '__main__':
    unittest.main()
