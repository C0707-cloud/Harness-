"""Stage the outstanding ranking runs into shallow, independent VM folders."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
from uuid import uuid4
from zipfile import ZipFile


SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parent.parent
DISPATCH = SCRIPT.parent / "dispatch-codex-vm.py"
VMX = Path(r"D:\Hardness-VM\T1-Win11\Hardness-T1-Win11.vmx")
ARCHIVE = SCRIPT.parent / "phase4-evidence/ranking-direct-staging-20261219"
VM_ROOT = PureWindowsPath(r"C:\eval")

# Each product/task already has one or more counted runs; these are the remaining
# run numbers to reach the current three-run task target. Doubao and Yuanbao are
# staged for the separate overall-product report, not the local Harness ranking.
MISSING = {
    "Codex": {"T1": (2, 3), "T3": (2, 3), "T4": (2, 3), "T6": (2, 3)},
    "DSH": {"T1": (2, 3), "T3": (2, 3), "T4": (2, 3), "T6": (2, 3)},
    "WorkBuddy": {"T3": (2, 3)},
    "Doubao": {"T3": (2, 3), "T4": (2, 3), "T6": (2, 3)},
    "Yuanbao": {"T1": (2, 3), "T3": (2, 3), "T4": (2, 3), "T6": (2, 3)},
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = path.with_suffix(".partial")
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.replace(path)


def load_guest_class():
    spec = importlib.util.spec_from_file_location("harness_vm_dispatch", DISPATCH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the existing VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Guest


def prepare_slots() -> list[dict]:
    slots = []
    for product, tasks in MISSING.items():
        for task, run_numbers in tasks.items():
            case = REPO / "cases" / task
            prompt = case / "TASK.md"
            archive = case / "input.zip"
            inputs = sorted(p for p in (case / "input").rglob("*") if p.is_file())
            if not prompt.is_file() or not archive.is_file() or not inputs:
                raise FileNotFoundError(f"Frozen prompt, ZIP, or extracted inputs missing for {task}")
            expected = {p.relative_to(case / "input").as_posix(): sha256(p.read_bytes()) for p in inputs}
            with ZipFile(archive) as zf:
                members = {name: sha256(zf.read(name)) for name in zf.namelist() if not name.endswith("/")}
            if members != expected:
                raise ValueError(f"Frozen ZIP and extracted input tree differ for {task}")
            phase2 = case / "TASK_PHASE2.md" if task == "T4" else None
            for run_number in run_numbers:
                workspace = VM_ROOT / task / product / f"Run-{run_number:02d}"
                slot = {
                    "task": task,
                    "product": product,
                    "run_number": run_number,
                    "workspace": str(workspace),
                    "prompt": {"source": str(prompt), "target": str(workspace / "TASK.md"), "sha256": sha256(prompt.read_bytes())},
                    "archive": {"source": str(archive), "target": str(workspace / "input.zip"), "sha256": sha256(archive.read_bytes())},
                    "inputs": [
                        {"source": str(p), "target": str(workspace / "input" / PureWindowsPath(*PurePosixPath(p.relative_to(case / "input").as_posix()).parts)), "sha256": sha256(p.read_bytes())}
                        for p in inputs
                    ],
                    "status": "planned",
                }
                if phase2:
                    slot["phase2"] = {"source": str(phase2), "target": str(workspace / "TASK_PHASE2.md"), "sha256": sha256(phase2.read_bytes())}
                slots.append(slot)
    return slots


def main() -> int:
    slots = prepare_slots()
    batch_id = "ranking-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    manifest_path = ARCHIVE / f"{batch_id}.json"
    data = {
        "batch_id": batch_id,
        "status": "transferring",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "method": "VMware Guest Operations CopyFileFromHostToGuest",
        "vmx": str(VMX),
        "layout": r"C:\eval\<Task>\<Product>\Run-<NN>",
        "target_valid_runs_per_product_task": 3,
        "scope": "Core ranking: Codex, DSH, WorkBuddy; separate overall-product observations: Doubao, Yuanbao.",
        "slots": slots,
    }
    save(manifest_path, data)
    try:
        guest = load_guest_class()(str(VMX))
        created: set[str] = set()

        def mkdir(path: PureWindowsPath) -> None:
            value = str(path)
            if value not in created:
                guest.call("createDirectoryInGuest", path)
                created.add(value)

        for slot in slots:
            workspace = PureWindowsPath(slot["workspace"])
            mkdir(VM_ROOT / slot["task"])
            mkdir(VM_ROOT / slot["task"] / slot["product"])
            mkdir(workspace)
            mkdir(workspace / "input")
            mkdir(workspace / "output")
            for item in (slot["prompt"], slot["archive"], *slot["inputs"]):
                target = PureWindowsPath(item["target"])
                if target.parent != workspace and target.parent != workspace / "input":
                    mkdir(target.parent)
                guest.call("CopyFileFromHostToGuest", item["source"], target)
            if "phase2" in slot:
                guest.call("CopyFileFromHostToGuest", slot["phase2"]["source"], PureWindowsPath(slot["phase2"]["target"]))
            slot["status"] = "copied_unverified"
            save(manifest_path, data)
            print(f"{slot['task']} / {slot['product']} / Run-{slot['run_number']:02d}: copied", flush=True)
        data["status"] = "copied_unverified"
        save(manifest_path, data)
        print(f"manifest: {manifest_path}", flush=True)
        return 0
    except Exception as error:
        data["status"] = "partial_transfer"
        data["error"] = str(error)
        save(manifest_path, data)
        raise


if __name__ == "__main__":
    raise SystemExit(main())
