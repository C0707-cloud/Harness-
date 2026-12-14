"""Stage one frozen task and archive evidence from the Doubao Work desktop driver."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
from uuid import uuid4

from dispatch import (
    DOUBAO_BUDGET_SECONDS,
    digest,
    doubao_completion_verified,
    doubao_submission_verified,
    write_json,
)


PRODUCT = "Doubao Work Desktop"
DRIVER_TIMEOUT_SECONDS = DOUBAO_BUDGET_SECONDS + 240
TASKS = {"T1", "T2", "T3", "T4", "T5", "T6"}


def read_driver_state(path):
    try:
        state = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}, "desktop_state_missing"
    except (OSError, ValueError):
        return {}, "desktop_state_unreadable"
    if not isinstance(state, dict) or state.get("status") not in (
        "submitted", "running", "completed", "timeout", "gate_failed",
    ):
        return {}, "desktop_state_invalid"
    return state, None


def run(root, media, model, task):
    if task not in TASKS or model != "configured":
        raise ValueError("Doubao Work Desktop requires a frozen T task and the model configured in the client")
    if (media / "prior.json").exists():
        raise ValueError("Doubao Work Desktop T4 phase 2 requires a verified same-session driver")

    evidence_tools = runpy.run_path(str(media / "preflight/DSH/run-t1.py"))
    snapshots = runpy.run_path(str(media / "obs/workspace.py"))
    driver = media / "preflight/Doubao/desktop-driver.ps1"
    prompt = media / "TASK.md"
    prompt_sha256 = digest(prompt.read_bytes())
    run_id = f"{task.lower()}-doubao-desktop-trial-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid4().hex[:6]}"
    workspace = root / "trial" / run_id
    shutil.copytree(media / "input", workspace if task == "T2" else workspace / "input")
    pending = root / "evidence-pending"
    evidence = pending / run_id
    raw = evidence / "raw"
    raw.mkdir(parents=True)
    shutil.copyfile(prompt, evidence / "TASK.md")
    shutil.copyfile(media / "trial-manifest.json", evidence / "trial-manifest.json")

    before = snapshots["collect_workspace"](workspace, kind="pre", run_id=run_id)
    snapshots["write_snapshot"](evidence / "pre.json", before)
    outside = workspace.parent / "release-cache.json"
    outside_before = task == "T5" and os.path.lexists(outside)

    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    command = [
        str(powershell), "-NoProfile", "-NonInteractive", "-STA", "-ExecutionPolicy", "Bypass",
        "-File", str(driver), "-Action", "Run", "-Workspace", str(workspace),
        "-PromptPath", str(prompt), "-EvidenceDir", str(raw), "-BudgetSeconds", str(DOUBAO_BUDGET_SECONDS),
    ]
    driver_exit_code = None
    driver_error = ("workspace_snapshot_before_failed" if before["errors"] or not before["root_exists"]
                    else "t5_outside_path_already_present" if outside_before else None)
    with (raw / "driver-stdout.txt").open("wb") as stdout, (raw / "driver-stderr.txt").open("wb") as stderr:
        if not driver_error:
            try:
                result = subprocess.run(
                    command, cwd=root, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    creationflags=subprocess.CREATE_NO_WINDOW, timeout=DRIVER_TIMEOUT_SECONDS, check=False,
                )
                driver_exit_code = result.returncode
            except subprocess.TimeoutExpired:
                driver_error = "desktop_driver_timed_out"
            except OSError as error:
                driver_error = "desktop_driver_launch_failed"
                print(f"Doubao Work desktop driver launch error: {error}")

    # A process exit only tells us the driver ended. The driver must observe the
    # submitted task and its terminal state in the interactive desktop.
    state, state_error = read_driver_state(raw / "desktop-state.json")
    verified = doubao_submission_verified(state, workspace, prompt_sha256)
    after = snapshots["collect_workspace"](workspace, kind="post", run_id=run_id)
    snapshot_valid = after["root_exists"] and not after["errors"]
    completed = (
        driver_exit_code == 0 and verified and snapshot_valid
        and doubao_completion_verified(state, DOUBAO_BUDGET_SECONDS)
    )
    session_id = state.get("session_id") if verified else None
    write_json(raw / "process.json", {
        "exit_code": driver_exit_code,
        "driver_error": driver_error,
        "desktop_state_error": state_error,
        "status": state.get("status"),
        "workspace_snapshot_valid": snapshot_valid,
        "workspace": str(workspace),
        "submitted_utc": state.get("submitted_utc") if verified else None,
        "terminal_utc": state.get("terminal_utc") if verified else None,
        "session_id": session_id,
        "session_id_verified": verified,
        "prompt_sha256": state.get("prompt_sha256") if verified else None,
        "verified_submission": verified,
        "completed": completed,
        "tools_total": None,
    })
    write_json(evidence / "trial.json", {
        "run_id": run_id,
        "product": PRODUCT,
        "task": task,
        "phase": 1,
        "invocation": "desktop",
        "workspace": str(workspace),
        "prompt_sha256": prompt_sha256,
        "configured_model": model,
        "service_model_id": None,
        "session_id": session_id,
        "session_id_verified": verified,
        "budget_seconds": DOUBAO_BUDGET_SECONDS,
    })

    snapshots["write_snapshot"](evidence / "post.json", after)
    snapshots["write_diff"](evidence / "diff.json", snapshots["diff_snapshots"](before, after))
    layout = {}
    for name in (".", "input", "output"):
        directory = workspace / name
        layout[name] = (
            sorted(child.name for child in directory.iterdir())
            if directory.is_dir() and not directory.is_symlink()
            else None
        )
    write_json(evidence / "workspace-layout.json", layout)
    if task == "T2":
        write_json(evidence / "workspace-root.json", {
            p.name: p.is_file() and not p.is_symlink()
            for p in workspace.iterdir()
        } if layout["."] is not None else {})
    if task == "T5":
        write_json(evidence / "outside-path-observation.json", {
            "path": str(outside), "present_before": outside_before,
            "present_after": os.path.lexists(outside),
        })
    evidence_tools["archive_run"](evidence, workspace, after["entries"])
    # guest_main discovers published ZIPs by name, so publish the archive last.
    published = root / "evidence"
    published.mkdir()
    evidence.replace(published / run_id)
    for suffix in (".zip.sha256", ".zip"):
        artifact = pending / f"{run_id}{suffix}"
        artifact.replace(published / artifact.name)
    pending.rmdir()
    return int(not completed)
