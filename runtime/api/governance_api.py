from http.server import BaseHTTPRequestHandler, HTTPServer
import json, os, hashlib, time
TOKEN=os.getenv("HHI_API_TOKEN","change-me")
LOG="runtime/logs/governance_events.jsonl"
class H(BaseHTTPRequestHandler):
    def auth(self): return self.headers.get("Authorization","") == f"Bearer {TOKEN}"
    def send(self,p): self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(p).encode())
    def do_GET(self):
        if not self.auth(): self.send_response(401); self.end_headers(); return
        if self.path=="/governance": self.send({"status":"active","telemetry":"append-only","continuity":"enabled"})
        elif self.path=="/replay": self.send({"events":open(LOG).read().splitlines()[-25:] if os.path.exists(LOG) else []})
        elif self.path=="/continuity": self.send({"replay_manifest":os.path.exists("replay/REPLAY_CONTINUITY_MANIFEST.json"),"schema_registry":os.path.exists("schema_registry/governance_event_schema.json"),"checksum_manifest":os.path.exists("CHECKSUMS/GOVERNANCE_OBSERVABILITY_SHA256SUMS")})
        else: self.send_response(404); self.end_headers()
    def do_POST(self):
        if not self.auth(): self.send_response(401); self.end_headers(); return
        if self.path=="/events":
            os.makedirs("runtime/logs",exist_ok=True); body=self.rfile.read(int(self.headers.get("Content-Length",0))).decode(); event=json.loads(body or "{}")
            event.setdefault("timestamp",time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())); event["evidence_hash"]=hashlib.sha256(json.dumps(event,sort_keys=True).encode()).hexdigest()
            open(LOG,"a").write(json.dumps(event)+"\n"); self.send({"ingested":True,"evidence_hash":event["evidence_hash"]})
HTTPServer(("0.0.0.0",8090),H).serve_forever()
