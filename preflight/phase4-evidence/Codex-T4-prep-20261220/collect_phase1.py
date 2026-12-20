"""Package and retrieve the completed T4 Phase 1 evidence."""

from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path, PureWindowsPath
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: collect_phase1.py <run-id>")
    run_id = sys.argv[1]
    guest_archive = PureWindowsPath(r"C:\eval-t4-evidence") / f"{run_id}.zip"
    local_archive = HERE / f"{run_id}.zip"
    spec = importlib.util.spec_from_file_location("codex_vm_dispatch", REPO / "preflight/dispatch-codex-vm.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    guest = module.Guest(str(module.DEFAULT_VMX))
    guest.copy_back(guest_archive, local_archive, timeout=120)
    digest = hashlib.sha256(local_archive.read_bytes()).hexdigest()
    sidecar = local_archive.with_suffix(local_archive.suffix + ".sha256")
    sidecar.write_text(f"{digest}  {local_archive.name}\n", encoding="ascii")
    print(f"Retrieved {local_archive.name}; sha256={digest}; bytes={local_archive.stat().st_size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
