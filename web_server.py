"""
Web dashboard for the aircraft maintenance task-card validator.
Serves an input form (structured fields or pasted/uploaded JSON) and renders
the validation report using the existing validator.py logic (unchanged).

Run:  python3 web_server.py   (binds 0.0.0.0:3000)
"""

import html
import json
import importlib
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

import ata_reference
import sample_documents
import validator
import run_report


def fresh_modules():
    """Re-import modules so source edits appear on refresh."""
    importlib.reload(ata_reference)
    importlib.reload(sample_documents)
    importlib.reload(validator)
    importlib.reload(run_report)


STATUS_COLOR = {"PASS": "#22c55e", "FAIL": "#ef4444", "REVIEW": "#f59e0b"}
STATUS_ICON = {"PASS": "✓", "FAIL": "✕", "REVIEW": "!"}


def summarize(results):
    counts = {"PASS": 0, "FAIL": 0, "REVIEW": 0}
    for r in results:
        counts[r.status] += 1
    return counts


def render_results(results):
    counts = summarize(results)
    cards = []
    for i, r in enumerate(results):
        color = STATUS_COLOR[r.status]
        st = r.status.lower()
        icon = STATUS_ICON[r.status]
        delay = round(i * 0.09, 2)
        if r.issues:
            rows = []
            for issue in r.issues:
                tag = "✗" if issue["severity"] == "ERROR" else "~"
                rows.append(
                    f'<li><span class="tag {issue["severity"].lower()}">{tag}</span> '
                    f'<b>[{html.escape(issue["severity"])}]</b> '
                    f'{html.escape(issue["message"])}</li>'
                )
            issues_html = f"<ul class='issues'>{''.join(rows)}</ul>"
        else:
            issues_html = "<p class='ok'>No issues found.</p>"
        cards.append(
            f"""
            <div class='card tilt reveal' style='--d:{delay}s; --edge:{color}'>
              <div class='sheen'></div>
              <div class='card-head'>
                <span class='icon {st}' style='--c:{color}'>{icon}</span>
                <span class='tid'>{html.escape(r.task_id)}</span>
                <span class='badge badge-anim {st}' style='--c:{color}; --bd:{round(delay+0.15,2)}s'>{r.status}</span>
              </div>
              {issues_html}
            </div>"""
        )
    stat_cards = []
    for i, (key, label) in enumerate([("PASS", "Passed"), ("REVIEW", "Needs Review"), ("FAIL", "Failed"), ("ALL", "Total Cards")]):
        val = counts.get(key, len(results)) if key != "ALL" else len(results)
        col = STATUS_COLOR.get(key, "#60a5fa")
        stat_cards.append(
            f"<div class='stat tilt reveal' style='--d:{round(i*0.06,2)}s; --c:{col}'><div class='n'>{val}</div><div class='l'>{label}</div></div>"
        )
    return f"""
    <div class='summary'>{''.join(stat_cards)}</div>
    <div class='cards'>{''.join(cards)}</div>"""


# ---------------------------------------------------------------------------
# CSS + JS kept as plain strings (no f-string brace doubling)
# ---------------------------------------------------------------------------

