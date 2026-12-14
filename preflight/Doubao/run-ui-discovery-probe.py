"""Run a sanitized, read-only UI Automation probe in the logged-in Doubao VM."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PureWindowsPath
import re
import time
from datetime import datetime, timezone
from uuid import uuid4


SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parents[2]
DISPATCH_SCRIPT = REPO / "preflight/dispatch-codex-vm.py"
GUEST_SCRIPT_SOURCE = REPO / "preflight/Doubao/ui-discovery-probe.ps1"
DEFAULT_VMX = Path(r"D:\Hardness-VM\T1-Win11\Hardness-T1-Win11.vmx")
GUEST_POWERSHELL = PureWindowsPath(
    r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
)
GUEST_ROOT = PureWindowsPath(r"C:\eval")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_dispatch_module():
    spec = importlib.util.spec_from_file_location("harness_dispatch", DISPATCH_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load the existing VMware dispatch helper")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vmx", type=Path, default=DEFAULT_VMX)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--recover-id", help="Recover a previously launched probe without starting another")
    parser.add_argument("--request-renderer-accessibility", action="store_true",
                        help="Ask native renderer windows for their Windows accessibility interface")
    args = parser.parse_args()
    if args.timeout < 10 or args.timeout > 120:
        parser.error("--timeout must be between 10 and 120 seconds")
    if args.recover_id and not re.fullmatch(r"[0-9a-f]{12}", args.recover_id):
        parser.error("--recover-id must be a 12-character lowercase hexadecimal ID")
    if not GUEST_SCRIPT_SOURCE.is_file():
        raise FileNotFoundError(GUEST_SCRIPT_SOURCE)

    dispatch = load_dispatch_module()
    guest = dispatch.Guest(str(args.vmx))
    probe_id = args.recover_id or uuid4().hex[:12]
    started_utc = None if args.recover_id else datetime.now(timezone.utc)
    print(f"Probe ID: {probe_id}", flush=True)
    guest_script = GUEST_ROOT / f"doubao-ui-discovery-{probe_id}.ps1"
    guest_result = GUEST_ROOT / f"doubao-ui-discovery-{probe_id}.json"
    if not args.recover_id:
        guest.call("CopyFileFromHostToGuest", GUEST_SCRIPT_SOURCE, guest_script)
        flags = ["-RequestRendererAccessibility"] if args.request_renderer_accessibility else []
        guest.call(
            "runProgramInGuest", "-noWait", "-interactive", GUEST_POWERSHELL,
            "-NoProfile", "-NonInteractive", "-STA", "-WindowStyle", "Hidden",
            "-ExecutionPolicy", "Bypass", "-File", guest_script, "-OutputPath", guest_result, *flags,
        )

    deadline = time.monotonic() + args.timeout
    while time.monotonic() < deadline:
        if guest.call("fileExistsInGuest", guest_result, allow_missing=True):
            break
        time.sleep(1)
    else:
        raise TimeoutError(f"Probe result is pending. Recover with --recover-id {probe_id}")

    evidence_dir = REPO / "preflight/Doubao/automation-probe"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    result_path = evidence_dir / f"ui-discovery-{probe_id}.json"
    guest.copy_back(guest_result, result_path)
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if result.get("schema") != "doubao-ui-discovery-v1":
        raise ValueError("Unexpected guest UIA probe result schema")

    recovered_utc = datetime.now(timezone.utc)
    metadata = {
        "probe_id": probe_id,
        "started_utc": started_utc.isoformat() if started_utc else None,
        "recovered_utc": recovered_utc.isoformat(),
        "elapsed_seconds": round((recovered_utc - started_utc).total_seconds(), 3) if started_utc else None,
        "host_script_sha256": sha256(SCRIPT) if started_utc else None,
        "guest_script_sha256": sha256(GUEST_SCRIPT_SOURCE) if started_utc else None,
        "result_sha256": sha256(result_path),
        "result_path": result_path.relative_to(REPO).as_posix(),
        "probe_mode": "read-only; no task submitted",
        "candidate_window_count": len(result.get("candidate_windows", [])),
        "requested_renderer_accessibility": result.get("request_renderer_accessibility", False),
        "top_level_process_names": result.get("top_level_process_names", []),
        "guest_error": result.get("error"),
    }
    metadata_path = evidence_dir / f"ui-discovery-{probe_id}.metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(metadata, indent=2, ensure_ascii=False))
    return int(bool(result.get("error")) or not result.get("candidate_windows"))


if __name__ == "__main__":
    raise SystemExit(main())
