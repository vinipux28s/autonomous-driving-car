from dataclasses import dataclass
from enum import Enum
from math import isfinite

from .config import Config


class Status(Enum):
    FAILURE = 0
    RUNNING = 1


@dataclass
class Context:
    observation: object
    dt: float
    command: tuple[int, int] = (0, 0)
    active: str = ""


class Node:
    name = "Node"

    def __init__(self, engine):
        self.engine = engine

    def run(self, ctx, command):
        ctx.command, ctx.active = command, self.name
        return Status.RUNNING


class Selector:
    def __init__(self, children):
        self.children = children

    def tick(self, ctx):
        for child in self.children:
            if child.tick(ctx) is not Status.FAILURE:
                return Status.RUNNING
        return Status.FAILURE


class EmergencyStop(Node):
    name = "Emergency stop"

    def tick(self, ctx):
        e, o = self.engine, ctx.observation
        if o.red:
            e.red_latched = True
        elif o.green:
            e.red_latched = False
        if o.pedestrian:
            e.pedestrian_latched = True
            e.pedestrian_clear_ticks = 0
        elif o.pedestrian_clear or o.candidates_checked:
            e.pedestrian_clear_ticks += 1
            if e.pedestrian_clear_ticks >= 3:
                e.pedestrian_latched = False
        else:
            e.pedestrian_clear_ticks = 0
        if e.red_latched or e.pedestrian_latched:
            e.reset_pid()
            return self.run(ctx, (0, 0))
        return Status.FAILURE


class BarrierWait(Node):
    name = "Barrier wait"

    def tick(self, ctx):
        e, o = self.engine, ctx.observation
        if o.barrier_closed:
            e.barrier_latched = True
            e.barrier_clear_ticks = 0
        elif o.barrier_clear or o.candidates_checked:
            e.barrier_clear_ticks += 1
            if e.barrier_clear_ticks >= 3:
                e.barrier_latched = False
        else:
            e.barrier_clear_ticks = 0
        if e.barrier_latched:
            e.reset_pid()
            return self.run(ctx, (0, 0))
        return Status.FAILURE


class MissingLaneHold(Node):
    name = "Missing lane hold"

    def tick(self, ctx):
        e = self.engine
        reliable = (ctx.observation.lane_error is not None
                    and ctx.observation.lane_confidence >= e.config.lane_min_confidence)
        e.reacquire_ticks = e.reacquire_ticks+1 if reliable else 0
        if reliable and (e.missing_time == 0 or e.reacquire_ticks >= 3):
            e.missing_time = 0.0
            return Status.FAILURE
        e.missing_time += ctx.dt
        e.reset_pid()
        if e.last_drive is not None and e.missing_time <= e.config.hold_seconds:
            return self.run(ctx, e.last_drive)
        ctx.active = "Lane lost - stopped"
        ctx.command = (0, 0)
        return Status.RUNNING


class PIDLaneFollower(Node):
    name = "PID lane follower"

    def tick(self, ctx):
        e, c = self.engine, self.engine.config
        error = ctx.observation.lane_error / e.pixels_per_meter
        e.integral = max(-.10, min(.10, e.integral + error*ctx.dt))
        derivative = 0 if e.previous_error is None else (error-e.previous_error)/ctx.dt
        e.filtered_derivative = .8*e.filtered_derivative + .2*derivative
        omega = -(c.kp*error + c.ki*e.integral + c.kd*e.filtered_derivative)
        e.previous_error = error
        command = e.motor_command(c.cruise_speed, omega)
        e.last_drive = command
        return self.run(ctx, command)


class BehaviorEngine:
    def __init__(self, config=Config(), pixels_per_meter=239/.48):
        self.config, self.pixels_per_meter = config, pixels_per_meter
        self.red_latched = self.pedestrian_latched = self.barrier_latched = False
        self.pedestrian_clear_ticks = self.barrier_clear_ticks = 0
        self.last_drive = None
        self.missing_time = 0.0
        self.reacquire_ticks = 0
        self.active = "Waiting for frame"
        self.reset_pid()
        self.root = Selector([EmergencyStop(self), BarrierWait(self), MissingLaneHold(self), PIDLaneFollower(self)])

    def reset_pid(self):
        self.integral = 0.0
        self.previous_error = None
        self.filtered_derivative = 0.0

    def motor_command(self, velocity, omega):
        left = velocity-omega*self.config.wheel_track/2
        right = velocity+omega*self.config.wheel_track/2
        limit = int(255*self.config.motor_max_pwm)
        ceiling = self.config.max_wheel_speed*limit/255
        scale = max(1.0, abs(left)/ceiling, abs(right)/ceiling)
        return tuple(round(v/scale/self.config.max_wheel_speed*255) for v in (left, right))

    def tick(self, observation, dt):
        if not isfinite(dt) or not 0 < dt <= .25:
            raise ValueError("Control timestep must be in (0, 0.25]")
        if observation.lane_error is not None and not isfinite(observation.lane_error):
            raise ValueError("Lane error must be finite")
        if not isfinite(observation.lane_confidence) or not 0 <= observation.lane_confidence <= 1:
            raise ValueError("Lane confidence must lie in [0, 1]")
        ctx = Context(observation, dt)
        self.root.tick(ctx)
        self.active = ctx.active
        return ctx.command
