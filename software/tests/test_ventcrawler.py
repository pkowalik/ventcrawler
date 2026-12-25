import json
import threading
import urllib.error
import urllib.request

import pytest

from ventcrawler.config import Config
from ventcrawler.crawler import Crawler
from ventcrawler.hardware import amps
from ventcrawler.job import Job
from ventcrawler.sim import Duct
from ventcrawler.web import serve


class Rig:
    def __init__(self, cfg=None, **kw):
        self.cfg = cfg or Config()
        self.duct = Duct(self.cfg, **kw)
        self.bot = Crawler(self.cfg, self.duct, self.duct, self.duct, Job(), clock=lambda: self.duct.t)

    def hold(self, what, seconds, talk=True):
        for i in range(int(seconds / 0.04)):
            if talk and i % 3 == 0:
                self.bot.hold(what)
            self.bot.step()
            self.duct.step()
        return self

    def rest(self, seconds=0.4):
        self.bot.let_go()
        for _ in range(int(seconds / 0.04)):
            self.bot.step()
            self.duct.step()
        return self

    def still(self):
        return self.bot.level == 0 and self.duct.level == 0


def test_moves_only_while_held():
    r = Rig().hold("film", 5)
    assert 60 < r.duct.x < 100
    r.rest()
    x = r.duct.x
    assert r.still() and r.rest(2).duct.x == pytest.approx(x, abs=0.1)


def test_stops_when_the_phone_goes_quiet():
    r = Rig().hold("sweep", 2)
    r.hold("sweep", 0.7, talk=False)
    assert r.still()


def test_red_button_stops_it_and_it_stays_stopped():
    r = Rig().hold("sweep", 2)
    r.duct.pressed = True
    r.hold("sweep", 0.2)
    assert r.still() and "red button" in r.bot.message
    r.duct.pressed = False
    r.hold("sweep", 1)                                   # still holding the phone's button
    assert r.still()
    r.rest().hold("sweep", 1)                            # let go, then press again
    assert r.duct.speed > 10


def test_a_jam_cuts_the_motor_within_a_second():
    r = Rig(plug=150)
    for i in range(600):
        r.hold("sweep", 0.04)
        if r.duct.x >= 150:
            break
    r.hold("sweep", 1.0)
    assert r.still() and "Jammed" in r.bot.message and r.duct.x < 155


def test_after_three_jams_it_wants_to_be_pulled_out():
    r = Rig(plug=100).hold("film", 8)
    for _ in range(3):
        r.rest().hold("film", 2)
    assert r.bot.state()["out"]
    for what in ("film", "sweep", "back"):
        r.rest().hold(what, 1)
        assert r.still()
    r.duct.x = 0
    r.bot.pulled_out()
    assert r.rest().hold("film", 1).duct.speed > 5


def test_normal_sweeping_never_looks_like_a_jam():
    for seed in range(1, 9):
        r = Rig(seed=seed)
        for _ in range(12):
            r.rest().hold("sweep", 14).rest().hold("back", 5)
        assert r.bot.jams == 0


def test_sweeps_in_short_stretches():
    r = Rig().hold("sweep", 20)
    assert r.still() and "back up" in r.bot.message and 270 < r.bot.place < 320
    r.rest().hold("sweep", 2)
    assert r.still()                                     # not until it has backed up
    r.rest().hold("back", 5).rest().hold("sweep", 2)
    assert r.duct.speed > 10


def test_it_clears_loose_lint_in_the_simulation():
    r = Rig(seed=3)
    before = r.duct.coat(100, 1200)
    for _ in range(9):
        r.rest().hold("sweep", 14).rest().hold("back", 4.5)
    assert r.duct.coat(100, 1000) < 0.5 * before


def test_stops_at_the_end_of_the_test_duct():
    r = Rig()
    r.bot.at(1490)
    r.hold("film", 3)
    assert r.still() and "far" in r.bot.message
    with pytest.raises(ValueError):
        r.bot.at(4000)


def test_changing_direction_goes_through_a_stop():
    r = Rig().hold("sweep", 2)
    seen = []
    for _ in range(30):
        r.hold("back", 0.04)
        seen.append(r.duct.level)
    assert 0 in seen and all(b - a > -0.2 for a, b in zip(seen[1:], seen[2:]))


def test_a_silent_sensor_stops_it():
    r = Rig().hold("sweep", 2)

    def fail():
        raise OSError
    r.duct.amps = fail
    r.hold("sweep", 0.1)
    assert r.still() and "sensor" in r.bot.message


def test_settings(tmp_path):
    f = tmp_path / "c.json"
    f.write_text('{"film_speed": 12}')
    assert Config.load(f).film_speed == 12 and Config.load(tmp_path / "none").film_speed == 18
    for bad in ('{"nope": 1}', '{"jam_amps": 2}', '{"film_speed": 0}', '{"duct_length": 6000}'):
        f.write_text(bad)
        with pytest.raises(ValueError):
            Config.load(f)


def test_current_register():
    assert amps(0x0D, 0xAC) == pytest.approx(0.35)
    assert amps(0xF2, 0x54) == pytest.approx(0.35)       # wired the other way round


def test_page_and_report():
    r = Rig().hold("sweep", 3).rest()
    server, key = serve(r.bot, "127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"

    def ask(path, body=None, k=key):
        q = urllib.request.Request(base + path, headers={"X-VentCrawler-Key": k}, data=None if body is None else json.dumps(body).encode())
        return urllib.request.urlopen(q, timeout=5).read()
    try:
        assert b"VentCrawler" in ask("/", k="")
        assert ask("/frame.jpg")[:2] == b"\xff\xd8"
        ask("/photo", {"note": "<b>hi"})
        assert json.loads(ask("/state"))["photos"] == 1
        text = ask("/report").decode()
        assert "&lt;b&gt;hi" in text and "<circle" in text
        for path, body, k, code in (("/state", None, "wrong", 403), ("/hold", {"what": "fly"}, key, 400), ("/hold", {}, key, 400), ("/x", {}, key, 404)):
            with pytest.raises(urllib.error.HTTPError) as e:
                ask(path, body, k)
            assert e.value.code == code
    finally:
        server.shutdown()
