from dataclasses import dataclass
import cv2
import numpy as np

from .camera import CameraGeometry
from .config import Config


@dataclass
class Observation:
    lane_error: float | None = None  # pixels: lane center - bird-view center
    red: bool = False
    green: bool = False
    pedestrian: bool = False
    barrier_closed: bool = False
    pedestrian_clear: bool = False
    barrier_clear: bool = False
    candidates_checked: bool = False
    lane_confidence: float = 0.0


class Perception:
    """No simulator state enters this class: BGR pixels and range only."""
    bird_width, bird_height = 240, 160
    lateral_span = .48
    near, far = .07, .185

    def __init__(self, config=Config(), pedestrian_template=None):
        self.config = config
        self.split = round(config.height * config.roi_split)
        self.geometry = CameraGeometry(config)
        source = self.geometry.project(np.array([self.far, self.far, self.near, self.near]),
                                       np.array([-.24, .24, -.24, .24]))
        target = np.float32([[0, 0], [self.bird_width-1, 0],
                             [0, self.bird_height-1], [self.bird_width-1, self.bird_height-1]])
        self.homography = cv2.getPerspectiveTransform(source, target)
        self.bird = np.zeros((self.bird_height, self.bird_width), np.uint8)
        self.edges = np.zeros((config.height, config.width), np.uint8)
        self.heavy_checks = 0
        self.template = None
        if pedestrian_template:
            self.template = cv2.imread(str(pedestrian_template), cv2.IMREAD_GRAYSCALE)
            if self.template is None:
                raise ValueError("Cannot read pedestrian template")
            if min(self.template.shape) < 4 or float(self.template.std()) < 5:
                raise ValueError("Pedestrian template must contain a nonconstant target at least 4 x 4 pixels")

    @property
    def pixels_per_meter(self):
        return (self.bird_width-1) / self.lateral_span

    @staticmethod
    def _mask(hsv, low, high):
        return cv2.inRange(hsv, np.array(low, np.uint8), np.array(high, np.uint8))

    @staticmethod
    def _components(mask, min_area, aspect=None):
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if cv2.contourArea(contour) >= min_area and (aspect is None or aspect(w, h)):
                return True
        return False

    def process(self, frame, distance=None):
        c = self.config
        if frame is None or frame.shape != (c.height, c.width, 3) or frame.dtype != np.uint8:
            raise ValueError("Expected a configured-size uint8 BGR frame")
        if distance is not None and (np.isnan(distance) or distance < 0):
            raise ValueError("Distance must be nonnegative meters, infinity, or None")
        hsv = cv2.cvtColor(frame[:self.split], cv2.COLOR_BGR2HSV)
        red_mask = self._mask(hsv, (0, 120, 110), (10, 255, 255)) | self._mask(hsv, (170, 120, 110), (179, 255, 255))
        green_mask = self._mask(hsv, (38, 100, 90), (90, 255, 255))
        # Cheap color checks run every tick, including red at any distance.
        obs = Observation(red=cv2.countNonZero(red_mask) >= 8,
                          green=cv2.countNonZero(green_mask) >= 8)
        orange = self._mask(hsv, (10, 100, 90), (30, 255, 255))
        blue = self._mask(hsv, (95, 90, 80), (125, 255, 255))
        # Cheap absence/open-gate evidence permits recovery when range becomes clear.
        # It does not run template/contour classification outside the proximity gate.
        obs.pedestrian_clear = cv2.countNonZero(blue) < 3
        orange_points = cv2.findNonZero(orange)
        if orange_points is None:
            obs.barrier_clear = True
        else:
            _, _, ow, oh = cv2.boundingRect(orange_points)
            obs.barrier_clear = oh > ow*2
        # Unknown range conservatively enables checks. An explicit infinity is clear.
        obs.candidates_checked = distance is None or distance < c.proximity_threshold
        if obs.candidates_checked:
            self.heavy_checks += 1
            obs.barrier_closed = self._components(orange, 12, lambda w, h: w > h * 2)
            obs.pedestrian = self._components(blue, 8, lambda w, h: h > w * 1.05)
            if self.template is not None:
                gray_top = cv2.cvtColor(frame[:self.split], cv2.COLOR_BGR2GRAY)
                th, tw = self.template.shape
                if th <= gray_top.shape[0] and tw <= gray_top.shape[1]:
                    score = cv2.matchTemplate(gray_top, self.template, cv2.TM_CCOEFF_NORMED)
                    obs.pedestrian |= float(score.max()) > .80

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        self.edges = cv2.Canny(gray, 60, 160)
        self.edges[:self.split] = 0
        white = cv2.inRange(frame, (165, 165, 165), (255, 255, 255))
        white[:self.split] = 0
        # Canny seeds the boundary extraction; dilation fills the 2 cm line interior.
        supported = cv2.dilate(self.edges, np.ones((3, 3), np.uint8)) & white
        road = cv2.bitwise_or(supported, cv2.erode(white, np.ones((2, 2), np.uint8)))
        self.bird = cv2.warpPerspective(road, self.homography, (self.bird_width, self.bird_height), flags=cv2.INTER_NEAREST)
        centers, forwards = [], []
        expected = (c.lane_width + c.line_width) * self.pixels_per_meter
        for row in range(8, self.bird_height-8, 6):
            changes = np.diff(np.pad((self.bird[row] > 0).astype(np.int8), (1, 1)))
            starts, ends = np.flatnonzero(changes == 1), np.flatnonzero(changes == -1)
            # Wide transverse crosswalk bars are not lane boundaries.
            peaks = [(a+b-1)/2 for a, b in zip(starts, ends) if 1 <= b-a <= 24]
            pairs = [(a, b) for a in peaks for b in peaks if .70*expected < b-a < 1.30*expected]
            if pairs:
                a, b = min(pairs, key=lambda pair: abs((pair[0]+pair[1])/2-self.bird_width/2))
                centers.append((a+b)/2)
                forwards.append(self.far-row/(self.bird_height-1)*(self.far-self.near))
        # A small remnant at a gap edge cannot support a lookahead prediction.
        # Quadratic extrapolation from those rows amplifies pixel noise into turns.
        enough_support = (len(centers) >= 5 and max(forwards)-min(forwards) >= .035
                          and min(forwards)-.005 <= c.lookahead <= max(forwards)+.005)
        if enough_support:
            coefficients = np.polyfit(forwards, centers, 2)
            predicted = np.polyval(coefficients, forwards)
            residual = float(np.sqrt(np.mean((predicted-centers)**2)))
            if residual < 6:
                obs.lane_confidence = min(1.0, len(centers)/18) / (1 + residual/4)
                if obs.lane_confidence >= c.lane_min_confidence:
                    obs.lane_error = float(np.polyval(coefficients, c.lookahead) - (self.bird_width-1)/2)
        return obs