CSS = """
:root{
  --bg:#0a1224; --bg2:#0d1a33; --panel:#13203a; --panel2:#1a2c4e; --line:#2a3f63;
  --text:#e6eefc; --muted:#8da3c4; --accent:#5b9dff; --accent2:#7dd3fc;
  --pass:#22c55e; --fail:#ef4444; --review:#f59e0b;
}
*{ box-sizing:border-box; }
html,body{ height:100%; }
body{
  margin:0; color:var(--text); line-height:1.55;
  font-family:'Segoe UI',Roboto,Helvetica,Arial,system-ui,sans-serif;
  background:
    radial-gradient(1200px 700px at 80% -10%, rgba(91,157,255,.10), transparent 60%),
    radial-gradient(900px 600px at 0% 110%, rgba(125,211,252,.07), transparent 55%),
    linear-gradient(180deg, var(--bg), var(--bg2));
  min-height:100vh; overflow-x:hidden;
  animation: pageIn .55s cubic-bezier(.2,.7,.2,1) both;
}
body.leaving{ animation: pageOut .3s ease forwards; }

/* full-page aviation photo background */
.bg-photo{ position:fixed; inset:-4%; z-index:-3; background-size:cover; background-position:center;
  background-image:url('https://images.unsplash.com/photo-1786738062824-03960df1d785?auto=format&fit=crop&w=1600&q=70');
  transform-style:preserve-3d; transition:transform .5s ease; }
.bg-photo::after{ content:""; position:absolute; inset:0;
  background:linear-gradient(180deg, rgba(8,15,32,.86), rgba(6,12,26,.93)),
             radial-gradient(1200px 700px at 80% -10%, rgba(91,157,255,.10), transparent 60%); }

/* 3D perspective shapes (subtle, over the photo) */
.bg-layer{ position:fixed; inset:0; z-index:-2; overflow:hidden; pointer-events:none;
  transform-style:preserve-3d; transition: transform .4s ease; }
.shape{ position:absolute; border:1px solid rgba(125,211,252,.10);
  background:rgba(125,211,252,.03); border-radius:20px; transform-style:preserve-3d;
  box-shadow:0 30px 80px rgba(0,0,0,.3), inset 0 0 40px rgba(91,157,255,.04);
  animation: floatY var(--dur,20s) ease-in-out infinite; }
.shape.spin{ border-radius:30%; }
.shape.ring{ background:transparent; border:2px solid rgba(125,211,252,.10); border-radius:50%; }
@keyframes floatY{
  0%,100%{ transform: translate3d(0,0,0) rotateX(0) rotateY(0) rotateZ(var(--rz,0deg)); }
  50%{ transform: translate3d(var(--tx,0), var(--ty,-26px), 0) rotateX(22deg) rotateY(16deg) rotateZ(var(--rz,0deg)); }
}

.wrap{ max-width:880px; margin:0 auto; padding:0 1.5rem; }
header{ padding:2.6rem 0 1.2rem; }
.brand{ display:flex; align-items:center; gap:.7rem; }
.brand .mark{ width:42px; height:42px; border-radius:11px; display:grid; place-items:center;
  font-size:1.3rem; background:linear-gradient(145deg,#1a2c4e,#0c1730);
  border:1px solid var(--line); box-shadow:0 10px 24px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.06); }
h1{ margin:0; font-size:1.55rem; letter-spacing:-.01em; font-weight:700; }
p.sub{ color:var(--muted); margin:.5rem 0 0; font-size:.95rem; max-width:60ch; }
.horizon{ height:1px; margin-top:1.1rem; background:linear-gradient(90deg,transparent,var(--accent),transparent); opacity:.5; }

main{ padding-bottom:3rem; }

/* entrance */
.enter{ opacity:0; transform:translateY(18px); animation:enterIn .6s cubic-bezier(.2,.7,.2,1) both; animation-delay:var(--d,0s); }
@keyframes enterIn{ to{ opacity:1; transform:none; } }
@keyframes pageIn{ from{ opacity:0; transform:translateY(14px) scale(.995); } to{ opacity:1; transform:none; } }
@keyframes pageOut{ to{ opacity:0; transform:translateY(-10px) scale(.985); } }

/* form panel */
.panel{ background:linear-gradient(160deg, rgba(26,44,78,.85), rgba(19,32,58,.85));
  border:1px solid var(--line); border-radius:16px; padding:1.5rem; margin-bottom:1.6rem;
  box-shadow:0 24px 60px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.04);
  backdrop-filter:blur(6px); }
.grid{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; }
@media (max-width:600px){ .grid{ grid-template-columns:1fr; } }
label{ display:block; font-size:.72rem; color:var(--muted); margin:.7rem 0 .3rem;
  text-transform:uppercase; letter-spacing:.07em; font-weight:600; }
input, textarea{ width:100%; background:rgba(8,16,33,.7); border:1px solid var(--line);
  color:var(--text); border-radius:10px; padding:.65rem .75rem; font-size:.95rem;
  font-family:inherit; transition:border-color .2s, box-shadow .2s; }
input:focus, textarea:focus{ outline:none; border-color:var(--accent);
  box-shadow:0 0 0 3px rgba(91,157,255,.18); }
textarea{ resize:vertical; }
.hint{ font-size:.78rem; color:var(--muted); margin-top:.35rem; line-height:1.4; }
.divider{ border:none; border-top:1px solid var(--line); margin:1.3rem 0; }
.filewrap{ margin-top:.6rem; }
.filewrap input[type=file]{ padding:.5rem; border-style:dashed; }

/* 3D buttons */
.actions{ display:flex; gap:.8rem; align-items:center; flex-wrap:wrap; margin-top:1.2rem; }
.btn3d{ --rx:0deg; --ry:0deg; --ty:0px; cursor:pointer; border:none; border-radius:11px;
  padding:.72rem 1.5rem; font-weight:700; font-size:.95rem; font-family:inherit;
  color:#04122e; background:linear-gradient(180deg,#7db8ff,#4d8dff);
  transform:perspective(800px) rotateX(var(--rx)) rotateY(var(--ry)) translateY(var(--ty));
  transition:transform .16s ease, box-shadow .16s ease, filter .16s ease;
  box-shadow:0 10px 22px rgba(0,0,0,.4), 0 3px 8px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.4);
  transform-style:preserve-3d; }
.btn3d:hover{ --ty:-2px; filter:brightness(1.07);
  box-shadow:0 16px 30px rgba(0,0,0,.45), 0 5px 12px rgba(0,0,0,.3), inset 0 1px 0 rgba(255,255,255,.4); }
.btn3d:active{ --ty:2px; filter:brightness(.96);
  box-shadow:0 4px 10px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.3); }
.btn3d.ghost{ background:linear-gradient(180deg,#1c3056,#15243f); color:var(--text);
  border:1px solid var(--line); box-shadow:0 8px 18px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.05); }
.btn3d.ghost:hover{ box-shadow:0 12px 24px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.06); }

/* summary stats */
.summary{ display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:1.2rem; }
.stat{ flex:1; min-width:120px; position:relative; overflow:hidden;
  background:linear-gradient(160deg, rgba(26,44,78,.9), rgba(19,32,58,.9));
  border:1px solid var(--line); border-radius:13px; padding:.95rem 1.1rem;
  box-shadow:0 14px 30px rgba(0,0,0,.35); }
.stat::before{ content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--c); border-radius:13px 0 0 13px; }
.stat .n{ font-size:1.7rem; font-weight:800; color:var(--c); line-height:1; }
.stat .l{ color:var(--muted); font-size:.72rem; text-transform:uppercase; letter-spacing:.06em; margin-top:.3rem; }

/* result cards */
.cards{ display:flex; flex-direction:column; gap:1.1rem; }
.card{ position:relative; background:linear-gradient(160deg, rgba(26,44,78,.92), rgba(19,32,58,.92));
  border:1px solid var(--line); border-radius:14px; padding:1.1rem 1.25rem; overflow:hidden;
  box-shadow:0 16px 36px rgba(0,0,0,.4); }
.card::before{ content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:var(--edge); }
.card .sheen{ position:absolute; inset:0; border-radius:14px; pointer-events:none; opacity:0;
  background:radial-gradient(220px circle at var(--mx,50%) var(--my,50%), rgba(125,211,252,.12), transparent 45%);
  transition:opacity .25s; }
.card.tilt{ transform:perspective(1000px) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));
  transition:transform .25s ease, box-shadow .25s ease; transform-style:preserve-3d; }
.card.tilt:hover{ box-shadow:0 28px 50px rgba(0,0,0,.5); }
.card.tilt:hover .sheen{ opacity:1; }
.card-head{ display:flex; align-items:center; gap:.65rem; font-weight:600; }
.icon{ width:30px; height:30px; border-radius:9px; display:grid; place-items:center; font-weight:800;
  color:#04122e; background:var(--c); box-shadow:0 6px 14px color-mix(in srgb, var(--c) 50%, transparent); }
.tid{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; letter-spacing:.02em; }
.badge{ margin-left:auto; color:#fff; font-size:.7rem; font-weight:800; padding:.25rem .65rem;
  border-radius:999px; background:var(--c); letter-spacing:.05em;
  box-shadow:0 4px 12px color-mix(in srgb, var(--c) 45%, transparent); }
.issues{ list-style:none; padding:0; margin:.7rem 0 0; }
.issues li{ padding:.28rem 0; font-size:.9rem; display:flex; gap:.4rem; align-items:baseline; }
.tag{ display:inline-block; width:1.1em; text-align:center; font-weight:800; flex:none; }
.tag.error{ color:#fca5a5; }
.tag.warning{ color:#fcd34d; }
.ok{ color:var(--muted); font-size:.9rem; margin:.7rem 0 0; }

/* reveal + badge animations */
.reveal{ animation:revealIn .6s cubic-bezier(.2,.7,.2,1) both; animation-delay:var(--d,0s); }
@keyframes revealIn{
  from{ opacity:0; transform:perspective(1000px) rotateX(20deg) translateY(38px); }
  to{ opacity:1; transform:perspective(1000px) rotateX(0) translateY(0); }
}
.badge-anim{ animation:badgeIn .5s cubic-bezier(.2,1.5,.4,1) both; animation-delay:var(--bd,0s); }
@keyframes badgeIn{
  0%{ opacity:0; transform:scale(.3); }
  60%{ transform:scale(1.14); }
  100%{ opacity:1; transform:scale(1); }
}
.badge.fail, .badge.review{ animation:badgeIn .5s cubic-bezier(.2,1.5,.4,1) both, pulseGlow 2.6s ease-in-out 1.1s infinite; }
@keyframes pulseGlow{
  0%,100%{ box-shadow:0 4px 12px color-mix(in srgb, var(--c) 45%, transparent); }
  50%{ box-shadow:0 4px 22px color-mix(in srgb, var(--c) 80%, transparent); }
}

.section-title{ font-size:1.05rem; margin:0 0 .9rem; color:var(--text); letter-spacing:.01em; }
.error-box{ background:rgba(239,68,68,.12); border:1px solid rgba(239,68,68,.4);
  color:#fca5a5; border-radius:10px; padding:.8rem 1rem; margin-bottom:1.2rem; font-size:.9rem;
  animation:enterIn .4s ease both; }
footer{ color:var(--muted); font-size:.78rem; padding:0 0 2.5rem; line-height:1.5; max-width:60ch; }
"""

