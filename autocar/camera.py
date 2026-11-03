from math import sin, cos, radians, tan
from typing import Protocol

import cv2
import numpy as np

from .config import Config


class FrameProvider(Protocol):
    def read(self) -> np.ndarray | None: ...
    def close(self) -> None: ...


class CameraGeometry:
    def __init__(self, config=Config()):
        self.config = config
        self.pitch = radians(config.camera_pitch_deg)
        self.fx, self.fy = config.focal_x, config.focal_y
        self.focal = self.fx  # Horizontal size estimates for elevated objects.
        self.horizon_y = config.height/2 - self.fy*tan(self.pitch)
        cp, sp = cos(self.pitch), sin(self.pitch)
        cx, cy, h = config.width/2, config.height/2, config.camera_height
        self.ground_projection = np.array([[cx*cp, self.fx, cx*h*sp],
                                           [cy*cp-self.fy*sp, 0, cy*h*sp+self.fy*h*cp],
                                           [cp, 0, h*sp]])
        yy, xx = np.indices((config.height, config.width), dtype=np.float32)
        down = (yy - config.height / 2) / self.fy
        denominator = sin(self.pitch) + down * cos(self.pitch)
        valid = denominator > 1e-5
        # Divide only ground-facing rays; the horizon may lie outside the image.
        factor = np.divide(config.camera_height, denominator, out=np.zeros_like(denominator), where=valid)
        self.forward = factor * (cos(self.pitch) - down * sin(self.pitch))
        self.right = factor * (xx - config.width / 2) / self.fx
        self.valid = valid & np.isfinite(self.forward) & np.isfinite(self.right) & (self.forward > 0) & (self.forward < 4)

    def project(self, forward, right, height=0):
        depth = forward * cos(self.pitch) + (self.config.camera_height - height) * sin(self.pitch)
        up = forward * sin(self.pitch) + (height - self.config.camera_height) * cos(self.pitch)
        depth = np.maximum(depth, 1e-5)
        return np.column_stack((self.config.width / 2 + self.fx * np.asarray(right) / depth,
                                self.config.height / 2 - self.fy * np.asarray(up) / depth)).astype(np.float32)

    def footprint(self, distance=.9):
        # Truncate the infinite horizon at a useful arena display range.
        bottom = self.config.height - 1
        near = float(self.forward[bottom, self.config.width // 2])
        near_half = abs(float(self.right[bottom, 0]))
        far_depth = distance * cos(self.pitch) + self.config.camera_height * sin(self.pitch)
        far_half = self.config.width / 2 / self.fx * far_depth
        return np.array([(near, -near_half), (distance, -far_half),
                         (distance, far_half), (near, near_half)])


class SyntheticCamera:
    def __init__(self, world, vehicle):
        self.world, self.vehicle = world, vehicle
        self.geometry = CameraGeometry(world.config)
        self.ground_projection = self.geometry.ground_projection

    def read(self):
        g, p, world = self.geometry, self.vehicle.pose, self.world
        ct, st, scale, size = cos(p.theta), sin(p.theta), world.scale, world.config.arena_size
        world_to_local = np.array([[ct/scale, -st/scale, st*size-ct*p.x-st*p.y],
                                   [st/scale, ct/scale, -ct*size-st*p.x+ct*p.y],
                                   [0, 0, 1]])
        frame = cv2.warpPerspective(world.surface, self.ground_projection @ world_to_local,
                                    (world.config.width, world.config.height), flags=cv2.INTER_LINEAR)
        frame[~g.valid] = (28, 24, 20)
        # Elevated objects are projected in 3D; their heights affect screen position.
        for obj in sorted(world.objects, key=lambda o: -(o.x-p.x)**2-(o.y-p.y)**2):
            dx, dy = obj.x-p.x, obj.y-p.y
            forward = dx*cos(p.theta) + dy*sin(p.theta)
            right = dx*sin(p.theta) - dy*cos(p.theta)
            if forward < .035 or obj.state == "absent":
                continue
            center = tuple(np.rint(g.project(forward, right, obj.height)[0]).astype(int))
            base = tuple(np.rint(g.project(forward, right, 0)[0]).astype(int))
            if obj.kind == "lamp":
                cv2.line(frame, base, center, (90, 90, 90), 2)
                radius = max(2, round(g.focal * .012 / forward))
                cv2.circle(frame, center, radius+1, (45, 45, 45), -1)
                cv2.circle(frame, center, radius, (0, 0, 255) if obj.state == "red" else (0, 255, 0), -1)
            elif obj.kind == "barrier":
                # A raised gate rotates upward around its roadside hinge.
                lateral = np.array([-.10, .10])
                points = []
                for i, offset in enumerate(lateral):
                    bx = obj.x - sin(obj.heading)*offset
                    by = obj.y + cos(obj.heading)*offset
                    ddx, ddy = bx-p.x, by-p.y
                    f = ddx*cos(p.theta)+ddy*sin(p.theta)
                    r = ddx*sin(p.theta)-ddy*cos(p.theta)
                    z = obj.height if obj.state == "closed" else obj.height + i*.18
                    if obj.state == "open" and i == 1:
                        points.append(points[0] + np.array([0, -int(g.fy*.18/forward)]))
                    else:
                        points.append(g.project(f, r, z)[0])
                cv2.line(frame, tuple(np.rint(points[0]).astype(int)), tuple(np.rint(points[1]).astype(int)), (0, 160, 255), max(2, round(g.focal*.008/forward)))
            else:
                # Blue toy silhouette: deterministic local contour classifier.
                head_radius = max(2, round(g.focal*.007/forward))
                cv2.circle(frame, center, head_radius, (255, 110, 20), -1)
                torso = tuple(np.rint(g.project(forward, right, obj.height*.35)[0]).astype(int))
                cv2.line(frame, center, torso, (255, 110, 20), max(3, head_radius*2))
                for side in (-1, 1):
                    foot = tuple(np.rint(g.project(forward, right+side*.008, 0)[0]).astype(int))
                    cv2.line(frame, torso, foot, (255, 110, 20), max(2, head_radius))
        return frame

    def close(self):
        pass


class VideoCamera:
    def __init__(self, source, config=Config()):
        self.config = config
        self.capture = cv2.VideoCapture(source)
        if not self.capture.isOpened():
            self.capture.release()
            raise RuntimeError(f"Cannot open camera/video source: {source}")
        self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, config.width)
        self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, config.height)
        self.capture.set(cv2.CAP_PROP_FPS, config.fps)

    def read(self):
        ok, frame = self.capture.read()
        return cv2.resize(frame, (self.config.width, self.config.height)) if ok else None

    def close(self):
        self.capture.release()


class CSICamera:
    def __init__(self, config=Config()):
        from picamera2 import Picamera2
        self.config = config
        self.closed = False
        self.camera = Picamera2()
        try:
            # Picamera2 RGB888 returns BGR arrays, matching OpenCV.
            self.camera.configure(self.camera.create_video_configuration(
                main={"size": (config.width, config.height), "format": "RGB888"},
                controls={"FrameRate": config.fps}))
            self.camera.start()
        except BaseException:
            self.camera.close()
            raise

    def read(self):
        if self.closed:
            raise RuntimeError("CSI camera is closed")
        frame = self.camera.capture_array("main")
        if frame is not None and (frame.shape != (self.config.height, self.config.width, 3) or frame.dtype != np.uint8):
            raise RuntimeError("CSI camera returned an unexpected RGB888 frame layout")
        return frame

    def close(self):
        if not self.closed:
            self.closed = True
            try:
                self.camera.stop()
            finally:
                self.camera.close()
