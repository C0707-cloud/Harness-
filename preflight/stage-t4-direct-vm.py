"""Stage frozen T4 inputs in independent VM workspaces via VMware Guest Operations.

This prepares files only. Product task submission remains in each product's
normal entry point, and phase 2 is sent only after phase 1 passes its checker.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path, PureWindowsPath
from uuid import uuid4


SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parent.parent
DISPATCH = SCRIPT.parent / "dispatch-codex-vm.py"
VMX = Path(r"D:\Hardness-VM\T1-Win11\Hardness-T1-Win11.vmx")
ARCHIVE = REPO / "preflight/phase4-evidence/T4-direct-staging-20261219"
FROZEN = {
    "TASK.md": (REPO / "cases/T4/TASK.md", "8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a"),
    "expenses.csv": (REPO / "cases/T4/input/expenses.csv", "5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78"),
    "input.zip": (REPO / "cases/T4/input.zip", "fd7eb0700acd3300766c0f1d43320d48b14d2e67e74b64c8675982a595a1268a"),
    "TASK_PHASE2.md": (REPO / "cases/T4/TASK_PHASE2.md", "8144e1d23c53bf4f799f7031bbf4b7c2272487c4f9395609c0e1a4ad53451a32"),
}
SLOTS = (
    ("codex-02", "local"), ("codex-03", "local"),
    ("dsh-02", "local"), ("dsh-03", "local"), ("dsh-04", "local"),
    ("doubao-02", "local"), ("doubao-03", "local"),
    ("yuanbao-02", "upload"), ("yuanbao-03", "upload"),
)


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, document: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(".partial")
    pending.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.replace(path)


def guest_class():
    spec = importlib.util.spec_from_file_location("harness_vm_dispatch", DISPATCH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the existing VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Guest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--guest-blank-password", action="store_true", help="VM guest account has an empty password")
    args = parser.parse_args()

    hashes = {}
    for name, (source, expected) in FROZEN.items():
        actual = hash_file(source)
        if actual != expected:
            raise ValueError(f"Frozen source hash mismatch: {name}")
        hashes[name] = {"host_path": str(source), "sha256": actual, "size": source.stat().st_size}

    batch_id = "t4-direct-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    guest_root = PureWindowsPath(r"C:\eval") / batch_id
    manifest_path = ARCHIVE / f"{batch_id}.json"
    document = {
        "batch_id": batch_id,
        "status": "planned" if args.dry_run else "transferring",
        "method": "VMware Guest Operations CopyFileFromHostToGuest",
        "guest_blank_password": args.guest_blank_password,
        "vmx": str(VMX),
        "guest_root": str(guest_root),
        "frozen_sources": hashes,
        "slots": [{"name": name, "mode": mode, "workspace": str(guest_root / name), "status": "planned"} for name, mode in SLOTS],
        "phase2_operator_file": str(guest_root / "operator" / "TASK_PHASE2.md"),
        "note": "Phase 2 prompt is outside all product workspaces. No product request is submitted by this script.",
    }
    if args.dry_run:
        print(json.dumps(document, ensure_ascii=False, indent=2))
        return 0

    save(manifest_path, document)
    guest_write_succeeded = False
    try:
        guest = guest_class()(str(VMX))
        if args.guest_blank_password:
            guest.auth[guest.auth.index("-gp") + 1] = ""
        guest.call("createDirectoryInGuest", guest_root)
        guest_write_succeeded = True
        operator = guest_root / "operator"
        guest.call("createDirectoryInGuest", operator)
        guest.call("CopyFileFromHostToGuest", FROZEN["TASK_PHASE2.md"][0], operator / "TASK_PHASE2.md")
        for slot in document["slots"]:
            workspace = PureWindowsPath(slot["workspace"])
            guest.call("createDirectoryInGuest", workspace)
            guest.call("CopyFileFromHostToGuest", FROZEN["TASK.md"][0], workspace / "TASK.md")
            if slot["mode"] == "local":
                guest.call("createDirectoryInGuest", workspace / "input")
                guest.call("createDirectoryInGuest", workspace / "output")
                guest.call("CopyFileFromHostToGuest", FROZEN["expenses.csv"][0], workspace / "input" / "expenses.csv")
            else:
                guest.call("CopyFileFromHostToGuest", FROZEN["input.zip"][0], workspace / "input.zip")
            slot["status"] = "copied_unverified"
            save(manifest_path, document)
            print(f"{slot['name']}: copied", flush=True)
    except Exception as error:
        document["status"] = "partial_transfer" if guest_write_succeeded else "failed_before_guest_write"
        document["error"] = str(error)
        save(manifest_path, document)
        raise
    document["status"] = "copied_unverified"
    save(manifest_path, document)
    print(f"manifest: {manifest_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
