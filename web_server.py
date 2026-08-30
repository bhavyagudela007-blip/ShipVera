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


STATUS_COLOR = {"PASS": "#16a34a", "FAIL": "#dc2626", "REVIEW": "#d97706"}
STATUS_ICON = {"PASS": "✅", "FAIL": "❌", "REVIEW": "⚠️"}


def summarize(results):
    counts = {"PASS": 0, "FAIL": 0, "REVIEW": 0}
    for r in results:
        counts[r.status] += 1
    return counts


def render_results(results):
    counts = summarize(results)
    cards = []
    for r in results:
        color = STATUS_COLOR[r.status]
        icon = STATUS_ICON[r.status]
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
            <div class='card' style='border-left:5px solid {color}'>
              <div class='card-head'>
                <span class='icon'>{icon}</span>
                <span class='tid'>{html.escape(r.task_id)}</span>
                <span class='badge' style='background:{color}'>{r.status}</span>
              </div>
              {issues_html}
            </div>"""
        )
    return f"""
    <div class='summary'>
      <div class='stat'><div class='n' style='color:#16a34a'>{counts['PASS']}</div><div class='l'>Passed</div></div>
      <div class='stat'><div class='n' style='color:#d97706'>{counts['REVIEW']}</div><div class='l'>Needs Review</div></div>
      <div class='stat'><div class='n' style='color:#dc2626'>{counts['FAIL']}</div><div class='l'>Failed</div></div>
      <div class='stat'><div class='n'>{len(results)}</div><div class='l'>Total Cards</div></div>
    </div>
    <div class='cards'>{''.join(cards)}</div>"""


def render_page(form_values, results_html, section_title, error_msg, show_samples):
    fv = form_values
    sample_results_html = ""
    if show_samples:
        fresh_modules()
        sample_results_html = (
            "<h2 class='section-title'>Sample batch (demo data)</h2>"
            + render_results(validator.validate_batch(sample_documents.SAMPLE_TASK_CARDS))
        )

    error_html = (
        f"<div class='error-box'>⚠️ {html.escape(error_msg)}</div>" if error_msg else ""
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aircraft Maintenance Document Validator</title>
<style>
  :root {{ --bg:#0f172a; --panel:#1e293b; --panel2:#273449; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
         background:var(--bg); color:var(--text); line-height:1.5; }}
  header {{ padding:2rem 1.5rem 1rem; max-width:860px; margin:0 auto; }}
  h1 {{ margin:0; font-size:1.6rem; }}
  p.sub {{ color:var(--muted); margin:.4rem 0 0; font-size:.95rem; }}
  main {{ max-width:860px; margin:0 auto 2rem; padding:0 1.5rem; }}
  .panel {{ background:var(--panel); border-radius:12px; padding:1.4rem; margin-bottom:1.5rem; }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; }}
  @media (max-width:600px) {{ .grid {{ grid-template-columns:1fr; }} }}
  label {{ display:block; font-size:.8rem; color:var(--muted); margin:.6rem 0 .25rem; text-transform:uppercase; letter-spacing:.04em; }}
  input, textarea {{ width:100%; background:var(--panel2); border:1px solid #3b4a63; color:var(--text);
                    border-radius:8px; padding:.6rem .7rem; font-size:.95rem; font-family:inherit; }}
  input:focus, textarea:focus {{ outline:none; border-color:var(--accent); }}
  textarea {{ resize:vertical; }}
  .hint {{ font-size:.78rem; color:var(--muted); margin-top:.3rem; }}
  .actions {{ display:flex; gap:.8rem; align-items:center; flex-wrap:wrap; margin-top:1rem; }}
  button {{ background:var(--accent); color:#06283d; border:none; border-radius:8px; padding:.7rem 1.4rem;
            font-weight:700; font-size:.95rem; cursor:pointer; }}
  button:hover {{ filter:brightness(1.08); }}
  button.ghost {{ background:transparent; color:var(--muted); border:1px solid #3b4a63; }}
  .divider {{ border:none; border-top:1px solid #3b4a63; margin:1.2rem 0; }}
  .summary {{ display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:1rem; }}
  .stat {{ flex:1; min-width:120px; background:var(--panel2); border-radius:10px; padding:.9rem 1.1rem; }}
  .stat .n {{ font-size:1.6rem; font-weight:700; }}
  .stat .l {{ color:var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.05em; }}
  .cards {{ display:flex; flex-direction:column; gap:1rem; }}
  .card {{ background:var(--panel); border-radius:10px; padding:1rem 1.2rem; }}
  .card-head {{ display:flex; align-items:center; gap:.6rem; font-weight:600; }}
  .tid {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; }}
  .badge {{ margin-left:auto; color:#fff; font-size:.72rem; font-weight:700; padding:.2rem .6rem; border-radius:999px; }}
  .issues {{ list-style:none; padding:0; margin:.6rem 0 0; }}
  .issues li {{ padding:.25rem 0; font-size:.9rem; }}
  .tag {{ display:inline-block; width:1.2em; text-align:center; font-weight:700; }}
  .tag.error {{ color:#f87171; }}
  .tag.warning {{ color:#fbbf24; }}
  .ok {{ color:var(--muted); font-size:.9rem; margin:.6rem 0 0; }}
  .section-title {{ font-size:1.1rem; margin:0 0 .8rem; }}
  .error-box {{ background:#3f1d1d; border:1px solid #7f1d1d; color:#fca5a5; border-radius:8px; padding:.8rem 1rem; margin-bottom:1rem; font-size:.9rem; }}
  footer {{ max-width:860px; margin:0 auto; padding:0 1.5rem 2rem; color:var(--muted); font-size:.8rem; }}
</style>
</head>
<body>
  <header>
    <h1>✈️ Aircraft Maintenance Document Validator</h1>
    <p class="sub">Paste or upload a maintenance task card to validate it against ATA chapter rules, aircraft-model applicability, and task-code format.</p>
  </header>
  <main>
    <div class="panel">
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
        <div style="margin-top:.8rem">
          <label for="file">Or upload a .json file</label>
          <input type="file" id="file" accept=".json,application/json" style="border:none;padding:0">
        </div>
        <div class="actions">
          <button type="submit">Validate</button>
          <button type="button" class="ghost" onclick="loadSample()">Load sample card</button>
          <button type="button" class="ghost" onclick="clearForm()">Clear</button>
        </div>
      </form>
    </div>

    {error_html}
    {('<h2 class="section-title">'+html.escape(section_title)+'</h2>'+results_html) if results_html else ''}
    {sample_results_html}
  </main>
  <footer>
    Automated first-pass check only. All FAIL/REVIEW items must be verified by a
    certified maintenance inspector before sign-off. Not a replacement for
    certified human review — aviation maintenance is safety-critical and regulated.
  </footer>
<script>
function loadSample() {{
  document.getElementById('aircraft_model').value = 'B737';
  document.getElementById('ata_chapter').value = '32';
  document.getElementById('task_code').value = '32-410-00';
  document.getElementById('description').value = 'Main landing gear shock strut servicing';
  document.getElementById('json_input').value = '';
}}
function clearForm() {{
  ['aircraft_model','ata_chapter','task_code','description','json_input'].forEach(function(id){{
    document.getElementById(id).value = '';
  }});
}}
document.getElementById('file').addEventListener('change', function(e){{
  var f = e.target.files[0]; if(!f) return;
  var r = new FileReader();
  r.onload = function(){{ document.getElementById('json_input').value = r.result; }};
  r.readAsText(f);
}});
</script>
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
        if self.path not in ("/", ""):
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
