"""
Minimal stdlib web server that serves the validation report as a webpage.
Re-imports the validator modules on each request so source edits appear on
refresh (poor-man's live reload, no extra dependencies).

Run:  python3 web_server.py   (binds 0.0.0.0:3000)
"""

import importlib
import html
from http.server import BaseHTTPRequestHandler, HTTPServer

import ata_reference
import sample_documents
import validator
import run_report


def build_results():
    """Re-import modules fresh so edits to source are reflected immediately."""
    importlib.reload(ata_reference)
    importlib.reload(sample_documents)
    importlib.reload(validator)
    importlib.reload(run_report)
    return validator.validate_batch(sample_documents.SAMPLE_TASK_CARDS)


STATUS_COLOR = {
    "PASS": "#16a34a",
    "FAIL": "#dc2626",
    "REVIEW": "#d97706",
}
STATUS_ICON = {"PASS": "✅", "FAIL": "❌", "REVIEW": "⚠️"}


def render_html(results):
    counts = {"PASS": 0, "FAIL": 0, "REVIEW": 0}
    for r in results:
        counts[r.status] += 1

    cards_html = []
    for r in results:
        color = STATUS_COLOR[r.status]
        icon = STATUS_ICON[r.status]
        issues_html = ""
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
        cards_html.append(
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

    total = len(results)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Aircraft Maintenance Document Validator</title>
<style>
  :root {{ --bg:#0f172a; --panel:#1e293b; --text:#e2e8f0; --muted:#94a3b8; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;
         background:var(--bg); color:var(--text); line-height:1.5; }}
  header {{ padding:2rem 1.5rem 1rem; max-width:820px; margin:0 auto; }}
  h1 {{ margin:0; font-size:1.6rem; }}
  p.sub {{ color:var(--muted); margin:.4rem 0 0; font-size:.95rem; }}
  .summary {{ display:flex; gap:1rem; flex-wrap:wrap; max-width:820px; margin:1rem auto 0; padding:0 1.5rem; }}
  .stat {{ flex:1; min-width:140px; background:var(--panel); border-radius:10px; padding:1rem 1.2rem; }}
  .stat .n {{ font-size:1.8rem; font-weight:700; }}
  .stat .l {{ color:var(--muted); font-size:.85rem; text-transform:uppercase; letter-spacing:.05em; }}
  main {{ max-width:820px; margin:1.5rem auto 2rem; padding:0 1.5rem; }}
  .card {{ background:var(--panel); border-radius:10px; padding:1rem 1.2rem; margin-bottom:1rem; }}
  .card-head {{ display:flex; align-items:center; gap:.6rem; font-weight:600; }}
  .tid {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; }}
  .badge {{ margin-left:auto; color:#fff; font-size:.75rem; font-weight:700;
            padding:.2rem .6rem; border-radius:999px; }}
  .issues {{ list-style:none; padding:0; margin:.6rem 0 0; }}
  .issues li {{ padding:.25rem 0; font-size:.9rem; color:var(--text); }}
  .tag {{ display:inline-block; width:1.2em; text-align:center; font-weight:700; }}
  .tag.error {{ color:#f87171; }}
  .tag.warning {{ color:#fbbf24; }}
  .ok {{ color:var(--muted); font-size:.9rem; margin:.6rem 0 0; }}
  footer {{ max-width:820px; margin:0 auto; padding:0 1.5rem 2rem; color:var(--muted); font-size:.8rem; }}
</style>
</head>
<body>
  <header>
    <h1>✈️ Aircraft Maintenance Document Validator</h1>
    <p class="sub">Rule-based validation of maintenance task cards — ATA chapter validity, aircraft model applicability, task code format &amp; prefix match.</p>
  </header>
  <div class="summary">
    <div class="stat"><div class="n" style="color:#16a34a">{counts['PASS']}</div><div class="l">Passed</div></div>
    <div class="stat"><div class="n" style="color:#d97706">{counts['REVIEW']}</div><div class="l">Needs Review</div></div>
    <div class="stat"><div class="n" style="color:#dc2626">{counts['FAIL']}</div><div class="l">Failed</div></div>
    <div class="stat"><div class="n">{total}</div><div class="l">Total Cards</div></div>
  </div>
  <main>
    {''.join(cards_html)}
  </main>
  <footer>
    Automated first-pass check only. All FAIL/REVIEW items must be verified by a
    certified maintenance inspector before sign-off. Not a replacement for
    certified human review — aviation maintenance is safety-critical and regulated.
  </footer>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/" and self.path != "":
            self.send_error(404, "Not Found")
            return
        results = build_results()
        body = render_html(results).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass  # quiet


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 3000), Handler).serve_forever()
