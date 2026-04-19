"""Small HTTP server for a classroom Docker demo (stdlib only)."""

from __future__ import annotations

import json
import os
import platform
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

_REQUEST_COUNT = 0
_START_META = {
    "python": sys.version.split()[0],
    "platform": platform.platform(),
}


def _cgroup_mentions_docker() -> bool:
    try:
        with open("/proc/self/cgroup", encoding="utf-8", errors="ignore") as f:
            return "docker" in f.read()
    except OSError:
        return False


def _json_response(handler: BaseHTTPRequestHandler, status: int, payload: object) -> None:
    body = json.dumps(payload, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-type", "application/json; charset=utf-8")
    handler.send_header("Content-length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _html_page() -> str:
    hostname = platform.node()
    py = _START_META["python"]
    plat = _START_META["platform"]
    docker_env = os.path.exists("/.dockerenv")
    in_container_guess = docker_env or _cgroup_mentions_docker()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Docker class demo</title>
  <style>
    :root {{
      --bg: #0f1419;
      --card: #1a2332;
      --text: #e7eef8;
      --muted: #8b9cb3;
      --accent: #3d9cf5;
      --ok: #3ecf8e;
      --border: #2d3a4d;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", system-ui, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }}
    .wrap {{ max-width: 880px; margin: 0 auto; padding: 2rem 1.25rem 3rem; }}
    header {{
      border-bottom: 1px solid var(--border);
      padding-bottom: 1.25rem;
      margin-bottom: 1.5rem;
    }}
    h1 {{ font-size: 1.75rem; margin: 0 0 0.35rem; letter-spacing: -0.02em; }}
    .tag {{
      display: inline-block;
      font-size: 0.8rem;
      color: var(--ok);
      border: 1px solid var(--ok);
      border-radius: 999px;
      padding: 0.15rem 0.65rem;
      margin-top: 0.5rem;
    }}
    .grid {{ display: grid; gap: 1rem; }}
    @media (min-width: 640px) {{ .grid {{ grid-template-columns: 1fr 1fr; }} }}
    .card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.1rem 1.25rem;
    }}
    .card h2 {{
      margin: 0 0 0.6rem;
      font-size: 1rem;
      color: var(--accent);
      font-weight: 600;
    }}
    ul {{ margin: 0; padding-left: 1.1rem; color: var(--muted); }}
    li {{ margin: 0.35rem 0; }}
    code, .mono {{
      font-family: ui-monospace, "Cascadia Code", Consolas, monospace;
      font-size: 0.88em;
      background: #0b0f14;
      padding: 0.12rem 0.35rem;
      border-radius: 6px;
      border: 1px solid var(--border);
    }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .kpis {{
      display: flex; flex-wrap: wrap; gap: 0.75rem;
      margin-top: 1rem;
    }}
    .kpi {{
      flex: 1 1 140px;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 0.75rem 1rem;
    }}
    .kpi span {{ display: block; font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .kpi strong {{ font-size: 1.1rem; }}
    footer {{ margin-top: 2rem; font-size: 0.85rem; color: var(--muted); }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>Docker class demo</h1>
      <p style="margin:0;color:var(--muted);max-width:62ch">
        A tiny Python app inside a container. Use this page and the JSON endpoints
        to explain images, containers, ports, and isolation.
      </p>
      <span class="tag">Running in Python stdlib only — no extra pip packages</span>
    </header>

    <div class="kpis">
      <div class="kpi"><span>Container hostname</span><strong class="mono">{hostname}</strong></div>
      <div class="kpi"><span>Python</span><strong class="mono">{py}</strong></div>
      <div class="kpi"><span>Likely inside a container</span><strong>{"yes" if in_container_guess else "unknown"}</strong></div>
    </div>

    <div class="grid" style="margin-top:1.5rem">
      <section class="card">
        <h2>Try in the browser</h2>
        <ul>
          <li><a href="/health"><code>/health</code></a> — liveness JSON</li>
          <li><a href="/api/info"><code>/api/info</code></a> — host &amp; runtime facts</li>
          <li><a href="/api/stats"><code>/api/stats</code></a> — request counter</li>
          <li><a href="/api/echo?msg=Hello"><code>/api/echo?msg=…</code></a> — query echo</li>
        </ul>
      </section>
      <section class="card">
        <h2>Demo script (talking points)</h2>
        <ul>
          <li><strong>Image vs container:</strong> <code>docker build</code> freezes the app + OS slice; <code>docker run</code> starts an isolated process.</li>
          <li><strong>Ports:</strong> <code>-p 8080:8080</code> forwards your laptop to the app bound to <code>0.0.0.0:8080</code> inside.</li>
          <li><strong>Isolation:</strong> refresh <code>/api/info</code>; hostname changes when you start a new container.</li>
          <li><strong>Repeatable:</strong> same image on any machine that has Docker.</li>
        </ul>
      </section>
      <section class="card" style="grid-column:1/-1">
        <h2>Platform string (from the container)</h2>
        <p class="mono" style="margin:0;word-break:break-all">{plat}</p>
      </section>
    </div>

    <footer>
      Rebuild after edits: <code>docker build -t simple-docker-app .</code>
      then run again with <code>docker run --rm -p 8080:8080 simple-docker-app</code>
    </footer>
  </div>
</body>
</html>"""


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        global _REQUEST_COUNT
        _REQUEST_COUNT += 1

        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/health":
            _json_response(self, 200, {"status": "ok"})
            return

        if path == "/api/info":
            _json_response(
                self,
                200,
                {
                    "hostname": platform.node(),
                    "pid": os.getpid(),
                    "python": sys.version.split()[0],
                    "platform": platform.platform(),
                    "dockerenv_file": os.path.exists("/.dockerenv"),
                },
            )
            return

        if path == "/api/stats":
            _json_response(
                self,
                200,
                {"requests_served": _REQUEST_COUNT, "note": "Counter resets when the container stops."},
            )
            return

        if path == "/api/echo":
            msg = (query.get("msg") or ["(no msg param)"])[0]
            _json_response(self, 200, {"you_sent": msg})
            return

        if path in ("/", "/index.html"):
            html = _html_page().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.send_header("Content-length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        _json_response(self, 404, {"error": "not_found", "path": path})

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
    port = 8080
    server = HTTPServer(("0.0.0.0", port), DemoHandler)
    print(f"Serving on http://0.0.0.0:{port} (try / and /api/info)")
    server.serve_forever()
