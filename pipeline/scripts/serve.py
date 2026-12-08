"""Bridge: serve /workspace/rotn/hub read-only on :8000 under a secret path, with a manifest.
An HF Job (hf_bridge_job.py) pulls it and uploads to the HF repo. Usage: serve.py <token>"""
import hashlib, http.server, json, os, sys, urllib.parse
HUB = "/workspace/rotn/hub"; TOKEN = sys.argv[1]

def manifest():
    out = []
    for d, _, fs in os.walk(HUB):
        for f in fs:
            p = os.path.join(d, f); out.append({"path": os.path.relpath(p, HUB), "size": os.path.getsize(p)})
    return sorted(out, key=lambda x: x["path"])

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HUB, **k)
    def do_GET(self):
        path = urllib.parse.unquote(self.path)
        if not path.startswith(f"/{TOKEN}/"):
            self.send_error(404); return
        rest = path[len(TOKEN) + 1:]
        if rest == "/manifest.json":
            b = json.dumps(manifest()).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
        if ".." in rest or rest.endswith("/"):
            self.send_error(404); return
        self.path = rest; super().do_GET()
    def list_directory(self, path):
        self.send_error(404)

http.server.ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
