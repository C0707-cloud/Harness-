"""Temporary, allow-listed relay for one WorkBuddy VM model-route probe."""
import argparse
import datetime as dt
import http.client
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST_ALLOWED = "192.168.180.130"
UPSTREAM_HOST = "api.deepseek.com"
UPSTREAM_PATH = "/v1/chat/completions"
EXPECTED_MODEL = "deepseek-flash"
ENDPOINT_PATH = "/workbuddy/v1/chat/completions"
MAX_BODY = 1_000_000
MAX_REQUESTS = 8


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def extract_fields(data):
    model_ids, response_ids, fingerprints, versions = set(), set(), set(), set()
    if data.startswith(b"data:") or b"\ndata:" in data:
        for line in data.splitlines():
            if not line.startswith(b"data:"):
                continue
            raw = line[5:].strip()
            if not raw or raw == b"[DONE]":
                continue
            try:
                obj = json.loads(raw)
            except Exception:
                continue
            if isinstance(obj, dict):
                if isinstance(obj.get("model"), str): model_ids.add(obj["model"])
                if isinstance(obj.get("id"), str): response_ids.add(obj["id"])
                if isinstance(obj.get("system_fingerprint"), str): fingerprints.add(obj["system_fingerprint"])
                if isinstance(obj.get("model_version"), str): versions.add(obj["model_version"])
        return model_ids, response_ids, fingerprints, versions
    try:
        obj = json.loads(data)
    except Exception:
        return model_ids, response_ids, fingerprints, versions
    if isinstance(obj, dict):
        for field, target in (("model", model_ids), ("id", response_ids),
                              ("system_fingerprint", fingerprints), ("model_version", versions)):
            value = obj.get(field)
            if isinstance(value, str): target.add(value)
    return model_ids, response_ids, fingerprints, versions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="192.168.180.1")
    ap.add_argument("--port", type=int, default=60577)
    ap.add_argument("--challenge", required=True)
    ap.add_argument("--marker", required=True)
    ap.add_argument("--evidence", required=True)
    args = ap.parse_args()
    secret = os.environ.get("DEEPSEEK_API_KEY")
    if not secret:
        raise SystemExit("DEEPSEEK_API_KEY is unavailable")

    lock = threading.Lock()
    records = []
    started = now()

    def save():
        Path(args.evidence).write_text(json.dumps({
            "started_utc": started,
            "updated_utc": now(),
            "scope": "WorkBuddy desktop task-route model readback; non-scoring",
            "entry": "WorkBuddy VM desktop 5.12.3",
            "allowed_vm_source": HOST_ALLOWED,
            "upstream": "https://api.deepseek.com/v1/chat/completions",
            "model_expected": EXPECTED_MODEL,
            "requests": records,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            return

        def do_POST(self):
            if self.client_address[0] != HOST_ALLOWED:
                self.send_error(403)
                return
            if self.path != ENDPOINT_PATH:
                self.send_error(404)
                return
            try:
                size = int(self.headers.get("content-length", "0"))
            except ValueError:
                self.send_error(400)
                return
            if not 0 < size <= MAX_BODY:
                self.send_error(413)
                return
            body = self.rfile.read(size)
            try:
                request = json.loads(body)
            except Exception:
                self.send_error(400)
                return
            if request.get("model") != EXPECTED_MODEL or args.challenge not in body.decode("utf-8", "ignore"):
                self.send_error(403)
                return
            if secret.encode() in body:
                self.send_error(400)
                return
            with lock:
                if len(records) >= MAX_REQUESTS:
                    self.send_error(429)
                    return
                record = {
                    "utc": now(),
                    "request_model": request.get("model"),
                    "tools_count": len(request.get("tools") or []),
                    "marker_in_request": args.marker.encode() in body,
                    "stream": bool(request.get("stream")),
                }
                records.append(record)
                save()
            conn = http.client.HTTPSConnection(UPSTREAM_HOST, timeout=45)
            try:
                conn.request("POST", UPSTREAM_PATH, body=body, headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + secret,
                })
                upstream = conn.getresponse()
                response_body = upstream.read(MAX_BODY * 4)
                fields = extract_fields(response_body)
                record.update({
                    "http_status": upstream.status,
                    "response_model_ids": sorted(fields[0]),
                    "response_ids": sorted(fields[1]),
                    "system_fingerprints": sorted(fields[2]),
                    "model_versions": sorted(fields[3]),
                })
                save()
                self.send_response(upstream.status)
                content_type = upstream.getheader("content-type", "application/json")
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(response_body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(response_body)
            except Exception as exc:
                record["relay_error_type"] = type(exc).__name__
                save()
                self.send_error(502)
            finally:
                conn.close()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.timeout = 1
    print(json.dumps({"listening": f"{args.host}:{args.port}", "allowed_vm_source": HOST_ALLOWED,
                      "endpoint_path": ENDPOINT_PATH, "evidence": args.evidence}), flush=True)
    try:
        while len(records) < MAX_REQUESTS:
            server.handle_request()
    finally:
        server.server_close()
        save()


if __name__ == "__main__":
    main()
