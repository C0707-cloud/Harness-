"""Inspect the logged-in Yuanbao Edge window through VMware Guest Operations."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path, PureWindowsPath
import time
from uuid import uuid4


SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parents[2]
DISPATCH_SCRIPT = REPO / "preflight/dispatch-codex-vm.py"
GUEST_SCRIPT_SOURCE = SCRIPT.with_name("ui-probe.ps1")
DEFAULT_VMX = Path(r"D:\Hardness-VM\T1-Win11\Hardness-T1-Win11.vmx")
GUEST_POWERSHELL = PureWindowsPath(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
GUEST_ROOT = PureWindowsPath(r"C:\eval")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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
    parser.add_argument("--timeout", type=int, default=60)
    parser.add_argument("--action", choices=("Inspect", "ExpandMode", "ExpandAttach", "SelectExpert", "Activate"), default="Inspect")
    args = parser.parse_args()
    if not 10 <= args.timeout <= 180:
        parser.error("--timeout must be between 10 and 180 seconds")

    dispatch = load_dispatch_module()
    guest = dispatch.Guest(str(args.vmx))
    probe_id = uuid4().hex[:12]
    print(f"Probe ID: {probe_id}", flush=True)
    started = datetime.now(timezone.utc)
    timings = {}
    guest_script = GUEST_ROOT / f"yuanbao-uia-{probe_id}.ps1"
    guest_result = GUEST_ROOT / f"yuanbao-uia-{probe_id}.json"
    mark = time.monotonic()
    guest.call("CopyFileFromHostToGuest", GUEST_SCRIPT_SOURCE, guest_script, timeout=15)
    timings["copy_script_seconds"] = round(time.monotonic() - mark, 3)
    mark = time.monotonic()
    try:
        guest.call(
            "runProgramInGuest", "-interactive", GUEST_POWERSHELL,
            "-NoProfile", "-NonInteractive", "-STA", "-WindowStyle", "Hidden",
            "-ExecutionPolicy", "Bypass", "-File", guest_script, "-OutputPath", guest_result,
            "-Action", args.action,
            timeout=args.timeout,
        )
    except dispatch.TransportError as error:
        progress = PureWindowsPath(str(guest_result) + ".progress")
        try:
            has_progress = guest.call("fileExistsInGuest", progress, allow_missing=True, timeout=5)
        except dispatch.TransportError:
            has_progress = False
        if has_progress:
            progress_path = REPO / "preflight/Yuanbao/automation-probe" / f"uia-{probe_id}.progress.json"
            progress_path.parent.mkdir(parents=True, exist_ok=True)
            guest.copy_back(progress, progress_path, timeout=10)
            stage = json.loads(progress_path.read_text(encoding="utf-8")).get("stage", "unknown")
            raise TimeoutError(f"Probe {probe_id} timed out during {stage}; progress: {progress_path}; {error}") from None
        raise TimeoutError(f"Probe {probe_id} timed out; no guest progress file was available; {error}") from None
    timings["execute_and_wait_seconds"] = round(time.monotonic() - mark, 3)

    evidence = REPO / "preflight/Yuanbao/automation-probe"
    evidence.mkdir(parents=True, exist_ok=True)
    result_path = evidence / f"uia-{probe_id}.json"
    mark = time.monotonic()
    guest.copy_back(guest_result, result_path, timeout=15)
    timings["copy_result_seconds"] = round(time.monotonic() - mark, 3)
    result = json.loads(result_path.read_text(encoding="utf-8"))
    if result.get("schema") != "yuanbao-uia-probe-v1":
        raise ValueError("Unexpected Yuanbao UIA probe schema")
    finished = datetime.now(timezone.utc)
    metadata = {
        "probe_id": probe_id,
        "started_utc": started.isoformat(),
        "finished_utc": finished.isoformat(),
        "elapsed_seconds": round((finished - started).total_seconds(), 3),
        "guest_script_sha256": digest(GUEST_SCRIPT_SOURCE.read_bytes()),
        "result_sha256": digest(result_path.read_bytes()),
        "result_file": result_path.relative_to(REPO).as_posix(),
        "read_only": args.action == "Inspect",
        "action": args.action,
        "phase_timings": timings,
        "candidate_count": len(result.get("candidates", [])),
        "yuanbao_title_count": sum(c.get("title_tag") == "yuanbao" for c in result.get("candidates", [])),
        "foreground": next((c.get("foreground") for c in result.get("candidates", []) if c.get("title_tag") == "yuanbao"), None),
        "mode_options": next((c.get("mode_options") for c in result.get("candidates", []) if c.get("title_tag") == "yuanbao"), []),
        "expert_selected": next((c.get("expert_selected") for c in result.get("candidates", []) if c.get("title_tag") == "yuanbao"), None),
        "error": result.get("error"),
        "error_stage": result.get("error_stage"),
        "error_message": result.get("error_message"),
    }
    (evidence / f"uia-{probe_id}.metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return int(bool(result.get("error")) or not result.get("candidates"))


if __name__ == "__main__":
    raise SystemExit(main())