JS = """
function loadSample(){
  document.getElementById('aircraft_model').value='B737';
  document.getElementById('ata_chapter').value='32';
  document.getElementById('task_code').value='32-410-00';
  document.getElementById('description').value='Main landing gear shock strut servicing';
  document.getElementById('json_input').value='';
}
function clearForm(){
  ['aircraft_model','ata_chapter','task_code','description','json_input'].forEach(function(id){
    document.getElementById(id).value='';
  });
}
document.getElementById('file').addEventListener('change', function(e){
  var f=e.target.files[0]; if(!f) return;
  var r=new FileReader();
  r.onload=function(){ document.getElementById('json_input').value=r.result; };
  r.readAsText(f);
});

/* 3D tilt on hover */
function initTilt(){
  document.querySelectorAll('.tilt').forEach(function(el){
    el.addEventListener('mousemove', function(e){
      var r=el.getBoundingClientRect();
      var px=(e.clientX-r.left)/r.width-0.5;
      var py=(e.clientY-r.top)/r.height-0.5;
      el.style.setProperty('--rx', (py*-9).toFixed(2)+'deg');
      el.style.setProperty('--ry', (px*9).toFixed(2)+'deg');
      el.style.setProperty('--mx', (px*100+50).toFixed(1)+'%');
      el.style.setProperty('--my', (py*100+50).toFixed(1)+'%');
    });
    el.addEventListener('mouseleave', function(){
      el.style.setProperty('--rx','0deg');
      el.style.setProperty('--ry','0deg');
    });
  });
}

/* hand tilt control back to CSS after reveal animation finishes */
function initReveal(){
  document.querySelectorAll('.reveal').forEach(function(el){
    el.addEventListener('animationend', function(){ el.classList.remove('reveal'); });
  });
}

/* parallax background */
function initParallax(){
  var bg=document.querySelector('.bg-layer');
  if(!bg) return;
  window.addEventListener('pointermove', function(e){
    var x=(e.clientX/window.innerWidth-0.5);
    var y=(e.clientY/window.innerHeight-0.5);
    bg.style.transform='translate3d('+(x*-18).toFixed(1)+'px,'+(y*-18).toFixed(1)+'px,0) rotateX('+(y*4).toFixed(1)+'deg) rotateY('+(x*-4).toFixed(1)+'deg)';
  });
}

/* page transition: fade out before submit, new page fades in */
function initTransition(){
  var form=document.getElementById('vform');
  if(!form) return;
  form.addEventListener('submit', function(e){
    e.preventDefault();
    document.body.classList.add('leaving');
    setTimeout(function(){ form.submit(); }, 300);
  });
}

document.addEventListener('DOMContentLoaded', function(){
  initTilt();
  initReveal();
  initParallax();
  initTransition();
});
"""


