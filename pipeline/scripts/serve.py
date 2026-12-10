"""Bridge: serve /workspace/rotn/hub read-only on :8000 under a secret path, with a manifest.
An HF Job (hf_bridge_job.py) pulls it and uploads to the HF repo. The secret comes from the
environment, so it shows in no process list, and it is never logged.
Usage: ROTN_SERVE_TOKEN=<random> serve.py"""
import hashlib, http.server, json, os, urllib.parse
HUB = "/workspace/rotn/hub"; TOKEN = os.environ["ROTN_SERVE_TOKEN"]

def manifest():
    """Every hub file with its size, its SHA-256 (how the Hub names an LFS file) and its git blob id
    (how it names any other), so the job can tell a changed file from an unchanged one. Sizes alone
    cannot: every LoRA is the same size, and a new hash in registry.json has the old length."""
    out = []
    for d, _, fs in os.walk(HUB):
        for f in fs:
            p = os.path.join(d, f); size = os.path.getsize(p)
            s, g = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % size)
            with open(p, "rb") as fh:
                for b in iter(lambda: fh.read(1 << 22), b""):
                    s.update(b); g.update(b)
            out.append({"path": os.path.relpath(p, HUB), "size": size, "sha256": s.hexdigest(), "git": g.hexdigest()})
    return json.dumps(sorted(out, key=lambda x: x["path"])).encode()

MANIFEST = manifest(); print(f"manifest ready: {len(json.loads(MANIFEST))} files", flush=True)

class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HUB, **k)
    def route(self):
        """The hub path a request names, or None: nothing is served outside the secret path."""
        path = urllib.parse.unquote(self.path)
        rest = path[len(TOKEN) + 1:] if path.startswith(f"/{TOKEN}/") else None
        if rest is None or ".." in rest or rest.endswith("/"):
            self.send_error(404); return None
        return rest
    def do_GET(self):
        rest = self.route()
        if rest == "/manifest.json":
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(MANIFEST))); self.end_headers(); self.wfile.write(MANIFEST)
        elif rest:
            self.path = rest; super().do_GET()
    def do_HEAD(self):                   # the base class answered HEAD for any hub path, secret or not
        rest = self.route()
        if rest:
            self.path = rest; super().do_HEAD()
    def list_directory(self, path):
        self.send_error(404)
    def log_message(self, fmt, *args):
        print((fmt % args).replace(TOKEN, "<token>"), flush=True)

http.server.ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
