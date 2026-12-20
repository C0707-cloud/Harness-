"""Launch one official T4 phase 1 CLI run from the verified guest ISO."""

from __future__ import annotations

import importlib.util
from pathlib import Path, PureWindowsPath
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ISO = PureWindowsPath(r"C:\eval\T4\official-cli\phase1-deepseek-flash.iso")


def main() -> int:
    spec = importlib.util.spec_from_file_location("codex_vm_dispatch", REPO / "preflight/dispatch-codex-vm.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    guest = module.Guest(str(module.DEFAULT_VMX))
    ps = rf"""
$ErrorActionPreference = 'Stop'
$imagePath = '{ISO}'
$image = Mount-DiskImage -ImagePath $imagePath -PassThru
try {{
  $vol = $image | Get-Volume
  if (-not $vol.DriveLetter) {{ throw 'Mounted ISO did not receive a drive letter' }}
  $script = $vol.DriveLetter + ':\run-t2-trial.py'
  $python = 'C:\eval\runtime\python\python.exe'
  if (-not (Test-Path -LiteralPath $script)) {{ throw 'Runner missing from mounted ISO' }}
  & $python -I -B $script --task T4 --model deepseek-flash
  if ($LASTEXITCODE -ne 0) {{ throw "T4 phase 1 runner exit code: $LASTEXITCODE" }}
  'T4_PHASE1_RUNNER_EXIT=0'
}} finally {{ Dismount-DiskImage -ImagePath $imagePath -ErrorAction SilentlyContinue }}
"""
    guest.call(
        "runProgramInGuest",
        r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps,
        timeout=1900,
    )
    print("Phase 1 CLI run completed successfully in the VM.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
