"""A pretend test duct with lint in it, to try the software without a robot."""

from __future__ import annotations

import math
import random

import cv2
import numpy as np

from .config import Config


class Duct:
    """Lint is in 10 mm rings: 1 is a light coat. The robot is the motor, the meter and the camera at once."""

    def __init__(self, cfg: Config, seed: int = 1, plug: float | None = None, grip: float = 0.95):
        r = random.Random(seed)
        self.cfg, self.r, self.grip = cfg, r, grip
        n = int(cfg.duct_length / 10) + 30
        humps = [(r.uniform(200, cfg.duct_length), r.uniform(60, 160), r.uniform(0.3, 0.9)) for _ in range(4)]
        self.lint = [0.35 + 0.1 * r.random() + sum(a * math.exp(-((i * 10 - c) / w) ** 2) for c, w, a in humps) for i in range(n)]
        self.plug = plug                       # a clump that it can't push through
        self.clean = 0.0
        self.x, self.level, self.speed, self.current = 0.0, 0.0, 0.0, 0.0
        self.pressed = False                   # the red button
        self.stuck = False
        self.t = 0.0
        self.flecks = [(r.uniform(0, 2 * math.pi), r.uniform(0, cfg.duct_length), r.uniform(0.5, 1.6), r.random()) for _ in range(2600)]

    # What the robot's software uses
    def set(self, level):
        self.level = level

    def amps(self):
        return max(0.0, self.current + self.r.gauss(0, 0.01))

    def power(self):
        return not self.pressed

    def step(self, dt=0.04):
        self.t += dt
        level = 0.0 if self.pressed else self.level
        ahead = self.lint[max(0, min(len(self.lint) - 1, int(self.x / 10)))]
        blocked = self.stuck or (self.plug is not None and level > 0 and self.x >= self.plug)
        speed = 0.0 if blocked else level * self.cfg.free_speed * self.grip
        self.speed += (speed - self.speed) * min(1.0, dt / 0.08)
        self.x = max(0.0, self.x + self.speed * dt)
        load = 1.1 * abs(level) / 0.7 if blocked else (0.16 + 0.12 * ahead) if level else 0.0
        self.current += (min(1.0, load) - self.current) * min(1.0, dt / 0.05)
        if level and abs(self.speed) > 1:
            for i in range(int(self.x / 10), int(self.x / 10) + 3):
                if 0 <= i < len(self.lint):
                    self.lint[i] *= math.exp(-dt * abs(level) * 1.6)

    def coat(self, a, b):
        return sum(self.lint[int(a / 10):int(b / 10)]) / max(1, int(b / 10) - int(a / 10))

    def frame(self) -> bytes:
        return cv2.imencode(".jpg", self.picture(), [cv2.IMWRITE_JPEG_QUALITY, 80])[1].tobytes()

    def picture(self, w=960, h=540):
        """Looking down the duct, lit by the camera's own lights."""
        img = np.zeros((h, w, 3), np.uint8)
        f, cx, cy, eye = 470, w // 2, h // 2, self.x + 25
        for d in list(range(26, 60, 2)) + list(range(60, 1400, 12)):
            z = eye + d
            if z > self.cfg.duct_length:
                shade = (150, 170, 175)
            else:
                k = min(1.0, (110 / d) ** 0.8)
                c = self.lint[min(len(self.lint) - 1, int(z / 10))]
                m = min(1.0, c * 0.7)
                shade = tuple(int(k * ((1 - m) * s + m * q)) for s, q in zip((188, 184, 178), (140, 146, 150)))
            cv2.circle(img, (cx, cy), int(f * 51 / d), shade, -1, cv2.LINE_AA)
            if int(z / 300) != int((z + 12) / 300) and z < self.cfg.duct_length:
                cv2.circle(img, (cx, cy), int(f * 51 / d), tuple(int(v * 0.6) for v in shade), 2, cv2.LINE_AA)
        for a, z, size, keep in sorted(self.flecks, key=lambda q: -q[1]):
            d = z - eye
            if not 26 < d < 900 or self.lint[int(z / 10)] < keep * 0.9:
                continue
            r = f * 49 / d
            k = min(1.0, (110 / d) ** 0.8)
            p = (int(cx + r * math.cos(a)), int(cy + r * math.sin(a)))
            cv2.ellipse(img, p, (max(1, int(f * 4 * size / d)), max(1, int(f * 1.8 * size / d))), math.degrees(a) + 90, 0, 360,
                        tuple(int(k * v) for v in (112, 118, 124)), -1, cv2.LINE_AA)
        if self.plug is not None and self.plug - self.x < 700:
            d = max(26, self.plug + 30 - eye)
            r = int(f * 51 / d)
            cv2.ellipse(img, (cx, cy + r // 3), (r, int(r * 0.7)), 0, 0, 360, (105, 112, 118), -1, cv2.LINE_AA)
        return img
