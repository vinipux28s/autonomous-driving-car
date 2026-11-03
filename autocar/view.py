"""OpenCV diagnostic viewport; colors are canonical BGR runtime tokens."""
from math import cos, sin

import cv2
import numpy as np

PALETTE = {
    "background": (239, 234, 226), "ink": (51, 40, 29),
    "muted": (110, 91, 73), "accent": (171, 96, 32),
    "danger": (54, 50, 192), "panel": (250, 248, 244),
    "rule": (201, 190, 176), "path": (209, 161, 67),
}


class Viewport:
    title = "Autonomous vehicle | local control lab"
    width, height = 1160, 820

    def __init__(self):
        self.actions = []
        self.buttons = []
        self.background = np.empty((self.height, self.width, 3), np.uint8)
        self.background[:] = PALETTE["background"]
        self.arena_source = None
        self.arena_base = None

    @staticmethod
    def text(image, text, x, y, scale=.48, color="ink", thickness=1):
        cv2.putText(image, str(text), (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, PALETTE[color], thickness, cv2.LINE_AA)

    def mouse(self, event, x, y, flags, userdata):
        if event == cv2.EVENT_LBUTTONDOWN:
            for x0, y0, x1, y1, action in self.buttons:
                if x0 <= x <= x1 and y0 <= y <= y1:
                    self.actions.append(action)

    def render(self, runtime, frame, observation, fps=0, paused=False):
        image = self.background.copy()
        self.text(image, "Autonomous vehicle", 24, 36, .85, thickness=2)
        self.text(image, "LOCAL CONTROL LAB  /  DIFFERENTIAL DRIVE", 26, 62, .44, "muted")
        self.text(image, "PAUSED" if paused else "RUNNING", 924, 34, .52, "accent", 2)
        self.text(image, f"{fps:5.1f} fps   |   {runtime.elapsed:6.1f} s", 924, 59, .43, "muted")
        if runtime.world:
            world, vehicle = runtime.world, runtime.vehicle
            if self.arena_source is not world.surface:
                self.arena_source = world.surface
                self.arena_base = cv2.resize(world.surface, (660, 660), interpolation=cv2.INTER_AREA)
                for grid in np.arange(0, 3.01, .5):
                    value = round(grid*220)
                    cv2.line(self.arena_base, (value, 0), (value, 659), (32, 32, 32), 1)
                    cv2.line(self.arena_base, (0, value), (659, value), (32, 32, 32), 1)
            arena = self.arena_base.copy()

            def pixel(xy):
                xy = np.asarray(xy)
                return np.rint(np.column_stack((xy[:, 0], 3-xy[:, 1])) * 220).astype(np.int32)

            if len(runtime.trail) > 1:
                cv2.polylines(arena, [pixel(runtime.trail)], False, PALETTE["path"], 1, cv2.LINE_AA)
            p = vehicle.pose
            fr = runtime.camera.geometry.footprint()
            xy = np.column_stack((p.x+fr[:, 0]*cos(p.theta)+fr[:, 1]*sin(p.theta),
                                  p.y+fr[:, 0]*sin(p.theta)-fr[:, 1]*cos(p.theta)))
            cv2.polylines(arena, [pixel(xy)], True, (120, 81, 42), 1, cv2.LINE_AA)
            for obj in world.objects:
                if obj.state == "absent":
                    continue
                location = tuple(pixel([(obj.x, obj.y)])[0])
                color = PALETTE["danger"] if obj.state == "red" else PALETTE["accent"]
                cv2.circle(arena, location, 8, color, -1, cv2.LINE_AA)
                cv2.putText(arena, obj.kind, (location[0]+12, location[1]-8), cv2.FONT_HERSHEY_SIMPLEX, .38, (220, 220, 220), 1, cv2.LINE_AA)
            body = []
            for forward, lateral in ((.08, .065), (.08, -.065), (-.08, -.065), (-.08, .065)):
                body.append((p.x+forward*cos(p.theta)-lateral*sin(p.theta),
                             p.y+forward*sin(p.theta)+lateral*cos(p.theta)))
            cv2.fillConvexPoly(arena, pixel(body), PALETTE["accent"], cv2.LINE_AA)
            for x, y in vehicle.wheels():
                cv2.circle(arena, tuple(pixel([(x, y)])[0]), 4, (220, 220, 220), -1)
            front = pixel([(p.x, p.y), (p.x+.13*cos(p.theta), p.y+.13*sin(p.theta))])
            cv2.arrowedLine(arena, tuple(front[0]), tuple(front[1]), (255, 255, 255), 2, cv2.LINE_AA)
            image[94:754, 24:684] = arena
            self.text(image, "ARENA   3 x 3 m", 24, 87, .44, "muted")
            self.text(image, "0 m", 27, 775, .4, "muted")
            self.text(image, "3 m", 650, 775, .4, "muted")
        else:
            large = cv2.resize(frame, (660, 495))
            image[130:625, 24:684] = large
            self.text(image, "LIVE CSI" if runtime.mode == "csi" else runtime.mode.upper(), 24, 104, .55)
            self.text(image, "Motor routing: " + ("TB6612FNG" if runtime.hardware else "monitor only"), 24, 662, .6)

        self.text(image, "CAMERA   /   TOP: SIGNALS   BOTTOM: ROAD", 716, 87, .42, "muted")
        camera = cv2.resize(frame, (416, 312), interpolation=cv2.INTER_NEAREST)
        split = round(camera.shape[0]*runtime.config.roi_split)
        cv2.line(camera, (0, split), (415, split), PALETTE["accent"], 1)
        image[94:406, 716:1132] = camera
        self.text(image, "LANE BOUNDARIES   /   BIRD VIEW", 716, 434, .43, "muted")
        bird = cv2.cvtColor(runtime.perception.bird, cv2.COLOR_GRAY2BGR)
        cv2.line(bird, (119, 0), (119, 159), PALETTE["accent"], 1)
        if observation.lane_error is not None:
            center = round(119.5+observation.lane_error)
            cv2.circle(bird, (center, 36), 4, PALETTE["danger"], -1)
        image[446:606, 716:1132] = cv2.resize(bird, (416, 160), interpolation=cv2.INTER_NEAREST)
        for index, child in enumerate(runtime.engine.root.children):
            active = runtime.engine.active == child.name
            text = ("> " if active else "  ") + child.name
            self.text(image, text, 716, 636+index*23, .47, "accent" if active else "muted", 2 if active else 1)
        if "stopped" in runtime.engine.active:
            self.text(image, runtime.engine.active, 716, 728, .48, "danger", 2)
        pwm = runtime.command
        self.text(image, f"PWM L {pwm[0]:+4d}    R {pwm[1]:+4d}", 716, 758, .52, thickness=2)
        error = "missing" if observation.lane_error is None else f"{observation.lane_error:+.1f} px"
        self.text(image, f"Lane {error}  |  checks {runtime.perception.heavy_checks}", 716, 780, .42, "muted")
        labels = [("Space: resume" if paused else "Space: pause", " ", 180),
                  ("R: reset", "r", 130), ("L: light", "l", 128),
                  ("B: barrier", "b", 144), ("P: pedestrian", "p", 168), ("Esc: quit", "q", 132)]
        self.buttons = []
        x = 24
        for label, action, width in labels:
            cv2.rectangle(image, (x, 790), (x+width, 817), PALETTE["panel"], -1)
            self.text(image, label, x+10, 809, .42)
            if runtime.world or action in (" ", "q"):
                self.buttons.append((x, 790, x+width, 817, action))
            x += width+8
        return image
