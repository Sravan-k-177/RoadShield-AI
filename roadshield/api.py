"""Dependency-light local API and dashboard. Run: python -m roadshield.api"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .storage import location

PROJECT=Path(__file__).resolve().parent.parent
DATA={"/api/datasets":"results/data_manifest.json", "/api/crash-model":"results/indian_crash_metrics.json",
      "/api/behaviour":"results/chennai_behaviour.json", "/api/simulation-model":"results/surrogate_metrics.json",
      "/api/recommendations":"results/optimization.json", "/api/explain":"results/sumo_shap.json"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/" or self.path=="/index.html":
            body=(PROJECT/"frontend/index.html").read_bytes()
            content_type="text/html; charset=utf-8"
        elif self.path in DATA:
            try:
                body=location(DATA[self.path]).read_bytes()
            except (OSError,RuntimeError):
                fallback=PROJECT/"submission/sample_data"/Path(DATA[self.path]).name
                body=fallback.read_bytes() if fallback.exists() else b"{}"
            content_type="application/json"
        elif self.path=="/api/status":
            try:
                location("results/data_manifest.json")
                state="USB workspace available"
            except (OSError,RuntimeError):
                state="Portable sample mode"
            body=json.dumps({"storage":state,"note":"Simulation outputs are not real-world crash risk estimates"}).encode()
            content_type="application/json"
        else:
            self.send_error(404);return
        self.send_response(200)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__=="__main__":
    print("RoadShield dashboard: http://127.0.0.1:8765")
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()

