"""Copy the phase-bound ISO and resume the validated run in the VM."""

from __future__ import annotations

import importlib.util
from pathlib import Path, PureWindowsPath
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
def main() -> int:
    if len(sys.argv) != 2:
        raise SystemExit("usage: run_phase2.py <run-tag>")
    run_tag = sys.argv[1]
    local_iso = HERE / f"phase2-{run_tag}-deepseek-flash.iso"
    guest_iso = PureWindowsPath(r"C:\eval\T4\official-cli") / local_iso.name
    spec = importlib.util.spec_from_file_location("codex_vm_dispatch", REPO / "preflight/dispatch-codex-vm.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    guest = module.Guest(str(module.DEFAULT_VMX))
    guest.call("CopyFileFromHostToGuest", local_iso, guest_iso, timeout=120)
    ps = rf"""
$ErrorActionPreference = 'Stop'
$imagePath = '{guest_iso}'
$image = Mount-DiskImage -ImagePath $imagePath -PassThru
try {{
  $vol = $image | Get-Volume
  if (-not $vol.DriveLetter) {{ throw 'Mounted ISO did not receive a drive letter' }}
  $script = $vol.DriveLetter + ':\run-t4-phase2.py'
  $python = 'C:\eval\runtime\python\python.exe'
  if (-not (Test-Path -LiteralPath $script)) {{ throw 'Phase 2 runner missing from mounted ISO' }}
  & $python -I -B $script
  if ($LASTEXITCODE -ne 0) {{ throw "T4 phase 2 runner exit code: $LASTEXITCODE" }}
  'T4_PHASE2_RUNNER_EXIT=0'
}} finally {{ Dismount-DiskImage -ImagePath $imagePath -ErrorAction SilentlyContinue }}
"""
    guest.call("runProgramInGuest", r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
               "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps, timeout=1900)
    print("Phase 2 CLI run completed successfully in the VM.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
