"""Command line: `ventcrawler <command>`."""

from __future__ import annotations

import argparse
import signal
import socket
import sys
import threading
import time
from pathlib import Path

from . import __version__
from .config import Config
from .crawler import Crawler
from .job import Job


def _address() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))    # sends nothing, just picks the network
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def _serve(bot, host, port, shown):
    from .web import serve
    server, key = serve(bot, host, port)
    loop = threading.Thread(target=bot.run, daemon=True)
    loop.start()
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    print(f"Open this on your phone or computer:\n\n    http://{shown}:{port}/#{key}\n\nPress Ctrl+C to finish.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        bot.running = False
        loop.join(1)
        bot.motor.set(0.0)
        if bot.job.folder and (bot.job.track or bot.job.photos):
            bot.job.folder.mkdir(parents=True, exist_ok=True)
            (bot.job.folder / "report.html").write_text(bot.job.report())
            print(f"\nReport saved to {bot.job.folder / 'report.html'}")


def cmd_demo(a, cfg):
    from .sim import Duct
    duct = Duct(cfg, a.seed, plug=a.plug)

    def live():
        while True:
            duct.step(0.02)
            time.sleep(0.02)
    threading.Thread(target=live, daemon=True).start()
    _serve(Crawler(cfg, duct, duct, duct, Job(title="Simulated duct")), "127.0.0.1", a.port, "localhost")


def cmd_start(a, cfg):
    from .hardware import Meter, Motor, UsbCamera
    print("For a loose test duct only. Don't put it in a real dryer vent: see the README.")
    motor, meter = Motor(), Meter()
    folder = Path(a.folder) / time.strftime("%Y-%m-%d-%H%M%S")
    _serve(Crawler(cfg, motor, meter, UsbCamera(cfg.camera), Job(folder)), "0.0.0.0", a.port, _address())


def cmd_bench(a, cfg):
    """Check the motor, the current sensor and the red button."""
    from .hardware import Meter, Motor
    motor, meter = Motor(), Meter()
    if not meter.power():
        sys.exit("No motor power. Twist the red button to release it, and check both fuses.")
    print("Keep hands, hair and sleeves away. The head turns slowly in 3 seconds…")
    time.sleep(3)
    sign = -1 if cfg.invert else 1
    try:
        for name, level in (("in", 0.4), ("out", -0.4)):
            print(f"Turning the way that drives it {name}")
            top, over, end = 0.0, 0, time.monotonic() + 3
            motor.set(sign * level)
            time.sleep(0.3)
            while time.monotonic() < end:
                now = meter.amps()
                top, over = max(top, now), over + 1 if now > cfg.jam_amps else 0
                if over > 10 or not meter.power():
                    motor.set(0.0)
                    sys.exit("Stopped: the red button was pressed, or the motor is jammed.")
                time.sleep(0.04)
            motor.set(0.0)
            print(f"  up to {top:.2f} A. In the air it should be well under {cfg.jam_amps:.1f} A")
            time.sleep(0.5)
        print("Now press the red button…")
        end = time.monotonic() + 20
        while meter.power():
            if time.monotonic() > end:
                sys.exit("The button wasn't noticed. Don't use the robot until it is.")
            time.sleep(0.05)
        print("Noticed. All good.")
    finally:
        motor.set(0.0)


def main(argv=None):
    p = argparse.ArgumentParser(prog="ventcrawler", description="Brush out a test duct and look inside it.")
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("--config", default="crawler.json", help="settings file (default: crawler.json)")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name, fn, text in (("demo", cmd_demo, "drive a simulated robot in your browser"),
                           ("start", cmd_start, "drive the real robot in a test duct"),
                           ("bench", cmd_bench, "check the motor, the current sensor and the red button")):
        s = sub.add_parser(name, help=text)
        s.set_defaults(fn=fn)
        if name != "bench":
            s.add_argument("--port", type=int, default=8080)
        if name == "start":
            s.add_argument("--folder", default="runs", help="where to save (default: runs)")
        if name == "demo":
            s.add_argument("--seed", type=int, default=1)
            s.add_argument("--plug", type=float, help="put a clump in the way, this many mm in")
    a = p.parse_args(argv)
    try:
        a.fn(a, Config.load(a.config))
    except (RuntimeError, OSError, ValueError) as e:
        sys.exit(f"Error: {e}")


if __name__ == "__main__":
    main()
