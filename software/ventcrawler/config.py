"""Settings. Save only what you change in crawler.json."""

from __future__ import annotations

import json
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass
class Config:
    travel_per_turn: float = 56.0      # mm for one turn of the head, if the wheels don't slip
    free_speed: float = 43.0           # mm/s at full power
    film_speed: float = 18.0           # going in slowly, to look
    sweep_speed: float = 30.0
    back_speed: float = 30.0
    ramp: float = 0.3                  # s from standing to full power
    invert: bool = False
    jam_amps: float = 0.6              # working is about 0.35 A, and stalled about 1.2 A
    jam_time: float = 0.5
    jams_allowed: int = 3              # then it wants to be pulled out
    link_timeout: float = 0.5          # s without the phone
    sweep_step: float = 300.0          # mm of sweeping before it must back up and be cleaned
    back_step: float = 100.0
    duct_length: float = 1500.0        # the test duct
    camera: int = 0

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        path = Path(path)
        if not path.exists():
            return cls()
        data = json.loads(path.read_text())
        known = {f.name: f.type for f in fields(cls)}
        for k in data:
            if k not in known:
                raise ValueError(f"{path}: there's no setting called {k}")
        cfg = cls(**data)
        for f in fields(cls):
            v = getattr(cfg, f.name)
            if f.type == "float" and (isinstance(v, bool) or not isinstance(v, (int, float)) or not v > 0):
                raise ValueError(f"{path}: {f.name} must be a number above 0")
        if cfg.jam_amps > 0.9:
            raise ValueError(f"{path}: jam_amps can't be above 0.9. The driver limits the motor at about 1 A, so it would never trip")
        if cfg.duct_length > 1500:
            raise ValueError(f"{path}: duct_length can't be above 1500. This version is for a test duct only")
        return cfg
