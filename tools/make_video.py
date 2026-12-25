"""Make the demo video from a simulated run.

    pip install ./software cairocffi     (ffmpeg must be installed too)
    python tools/make_video.py docs/simulation.mp4
"""

import copy
import math
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np

from ventcrawler.config import Config
from ventcrawler.crawler import Crawler
from ventcrawler.job import Job
from ventcrawler.sim import Duct

W, H, FPS = 1280, 720, 30
INK, GRAY, PAPER, ORANGE, RED = (0.12, 0.15, 0.17), (0.4, 0.45, 0.49), (0.957, 0.95, 0.94), (0.85, 0.41, 0.10), (0.76, 0.16, 0.14)


def main(out):
    cfg = Config()
    duct = Duct(cfg, 3, plug=None)
    bot = Crawler(cfg, duct, duct, duct, Job(), clock=lambda: duct.t)
    log = []

    def go(what, seconds, say):
        for i in range(int(seconds / 0.04)):
            if what and i % 3 == 0:
                bot.hold(what)
            bot.step()
            duct.step()
            if i % 10 == 0:
                log.append((duct.x, duct.level, list(duct.lint), duct.current, say, duct.t))
        bot.let_go()
        bot.step()
    go("film", 46, "Looking first")
    go("back", 34, "Backing out")
    for _ in range(4):
        go("sweep", 11, "Sweeping a short stretch")
        go("back", 5, "Backing up a little")
    duct.plug = duct.x + 60
    go("sweep", 5, "Sweeping a short stretch")
    go(None, 5, "Jammed: the motor cut out")
    go("back", 45, "Backing out")

    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    c = cairo.Context(surf)

    def text(x, y, s, size, color=INK, bold=False):
        c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(size)
        c.set_source_rgb(*color)
        c.move_to(x, y)
        c.show_text(s)

    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    eye = copy.copy(duct)
    lead, body, tail = 30, 30 * 30, 90
    far = 1100
    X = lambda mm: 60 + mm / far * 1160
    for f in range(lead + body + tail):
        i = max(0, min(len(log) - 1, round((f - lead) / body * (len(log) - 1))))
        x, level, lint, amps, say, t = log[i]
        c.set_source_rgb(*PAPER)
        c.paint()
        eye.x, eye.lint = x, lint
        eye.plug = duct.plug if t > 145 else None
        if f % 2 == 0 or f == 0:
            img = cv2.resize(eye.picture(), (640, 360), interpolation=cv2.INTER_AREA)
            pic = cairo.ImageSurface.create_for_data(bytearray(cv2.cvtColor(img, cv2.COLOR_BGR2BGRA).tobytes()), cairo.FORMAT_RGB24, 640, 360, 2560)
        c.set_source_surface(pic, 60, 40)
        c.paint()
        L = 740
        text(L, 92, "VentCrawler", 54, bold=True)
        text(L, 132, "A 3D-printed robot that brushes", 24, GRAY)
        text(L, 162, "lint out of a duct", 24, GRAY)
        jam = say.startswith("Jam")
        text(L, 232, say if f >= lead else "Ready", 30, RED if jam else ORANGE, True)
        text(L, 276, f"About {x / 25.4:.0f} in ({x / 10:.0f} cm) in", 22)
        c.set_source_rgb(0.86, 0.87, 0.86)
        c.rectangle(L, 304, 460, 14)
        c.fill()
        c.set_source_rgb(*(RED if amps > 0.6 else ORANGE))
        c.rectangle(L, 304, 460 * min(1, amps / 0.6), 14)
        c.fill()
        text(L, 346, "How hard the motor works. Full means it stops", 18, GRAY)
        text(L, 392, f"{int(t // 60)}:{int(t % 60):02d} of robot time, sped up", 18, GRAY)
        # The duct from the side, cut open
        top, bottom = 470, 590
        c.rectangle(40, top - 6, 1200, 6)
        c.rectangle(40, bottom, 1200, 6)
        c.set_source_rgb(0.62, 0.66, 0.69)
        c.fill()
        for n, q in enumerate(lint[:int(far / 10) + 3]):
            thick = min(26, q * 17)
            for y, s in ((top, 1), (bottom, -1)):
                c.rectangle(X(n * 10), y if s > 0 else y - thick, 1160 / far * 10 + 0.6, thick)
            c.set_source_rgb(0.53, 0.51, 0.49)
            c.fill()
        if eye.plug:
            c.rectangle(X(eye.plug + 35), top, 34, bottom - top)
            c.set_source_rgb(0.45, 0.43, 0.41)
            c.fill()
        mid, r = (top + bottom) / 2, X(x) + 26
        c.set_source_rgb(0.2, 0.22, 0.24)
        c.set_line_width(7)
        c.move_to(20, mid)
        c.line_to(r - 90, mid)
        c.stroke()
        c.rectangle(r - 100, mid - 24, 60, 48)
        c.set_source_rgb(*ORANGE)
        c.fill()
        c.rectangle(r - 40, mid - 34, 14, 68)
        c.set_source_rgb(0.18, 0.23, 0.27)
        c.fill()
        c.rectangle(r - 26, mid - 36, 40, 72)
        c.set_source_rgb(0.9, 0.89, 0.86)
        c.fill()
        c.rectangle(r + 14, mid - 32, 9, 64)
        c.set_source_rgb(*ORANGE)
        c.fill()
        spin = t * 2 * math.pi * 0.6 if level else 0
        for k in range(6):
            a = spin + k * math.pi / 3
            y = 57 * math.sin(a)
            c.rectangle(r - 4, min(mid + 0.6 * y, mid + y), 12, abs(0.4 * y))
            c.set_source_rgb(0.13, 0.14, 0.15)
            c.fill()
        for px in (r - 84, r - 14):
            for s in (-1, 1):
                c.arc(px, mid + s * 48, 11, 0, 7)
                c.set_source_rgb(0.15, 0.19, 0.22)
                c.fill()
        text(60, 652, "SIMULATION of a loose test duct. No robot has been built yet, and this version isn't for real dryer vents.", 20, RED, True)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    print(f"Saved {out}")


if __name__ == "__main__":
    main(sys.argv[1])
