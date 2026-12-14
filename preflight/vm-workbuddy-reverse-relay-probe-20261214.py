"""Temporary loopback-only relay for one non-scoring WorkBuddy route probe.

The VM reaches this listener through an SSH reverse tunnel. The API key stays on
the host and is never written to the VM or included in relay evidence.
"""
import datetime as dt
import http.client
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

UPSTREAM_HOST = "api.deepseek.com"
UPSTREAM_PATH = "/v1/chat/completions"
ENDPOINT_PATH = "/workbuddy/v1/chat/completions"
EXPECTED_MODEL = "deepseek-flash"
EXPECTED_CLIENT = "127.0.0.1"
MAX_BODY = 1_000_000


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def fields(data):
    model_ids, response_ids, fingerprints, versions, tool_names = set(), set(), set(), set(), set()
    values = []
    if data.startswith(b"data:") or b"\ndata:" in data:
        for line in data.splitlines():
            if line.startswith(b"data:"):
                raw = line[5:].strip()
                if raw and raw != b"[DONE]":
                    try:
                        values.append(json.loads(raw))
                    except Exception:
                        pass
    else:
        try:
            values.append(json.loads(data))
        except Exception:
            pass
    for obj in values:
        if not isinstance(obj, dict):
            continue
        for key, target in (("model", model_ids), ("id", response_ids),
                            ("system_fingerprint", fingerprints), ("model_version", versions)):
            value = obj.get(key)
            if isinstance(value, str):
                target.add(value)
        for choice in obj.get("choices") or []:
            message = choice.get("message") or choice.get("delta") or {}
            for call in message.get("tool_calls") or []:
                name = ((call.get("function") or {}).get("name"))
                if isinstance(name, str) and name:
                    tool_names.add(name)
    return model_ids, response_ids, fingerprints, versions, tool_names


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--challenge", required=True)
    ap.add_argument("--marker", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--port", type=int, default=60577)
    args = ap.parse_args()

    secret = os.environ.get("DEEPSEEK_API_KEY")
    if not secret:
        raise SystemExit("DEEPSEEK_API_KEY is unavailable")

    lock = threading.Lock()
    records = []
    started = now()
    evidence = Path(args.evidence)

    def save():
        evidence.write_text(json.dumps({
            "started_utc": started,
            "updated_utc": now(),
            "scope": "One synthetic WorkBuddy VM task route probe; non-scoring",
            "entry": "WorkBuddy desktop 5.12.3",
            "transport": "SSH reverse tunnel to a host loopback-only relay",
            "upstream": "https://api.deepseek.com/v1/chat/completions",
            "model_expected": EXPECTED_MODEL,
            "host_api_key_present": True,
            "host_api_key_written_to_vm": False,
            "requests": records,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            return

        def do_POST(self):
            if self.client_address[0] != EXPECTED_CLIENT:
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

            record = {
                "utc": now(),
                "request_model": request.get("model"),
                "tools_count": len(request.get("tools") or []),
                "challenge_present": True,
                "marker_in_request": args.marker.encode() in body,
                "stream": bool(request.get("stream")),
            }
            with lock:
                records.append(record)
                save()

            conn = http.client.HTTPSConnection(UPSTREAM_HOST, timeout=60)
            try:
                conn.request("POST", UPSTREAM_PATH, body=body, headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + secret,
                })
                upstream = conn.getresponse()
                response_body = upstream.read(MAX_BODY * 4)
                parsed = fields(response_body)
                record.update({
                    "http_status": upstream.status,
                    "response_model_ids": sorted(parsed[0]),
                    "response_ids": sorted(parsed[1]),
                    "system_fingerprints": sorted(parsed[2]),
                    "model_versions": sorted(parsed[3]),
                    "tool_call_names": sorted(parsed[4]),
                    "marker_in_response": args.marker.encode() in response_body,
                })
                save()
                self.send_response(upstream.status)
                self.send_header("Content-Type", upstream.getheader("content-type", "application/json"))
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

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(json.dumps({"listening": f"127.0.0.1:{args.port}", "endpoint_path": ENDPOINT_PATH,
                      "model": EXPECTED_MODEL, "evidence": str(evidence)}), flush=True)
    try:
        server.serve_forever(poll_interval=0.2)
    finally:
        server.server_close()
        save()


if __name__ == "__main__":
    main()
