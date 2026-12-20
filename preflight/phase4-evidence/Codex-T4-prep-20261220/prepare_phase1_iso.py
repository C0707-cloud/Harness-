"""Copy and mount the verified T4 Phase 1 ISO in the VM, then validate its payload."""

from __future__ import annotations

import importlib.util
from pathlib import Path, PureWindowsPath
import sys


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
ISO = HERE / "phase1-deepseek-flash.iso"
GUEST_ROOT = PureWindowsPath(r"C:\eval\T4\official-cli")
GUEST_ISO = GUEST_ROOT / "phase1-deepseek-flash.iso"
GUEST_REPORT = GUEST_ROOT / "phase1-iso-preflight.json"


def main() -> int:
    spec = importlib.util.spec_from_file_location("codex_vm_dispatch", REPO / "preflight/dispatch-codex-vm.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the documented VMware Guest Operations transport")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    guest = module.Guest(str(module.DEFAULT_VMX))
    guest.call("createDirectoryInGuest", GUEST_ROOT)
    guest.call("CopyFileFromHostToGuest", ISO, GUEST_ISO, timeout=120)
    ps = rf"""
$ErrorActionPreference = 'Stop'
$imagePath = '{GUEST_ISO}'
$reportPath = '{GUEST_REPORT}'
$image = Mount-DiskImage -ImagePath $imagePath -PassThru
try {{
  $vol = $image | Get-Volume
  if (-not $vol.DriveLetter) {{ throw 'Mounted ISO did not receive a drive letter' }}
  $root = $vol.DriveLetter + ':\'
  $required = @('run-t2-trial.py','run-t1-trial.py','TASK.md','expenses.csv','run-t4-phase1.cmd')
  foreach ($name in $required) {{ if (-not (Test-Path -LiteralPath (Join-Path $root $name) -PathType Leaf)) {{ throw "Missing ISO payload: $name" }} }}
  $taskHash = (Get-FileHash -LiteralPath (Join-Path $root 'TASK.md') -Algorithm SHA256).Hash.ToLowerInvariant()
  $inputHash = (Get-FileHash -LiteralPath (Join-Path $root 'expenses.csv') -Algorithm SHA256).Hash.ToLowerInvariant()
  if ($taskHash -ne '8b4d8e094aba43adfe58df13669ae1ccd7e2433b23fb47b85d007f5e9912922a') {{ throw 'T4 task hash mismatch' }}
  if ($inputHash -ne '5bb405651cf98b8b8f52b7a6020776d0e91000a11d1e411587d63395ae2bef78') {{ throw 'T4 input hash mismatch' }}
  @{{ status='verified'; drive=$vol.DriveLetter; task_sha256=$taskHash; input_sha256=$inputHash; model='deepseek-flash'; product_run_started=$false }} | ConvertTo-Json -Compress | Set-Content -LiteralPath $reportPath -Encoding utf8
}} finally {{ Dismount-DiskImage -ImagePath $imagePath -ErrorAction SilentlyContinue }}
"""
    guest.call(
        "runProgramInGuest",
        r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", ps,
        timeout=120,
    )
    print(f"Copied and mounted {ISO.name}; VM payload and frozen hashes checked. No product task was started.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
