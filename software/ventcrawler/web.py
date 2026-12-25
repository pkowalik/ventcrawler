"""The control page for a phone."""

from __future__ import annotations

import json
import secrets
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><title>VentCrawler</title><style>
*{box-sizing:border-box;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
body{margin:0;background:#1b2126;color:#f4f1ec;font:16px/1.4 system-ui,sans-serif}
main{max-width:620px;margin:auto;padding:0 0 calc(16px + env(safe-area-inset-bottom))}
#cam{width:100%;aspect-ratio:16/9;background:#000;display:block;object-fit:contain}
.pad{padding:12px 14px 0}#msg{font-weight:650;font-size:19px;min-height:2.8em;margin:0}#msg.bad{color:#ff9a7a}
.row{display:grid;grid-template-columns:1fr 1fr;gap:10px}.w{grid-column:1/3}
button{font:650 18px system-ui,sans-serif;border:0;border-radius:11px;padding:18px 8px;color:#fff;background:#3d4851;touch-action:none}
#film,#back{background:#2f6f9f}#sweep{background:#d9691a}button:disabled{opacity:.4}
#bar{height:12px;border-radius:6px;background:#39434b;overflow:hidden;margin:6px 0 4px}#bar i{display:block;height:100%;width:0;background:#57b77f}
small{color:#b7bec4}input{width:5em;font:inherit;padding:8px;border-radius:8px;border:0}label{display:flex;gap:10px;align-items:center;justify-content:space-between}
</style><main><img id=cam alt="Live view from the robot">
<div class=pad><p id=msg role=status>Connecting…</p><small id=info></small><div id=bar><i></i></div><small>How hard the motor works. Full means it stops.</small></div>
<div class="pad row"><button id=film>Hold to look</button><button id=sweep>Hold to sweep</button><button id=back class=w>Hold to back out</button>
<button id=shot>Take a photo</button><button id=rep>Get the report</button>
<label class=w>Tether mark at the duct's end <span><input id=mark type=number min=0 max=1.5 step=0.1 value=0.5> m</span></label><button id=set class=w>Use this distance</button>
<button id=out class=w>I've pulled it out. Start again</button></div>
<div class=pad><small><b>For a test duct on your bench only.</b> Not for a real dryer vent. Keep hands, hair and sleeves away from the brush. The red button on the box is meant to cut the motor.</small></div></main>
<script>
const $=i=>document.getElementById(i),key=location.hash.slice(1),head={'X-VentCrawler-Key':key};
const post=(p,d={})=>fetch(p,{method:'POST',headers:{...head,'Content-Type':'application/json'},body:JSON.stringify(d)}).then(r=>{if(!r.ok)throw r.status;return r.json()});
let held=null,busy=false,say=0;
async function video(){for(;;){try{const r=await fetch('/frame.jpg',{headers:head,cache:'no-store'});if(!r.ok)throw r.status;const b=await r.blob();if(b.size){const u=URL.createObjectURL(b);
await new Promise(d=>{$('cam').onload=$('cam').onerror=d;$('cam').src=u});URL.revokeObjectURL(u)}else await new Promise(d=>setTimeout(d,300))}
catch(e){if(e===403){$('msg').textContent='Open the full link that the robot printed.';return}await new Promise(d=>setTimeout(d,500))}}}
const off=()=>{held=null;post('/let_go').catch(()=>{})};
for(const b of['film','sweep','back']){$(b).onpointerdown=e=>{$(b).setPointerCapture(e.pointerId);held=b};$(b).onpointerup=$(b).onpointercancel=off}
addEventListener('blur',off);document.addEventListener('visibilitychange',()=>{if(document.hidden)off()});
setInterval(()=>{if(!held||busy)return;busy=true;post('/hold',{what:held}).catch(()=>{}).finally(()=>busy=false)},100);
const note=m=>{$('msg').textContent=m;$('msg').className='';say=Date.now()+2000};
$('shot').onclick=()=>post('/photo').then(r=>note('Saved photo '+r.n)).catch(()=>note('Not saved. Try again'));
$('set').onclick=()=>post('/at',{mm:$('mark').value*1000}).then(()=>note('Distance set')).catch(()=>note("That's outside the test duct"));
$('out').onclick=()=>post('/pulled_out').catch(()=>{});
$('rep').onclick=async()=>{off();try{const r=await fetch('/report',{headers:head});if(!r.ok)throw 0;const a=document.createElement('a');a.href=URL.createObjectURL(await r.blob());a.download='ventcrawler-report.html';a.click()}catch(e){note('No report yet')}};
let lost=0;setInterval(()=>fetch('/state',{headers:head}).then(r=>{if(!r.ok)throw r.status;return r.json()}).then(s=>{lost=0;if(Date.now()>say){$('msg').textContent=s.message;$('msg').className=s.bad?'bad':''}
$('info').textContent=`About ${(s.mm/25.4).toFixed(0)} in (${(s.mm/10).toFixed(0)} cm) in · ${s.photos} photos`;const q=Math.min(1,s.amps/s.limit),i=$('bar').firstChild;i.style.width=q*100+'%';i.style.background=q>.85?'#ff6b57':q>.65?'#f0b04a':'#57b77f';
for(const b of['film','sweep','back'])$(b).disabled=s.out}).catch(()=>{if(++lost>4){$('msg').textContent='No answer from the robot. It should have stopped.';$('msg').className='bad'}}),250);
video();
</script></html>"""


def serve(bot, host: str = "0.0.0.0", port: int = 8080, key: str | None = None):
    """Every request needs the random key in the printed link."""
    key = key or secrets.token_urlsafe(8)
    page = PAGE.encode()
    actions = {
        "/hold": lambda d: bot.hold(str(d["what"])),
        "/let_go": lambda d: bot.let_go(),
        "/at": lambda d: bot.at(float(d["mm"])),
        "/photo": lambda d: bot.photo(str(d.get("note", ""))),
        "/pulled_out": lambda d: bot.pulled_out(),
    }

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        timeout = 20

        def _send(self, code, body, kind="application/json"):
            if not isinstance(body, bytes):
                body = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _ok(self):
            if secrets.compare_digest(self.headers.get("X-VentCrawler-Key", "").encode(), key.encode()):
                return True
            self.close_connection = True
            self._send(403, {"error": "key"})
            return False

        def do_GET(self):
            if self.path == "/":
                return self._send(200, page, "text/html; charset=utf-8")
            if not self._ok():
                return
            if self.path == "/state":
                self._send(200, bot.state())
            elif self.path == "/frame.jpg":
                self._send(200, bot.camera.frame(), "image/jpeg")
            elif self.path == "/report":
                with bot.lock:
                    body = bot.job.report().encode()
                self._send(200, body, "text/html; charset=utf-8")
            else:
                self._send(404, {})

        def do_POST(self):
            if not self._ok():
                return
            try:
                size = int(self.headers.get("Content-Length", 0))
                if not 0 <= size <= 4096:
                    raise ValueError("too long")
                data = json.loads(self.rfile.read(size) or b"{}")
                act = actions.get(self.path)
                if not act:
                    return self._send(404, {})
                self._send(200, act(data) or {})
            except (ValueError, KeyError, TypeError) as e:
                self.close_connection = True
                self._send(400, {"error": str(e)})
            except (OSError, RuntimeError) as e:
                self.close_connection = True
                self._send(500, {"error": str(e)})

        def log_message(self, *a):
            pass

    class Server(ThreadingHTTPServer):
        daemon_threads = True

        def handle_error(self, request, client_address):
            # A phone that walks out of range mid-picture is normal.
            if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
                super().handle_error(request, client_address)

    return Server((host, port), H), key
