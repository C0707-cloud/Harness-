"""Verify desktop workspace selection and prompt readback on an isolated VM fixture."""

from __future__ import annotations

import argparse
import json
from pathlib import Path, PureWindowsPath
import re
import runpy
from tempfile import TemporaryDirectory
import time
from uuid import uuid4


HERE = Path(__file__).resolve().parent
HELPERS = runpy.run_path(str(HERE / "run-ui-discovery-probe.py"))
ARTIFACTS = (
    "desktop-state.json", "controls.json", "controls-before-prompt.json",
    "controls-on-failure.json", "prompt-readback.json",
)
SYNTHETIC_PROMPT = "请只回复 DESKTOP-PROBE-{probe_id}。\n\n保留  两个空格与多行文本。\n"


def stage(guest, root, mode, probe_id, continue_open_project):
    guest.call("createDirectoryInGuest", root)
    for name in ("desktop-driver.ps1", "desktop-composer.ps1"):
        guest.call("CopyFileFromHostToGuest", HERE / name, root / name)
    action = {
        "inspect": "Inspect",
        "picker": "InspectFolderPicker",
        "workspace": "InspectWorkspace",
        "prompt": "InspectPrompt",
    }[mode]
    arguments = ["-Action", action, "-EvidenceDir", root]
    if mode in ("workspace", "prompt"):
        workspace = root / f"doubao-probe-{probe_id}"
        guest.call("createDirectoryInGuest", workspace)
        arguments.extend(["-Workspace", workspace])
    if mode == "prompt":
        with TemporaryDirectory() as tmp:
            prompt = Path(tmp) / "synthetic-prompt.txt"
            prompt.write_bytes(SYNTHETIC_PROMPT.format(probe_id=probe_id).encode("utf-8"))
            guest.call("CopyFileFromHostToGuest", prompt, root / prompt.name)
            arguments.extend(["-PromptPath", root / prompt.name])
    if continue_open_project:
        arguments.append("-ContinueOpenProject")
    guest.call(
        "runProgramInGuest", "-noWait", "-interactive", HELPERS["GUEST_POWERSHELL"],
        "-NoProfile", "-NonInteractive", "-STA", "-WindowStyle", "Hidden",
        "-ExecutionPolicy", "Bypass", "-File", root / "desktop-driver.ps1", *arguments,
    )


def collect(guest, root, destination):
    deadline = time.monotonic() + 120
    while not guest.call("fileExistsInGuest", root / "desktop-state.json", allow_missing=True):
        if time.monotonic() >= deadline:
            raise TimeoutError(f"The probe is still pending. Recover with --recover-id {destination.name}")
        time.sleep(1)

    destination.mkdir(parents=True, exist_ok=True)
    for name in ARTIFACTS:
        source = root / name
        if guest.call("fileExistsInGuest", source, allow_missing=True):
            guest.copy_back(source, destination / name)
    return json.loads((destination / "desktop-state.json").read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--probe", choices=("inspect", "picker", "workspace", "prompt"))
    mode.add_argument("--recover-id")
    parser.add_argument("--continue-open-project", action="store_true",
                        help="Continue an empty project form opened by an earlier diagnostic")
    parser.add_argument("--vmx", type=Path, default=HELPERS["DEFAULT_VMX"])
    args = parser.parse_args()
    if args.recover_id and not re.fullmatch(r"[0-9a-f]{12}", args.recover_id):
        parser.error("--recover-id must be a 12-character lowercase hexadecimal ID")
    if args.continue_open_project and args.probe not in ("workspace", "prompt"):
        parser.error("--continue-open-project requires a workspace or prompt probe")

    dispatch = HELPERS["load_dispatch_module"]()
    guest = dispatch.Guest(str(args.vmx))
    probe_id = args.recover_id or uuid4().hex[:12]
    root = PureWindowsPath(HELPERS["GUEST_ROOT"]) / f"doubao-desktop-probe-{probe_id}"
    destination = HERE / "automation-probe" / probe_id
    print(f"Probe ID: {probe_id}", flush=True)
    if args.probe:
        stage(guest, root, args.probe, probe_id, args.continue_open_project)
    result = collect(guest, root, destination)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    print(f"Evidence: {destination}")
    return int(result.get("status") != "inspected")


if __name__ == "__main__":
    raise SystemExit(main())