def render_page(form_values, results_html, section_title, error_msg, show_samples):
    fv = form_values
    sample_results_html = ""
    if show_samples:
        fresh_modules()
        sample_results_html = (
            "<h2 class='section-title enter' style='--d:.25s'>Sample batch (demo data)</h2>"
            + render_results(validator.validate_batch(sample_documents.SAMPLE_TASK_CARDS))
        )

    error_html = (
        f"<div class='error-box'>⚠️ {html.escape(error_msg)}</div>" if error_msg else ""
    )

    results_block = ""
    if results_html:
        results_block = f"<h2 class='section-title enter' style='--d:.2s'>{html.escape(section_title)}</h2>{results_html}"

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aircraft Maintenance Document Validator</title>
<style>{CSS}</style>
</head>
<body>
  <div class="bg-photo" id="bgPhoto"></div>
  <div class="bg-layer">
    <div class="shape" style="width:180px;height:180px;top:8%;left:6%;--dur:22s;--tx:14px;--ty:-30px;--rz:8deg"></div>
    <div class="shape ring" style="width:240px;height:240px;top:55%;left:78%;--dur:26s;--tx:-18px;--ty:24px;--rz:-10deg"></div>
    <div class="shape spin" style="width:120px;height:120px;top:72%;left:12%;--dur:18s;--tx:20px;--ty:-18px;--rz:20deg"></div>
    <div class="shape" style="width:90px;height:90px;top:20%;left:70%;--dur:16s;--tx:-12px;--ty:20px;--rz:-6deg"></div>
    <div class="shape ring" style="width:150px;height:150px;top:38%;left:40%;--dur:30s;--tx:10px;--ty:-22px;--rz:12deg"></div>
  </div>

  <div class="wrap">
    <header class="enter" style="--d:0s">
      <div class="brand">
        <div class="mark">✈</div>
        <h1>Aircraft Maintenance Document Validator</h1>
      </div>
      <p class="sub">Paste or upload a maintenance task card to validate it against ATA chapter rules, aircraft-model applicability, and task-code format.</p>
      <div class="horizon"></div>
    </header>

    <main>
      <div class="panel enter" style="--d:.1s">
        <form method="POST" action="/" enctype="application/x-www-form-urlencoded" id="vform">
          <div class="grid">
            <div>
              <label for="aircraft_model">Aircraft Model</label>
              <input id="aircraft_model" name="aircraft_model" placeholder="e.g. B737" value="{html.escape(fv.get('aircraft_model',''))}">
            </div>
            <div>
              <label for="ata_chapter">ATA Chapter</label>
              <input id="ata_chapter" name="ata_chapter" placeholder="e.g. 32" value="{html.escape(fv.get('ata_chapter',''))}">
            </div>
          </div>
          <div>
            <label for="task_code">Task Code</label>
            <input id="task_code" name="task_code" placeholder="XX-XXX-XX  e.g. 32-410-00" value="{html.escape(fv.get('task_code',''))}">
          </div>
          <div>
            <label for="description">Description</label>
            <textarea id="description" name="description" rows="2" placeholder="Task description">{html.escape(fv.get('description',''))}</textarea>
          </div>
          <hr class="divider">
          <label for="json_input">Or paste task card as JSON</label>
          <textarea id="json_input" name="json_input" rows="5" placeholder='{{"aircraft_model":"B737","ata_chapter":"32","task_code":"32-410-00","description":"Main landing gear servicing"}}  — or an array [...] of cards'>{html.escape(fv.get('json_input',''))}</textarea>
          <div class="hint">JSON overrides the fields above. Supports a single card object or an array of cards. Keys: aircraft_model, ata_chapter, task_code, description (id optional).</div>
          <div class="filewrap">
            <label for="file">Or upload a .json file</label>
            <input type="file" id="file" accept=".json,application/json">
          </div>
          <div class="actions">
            <button type="submit" class="btn3d">Validate</button>
            <button type="button" class="btn3d ghost" onclick="loadSample()">Load sample card</button>
            <button type="button" class="btn3d ghost" onclick="clearForm()">Clear</button>
          </div>
        </form>
      </div>

      {error_html}
      {results_block}
      {sample_results_html}
    </main>

    <footer>
      Automated first-pass check only. All FAIL/REVIEW items must be verified by a
      certified maintenance inspector before sign-off. Not a replacement for
      certified human review — aviation maintenance is safety-critical and regulated.
    </footer>
  </div>

