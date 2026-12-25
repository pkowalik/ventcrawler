"""What one run saw: photos and motor current along the duct, and a page to show them."""

from __future__ import annotations

import base64
import html
import time
from pathlib import Path


class Job:
    def __init__(self, folder: str | Path | None = None, title: str = "Test duct"):
        self.folder, self.title = Path(folder) if folder else None, title
        self.photos, self.track = [], []
        self.when = time.strftime("%B %d, %Y")

    def log(self, mm, amps, what, jam):
        if len(self.track) < 20000:
            self.track.append((round(mm), round(amps, 3), what, jam))

    def add_photo(self, jpeg: bytes, mm: float, note: str = "") -> dict:
        if not jpeg:
            raise RuntimeError("There's no picture yet")
        self.photos.append({"mm": round(mm), "note": note[:200], "jpeg": jpeg})
        if self.folder:
            self.folder.mkdir(parents=True, exist_ok=True)
            (self.folder / f"{len(self.photos):03d}-{mm:.0f}mm.jpg").write_bytes(jpeg)
        return {"n": len(self.photos)}

    def report(self) -> str:
        top = max([1.0] + [t[1] for t in self.track])
        far = max([500] + [t[0] for t in self.track])
        dots = "".join(f'<circle cx="{40 + t[0] / far * 600:.1f}" cy="{170 - t[1] / top * 150:.1f}" r="{5 if t[3] else 1.6}" '
                       f'fill="{"#c62828" if t[3] else {"film": "#8a9099", "sweep": "#d9691a", "back": "#2f6f9f"}.get(t[2], "#8a9099")}"/>'
                       for t in self.track)
        shots = "".join(f'<figure><img alt="Inside the duct" src="data:image/jpeg;base64,{base64.b64encode(p["jpeg"]).decode()}">'
                        f'<figcaption>About {p["mm"] / 25.4:.0f} in ({p["mm"] / 10:.0f} cm) in. {html.escape(p["note"])}</figcaption></figure>'
                        for p in sorted(self.photos, key=lambda p: p["mm"]))
        return f"""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{html.escape(self.title)}</title><style>body{{font:16px/1.5 system-ui,sans-serif;max-width:720px;margin:auto;padding:20px;color:#1f2529;background:#fbfaf8}}
img,svg{{width:100%;border-radius:8px;background:#fff}}figure{{margin:0 0 18px}}</style>
<h1>{html.escape(self.title)}</h1><p>{self.when}. Distances are worked out from the motor, so check them against the marks on the tether.</p>
<h2>How hard the motor worked</h2><svg viewBox="0 0 660 200"><line x1="40" x2="640" y1="170" y2="170" stroke="#9aa"/>{dots}
<text x="40" y="190" font-size="12">Start</text><text x="640" y="190" font-size="12" text-anchor="end">{far / 25.4:.0f} in</text><text x="4" y="24" font-size="12">{top:.1f} A</text></svg>
<p>Gray is looking, orange is sweeping, blue is backing out, and red is a jam.</p><h2>Photos</h2>{shots or "<p>None taken.</p>"}</html>"""
