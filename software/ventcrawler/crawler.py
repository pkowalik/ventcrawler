"""Everything the robot does: move while a button is held, and stop when it should."""

from __future__ import annotations

import threading
import time

from .config import Config

FILM, SWEEP, BACK = "film", "sweep", "back"


class Crawler:
    """motor.set(-1 to 1), meter.amps() and meter.power() come from hardware.py or sim.py."""

    def __init__(self, cfg: Config, motor, meter, camera, job, clock=time.monotonic):
        self.cfg, self.motor, self.meter, self.camera, self.job, self.clock = cfg, motor, meter, camera, job, clock
        self.lock = threading.RLock()
        self.want, self.heard = None, -1e9
        self.level = 0.0                       # power now, -1 to 1
        self.amps, self.power = 0.0, True
        self.place = 0.0                       # mm into the duct. Worked out, not measured
        self.swept_to = 0.0                    # where the last stretch of sweeping began
        self.must_back = False
        self.over, self.jams, self.back_from = 0.0, 0, None
        self.held_off = False                  # after a stop, wait for the button to be let go
        self.message = "Hold a button to move"
        self.bad = False
        self._last, self._logged = clock(), -1e9
        self.running = True

    # What the phone can ask for

    def hold(self, what: str) -> None:
        """Has to be repeated while the button is held, or it stops."""
        if what not in (FILM, SWEEP, BACK):
            raise ValueError("Unknown button")
        with self.lock:
            now = self.clock()
            quiet = now - self.heard > self.cfg.link_timeout
            if self.held_off and not quiet:
                self.heard = now               # the same press goes on, so it stays stopped
                return
            self.held_off = False
            if self.level == 0 and (quiet or what != self.want):
                self.over = 0.0
            self.want, self.heard = what, now

    def let_go(self) -> None:
        with self.lock:
            self.want, self.heard, self.held_off = None, -1e9, False
            self._off()

    def at(self, mm: float) -> None:
        """You read a mark on the tether, so it knows better where it is."""
        with self.lock:
            if not 0 <= mm <= self.cfg.duct_length:
                raise ValueError("That's outside the test duct")
            self.place = mm
            self.swept_to = min(self.swept_to, mm)

    def photo(self, note: str = "") -> dict:
        shot = self.camera.frame()
        with self.lock:
            return self.job.add_photo(shot, self.place, note)

    def pulled_out(self) -> None:
        with self.lock:
            self.jams, self.place, self.swept_to, self.must_back = 0, 0.0, 0.0, False
            self._say("Hold a button to move")

    # The loop, about 25 times a second

    def _off(self):
        self.level = 0.0
        self.motor.set(0.0)

    def _say(self, message, bad=False):
        self.message, self.bad = message, bad

    def _halt(self, message):
        """Stop, and don't go on until the button is let go and pressed again."""
        self._off()
        self.held_off, self.want = True, None
        self._say(message, True)

    def step(self) -> None:
        with self.lock:
            now = self.clock()
            dt, self._last = min(0.2, max(0.0, now - self._last)), now
            try:
                self.amps, power = self.meter.amps(), self.meter.power()
            except OSError:
                return self._halt("The current sensor doesn't answer. Check its wires")
            if not power:
                self.power = False
                return self._halt("The red button is pressed")
            if not self.power:
                self.power = True
                self._say("The red button was released. Hold a button to move")
            if self.level:
                self.place = max(0.0, self.place + self.level * self.cfg.free_speed * dt)
                self.over = self.over + dt if self.amps > self.cfg.jam_amps else max(0.0, self.over - 2 * dt)
                if self.over >= self.cfg.jam_time:
                    self.over = 0.0
                    self.jams += 1
                    self.job.log(self.place, self.amps, self.want or "", True)
                    if self.jams >= self.cfg.jams_allowed:
                        return self._halt("Stuck again. Press the red button, unplug it, and pull it out gently by the ring")
                    return self._halt("Jammed, so it stopped. Let go, then try the other way")
            if self.jams >= self.cfg.jams_allowed or now - self.heard > self.cfg.link_timeout or not self.want:
                if self.level:
                    self._off()
                return None
            goal = {FILM: self.cfg.film_speed, SWEEP: self.cfg.sweep_speed, BACK: -self.cfg.back_speed}[self.want]
            if goal > 0 and self.place >= self.cfg.duct_length:
                return self._halt("That's as far as the test duct goes. Back it out")
            if self.want == SWEEP:
                if self.must_back:
                    return self._halt("Back up a little first, and check the brush for lint")
                if self.place - self.swept_to >= self.cfg.sweep_step:
                    self.must_back = True
                    return self._halt("Good stretch. Now back up a little, to pull the lint out")
            if goal < 0:
                if self.place <= 0:
                    return self._halt("It should be at the start of the duct now")
                self.swept_to = min(self.swept_to, self.place)
                if self.must_back and self.level < 0:
                    self.back_from = self.back_from or self.place
                    if self.back_from - self.place >= self.cfg.back_step:
                        self.must_back, self.back_from, self.swept_to = False, None, self.place
            goal /= self.cfg.free_speed
            step = dt / self.cfg.ramp
            if self.level * goal < 0:
                self.level = 0.0               # through a stop when it changes direction
            else:
                self.level += max(-step, min(step, goal - self.level))
            self.motor.set(-self.level if self.cfg.invert else self.level)
            self._say({FILM: "Looking", SWEEP: "Sweeping", BACK: "Backing out"}[self.want])
            if now - self._logged > 0.25:
                self._logged = now
                self.job.log(self.place, self.amps, self.want, False)
            return None

    def state(self) -> dict:
        with self.lock:
            return {"message": self.message, "bad": self.bad, "mm": round(self.place), "amps": round(self.amps, 2),
                    "limit": self.cfg.jam_amps, "moving": self.level != 0, "jams": self.jams,
                    "out": self.jams >= self.cfg.jams_allowed, "photos": len(self.job.photos), "duct": self.cfg.duct_length}

    def run(self, hz: float = 25.0) -> None:
        try:
            while self.running:
                t = time.monotonic()
                self.step()
                time.sleep(max(0.0, 1 / hz - (time.monotonic() - t)))
        finally:
            self.motor.set(0.0)