<script>{JS}</script>
</body>
</html>"""


def parse_cards(form):
    """Build card dict(s) from submitted form data. Raises ValueError on bad JSON."""
    json_text = (form.get("json_input") or [""])[0].strip()
    if json_text:
        data = json.loads(json_text)
        if isinstance(data, dict):
            cards = [data]
        elif isinstance(data, list):
            cards = data
        else:
            raise ValueError("JSON must be a task card object or an array of cards.")
    else:
        cards = [{
            "aircraft_model": (form.get("aircraft_model") or [""])[0],
            "ata_chapter": (form.get("ata_chapter") or [""])[0],
            "task_code": (form.get("task_code") or [""])[0],
            "description": (form.get("description") or [""])[0],
        }]
    for i, c in enumerate(cards):
        if not isinstance(c, dict):
            raise ValueError(f"Card #{i+1} is not a JSON object.")
        if not c.get("id"):
            c["id"] = f"INPUT-{i+1}"
    return cards


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urllib.parse.urlsplit(self.path).path
        if path not in ("/", ""):
            self.send_error(404, "Not Found")
            return
        fresh_modules()
        body = render_page({}, "", "", "", show_samples=True).encode("utf-8")
        self._send(body)

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        if path not in ("/", ""):
            self.send_error(404, "Not Found")
            return
        fresh_modules()
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        form = urllib.parse.parse_qs(raw, keep_blank_values=True)
        flat = {k: v[0] for k, v in form.items()}
        try:
            cards = parse_cards(form)
            results = validator.validate_batch(cards)
            results_html = render_results(results)
            title = "Your validation report" if cards else ""
            body = render_page(flat, results_html, title, "", show_samples=False)
        except json.JSONDecodeError as e:
            body = render_page(flat, "", "", f"Invalid JSON: {e.msg}", show_samples=False)
        except ValueError as e:
            body = render_page(flat, "", "", str(e), show_samples=False)
        self._send(body.encode("utf-8"))

    def _send(self, body):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 3000), Handler).serve_forever()
