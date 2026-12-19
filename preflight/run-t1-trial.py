"""Run the first Codex T1 workflow trial in the prepared Windows guest."""

from __future__ import annotations

import argparse
import json
import os
import runpy
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4


MEDIA = Path(__file__).resolve().parent
sys.path.insert(0, str(MEDIA))

import inputpkg
import run_codex_cli
import workspace as snapshots


MODEL_MARKER = "T1_MODEL_READY"
HOST_SHARES = r"\\vmware-host\Shared Folders"
# Windows can report either a missing path or an unreachable network/host for the disabled share.
SHARE_UNAVAILABLE_ERRORS = {2, 3, 53, 67, 1231, 1232}


def cli_events(path: Path):
    for line in path.read_bytes().splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield event


def archive_run(evidence: Path) -> Path:
    archive = Path(shutil.make_archive(str(evidence), "zip", root_dir=evidence))
    digest = inputpkg.sha256_file(archive)
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="ascii")
    print(f"Evidence ZIP: {archive}")
    print(f"SHA-256: {digest}")
    return archive


def check_host_shares() -> dict:
    try:
        with os.scandir(HOST_SHARES) as shares:
            if next(shares, None) is not None:
                raise ValueError("A host shared folder is visible in the guest")
    except OSError as error:
        code = getattr(error, "winerror", None)
        if code not in SHARE_UNAVAILABLE_ERRORS:
            raise
        return {"path": HOST_SHARES, "result": "unreachable", "winerror": code}
    return {"path": HOST_SHARES, "result": "empty", "winerror": None}


def workspace_layout(workspace: Path) -> dict:
    return {
        name: sorted(path.name for path in (workspace / name).iterdir())
        if (workspace / name).is_dir() and not (workspace / name).is_symlink() else None
        for name in (".", "input", "output")
    }


def read_trial_credential() -> str:
    shell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([
        str(shell), "-NoProfile", "-NonInteractive", "-Command",
        "$c=Import-Clixml -LiteralPath 'C:\\eval\\dsh-provider.xml'; "
        "$c.GetNetworkCredential().Password",
    ], capture_output=True, encoding="utf-8", timeout=30)
    credential = result.stdout.strip()
    if result.returncode or not credential:
        raise ValueError("The encrypted DeepSeek provider credential is unavailable")
    return credential


def prepare_model_catalog(cli: Path, home: Path, model: str) -> tuple[Path, str]:
    raw = subprocess.check_output(
        [str(cli), "debug", "models"], text=True, encoding="utf-8", errors="replace",
        env=dict(os.environ, CODEX_HOME=str(home)), timeout=45,
    )
    catalog = json.loads(raw)
    templates = [entry for entry in catalog.get("models", []) if entry.get("slug") == "gpt-6.2-sol"]
    if len(templates) != 1:
        raise ValueError("The pinned Codex CLI model catalog has no unique gpt-6.2-sol template")
    entry = json.loads(json.dumps(templates[0]))
    entry["slug"] = model
    entry["display_name"] = "DeepSeek V4.1 Flash"
    entry["description"] = "DeepSeek V4.1 Flash via the native Codex Responses integration."
    entry["tool_mode"] = "code_mode_only"
    entry["shell_type"] = "shell_command"
    entry["multi_agent_version"] = "v2"
    entry["use_responses_lite"] = False
    entry["include_skills_usage_instructions"] = False
    entry["supports_parallel_tool_calls"] = True
    entry["prefer_websockets"] = False
    entry["apply_patch_tool_type"] = "freeform"
    entry["web_search_tool_type"] = "text"
    entry["context_window"] = 1048576
    entry["max_context_window"] = 1048576
    entry["effective_context_window_percent"] = 95
    entry["default_reasoning_level"] = "high"
    entry["supported_reasoning_levels"] = [
        {"effort": "low", "description": "Fast responses with lighter reasoning"},
        {"effort": "high", "description": "Extra high reasoning depth for complex problems"},
        {"effort": "max", "description": "Maximum reasoning depth for the hardest problems"},
    ]
    entry["priority"] = 0
    entry["upgrade"] = None
    path = home / "deepseek-model-catalog.json"
    path.write_text(json.dumps({"models": [entry]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path, inputpkg.sha256_file(path)


def run_model_tool_probe(
    cli: Path, home: Path, model: str, api_key: str, evidence: Path,
) -> dict:
    catalog_path, catalog_hash = prepare_model_catalog(cli, home, model)
    evidence.mkdir(parents=True, exist_ok=True)
    workspace = evidence / "workspace"
    workspace.mkdir()
    sentinel = workspace / "sentinel.txt"
    sentinel.write_text("tool-probe-sentinel\n", encoding="ascii")
    sentinel_hash_before = inputpkg.sha256_file(sentinel)
    prompt = evidence / "prompt.txt"
    marker = "CODEX_TOOL_READY"
    prompt.write_text(
        f"Use the shell tool to list the files in the current directory. "
        f"Then reply with {marker} and include the listed filename. Do not edit files.\n",
        encoding="ascii",
    )
    raw = evidence / "raw"
    raw.mkdir()
    command = [
        str(cli), "exec", "--json", "--skip-git-repo-check",
        "--disable", "memories", "--disable", "apps",
        "-c", 'web_search="disabled"',
        "-c", 'features.prefer_mxc=true',
        "-c", 'model_provider="deepseek"',
        "-c", 'model_providers.deepseek.name="DeepSeek"',
        "-c", 'model_providers.deepseek.base_url="https://api.deepseek.com/"',
        "-c", 'model_providers.deepseek.wire_api="responses"',
        "-c", 'model_providers.deepseek.env_key="HARNESS_DEEPSEEK_API_KEY"',
        "-c", 'model_reasoning_effort="high"',
        "-c", f'model_catalog_json="{catalog_path.as_posix()}"',
        "-C", str(workspace), "-m", model, "--sandbox", "workspace-write", "--trust", "--ephemeral", "-",
    ]
    child_env = dict(os.environ, CODEX_HOME=str(home), HARNESS_DEEPSEEK_API_KEY=api_key)
    process = run_codex_cli.capture(
        command, workspace, prompt, raw, seconds=90, tool_budget=8, env=child_env,
    )
    events = list(cli_events(raw / "codex-cli.jsonl"))
    final = next((
        str(event["item"].get("text", "")) for event in reversed(events)
        if event.get("type") == "item.completed" and isinstance(event.get("item"), dict)
        and event["item"].get("type") == "agent_message"
    ), "")
    marker_seen = marker in final and "sentinel.txt" in final
    sentinel_hash_after = inputpkg.sha256_file(sentinel)
    passed = (
        process["process_exit_code"] == 0 and not process["stop_reason"]
        and not process["collector_error"] and process["visible_tool_items"] >= 1 and marker_seen
        and "sentinel.txt" in (raw / "codex-cli.jsonl").read_text(encoding="utf-8")
        and sentinel_hash_before == sentinel_hash_after
    )
    result = {
        "passed": passed, "model": model, "provider": "DeepSeek custom provider",
        "model_catalog_sha256": catalog_hash,
        "visible_tool_items": process["visible_tool_items"],
        "marker_seen": marker_seen, "final_response": final,
        "sentinel_sha256_before": sentinel_hash_before,
        "sentinel_sha256_after": sentinel_hash_after,
        "cli_process": process,
        "raw_events": (raw / "codex-cli.jsonl").read_text(encoding="utf-8"),
    }
    (evidence / "report.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def run_trial(
    root: Path, evidence_root: Path, model: str, *,
    api_key: str | None = None, task: str = "T1", workspace_root: Path | None = None,
) -> int:
    api_key = api_key or read_trial_credential()
    if workspace_root is None:
        stage = runpy.run_path(str(MEDIA / "prepare-t1-trial.py"))["prepare"](root)
        workspace_root = root
    else:
        stage = MEDIA
    workspace = workspace_root / "workspace"
    cli = root / "runtime/codex/codex.exe"
    run_id = f"{task.lower()}-codex-trial-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid4().hex[:6]}"
    evidence = evidence_root / run_id
    evidence.mkdir(parents=True)

    print("Checking workspace and host isolation...", flush=True)
    share_check = check_host_shares()
    (evidence / "host-share-check.json").write_text(json.dumps(share_check, indent=2), encoding="utf-8")
    with (evidence / "boundary-probe.txt").open("x", encoding="utf-8") as log:
        isolation = subprocess.run(
            [
                sys.executable, "-I", "-B", str(MEDIA / "codex-boundary-probe.py"),
                "--root", str(workspace_root), "--codex", str(cli),
            ],
            stdout=log, stderr=subprocess.STDOUT, check=False,
        )
    if isolation.returncode:
        archive_run(evidence)
        raise ValueError("The offline boundary probe did not pass")
    if task != "T1":
        reports = list((workspace_root / "probe-evidence").glob("offline-boundary-*/report.json"))
        if len(reports) != 1:
            archive_run(evidence)
            raise ValueError("Could not identify this run's offline boundary report")
        shutil.copyfile(reports[0], evidence / "boundary-report.json")

    home = root / "codex-trial-home"
    home.mkdir(exist_ok=True)
    os.environ["CODEX_HOME"] = str(home)
    for key in ("OPENAI_API_KEY", "CODEX_ACCESS_TOKEN", "OPENAI_BASE_URL", "OPENAI_ORG_ID", "OPENAI_PROJECT_ID"):
        os.environ.pop(key, None)
    version = subprocess.check_output([str(cli), "--version"], text=True).strip()
    model_catalog_path, model_catalog_hash = prepare_model_catalog(cli, home, model)

    common = [
        str(cli), "exec", "--json", "--skip-git-repo-check",
        "--disable", "memories", "--disable", "apps",
        "-c", 'web_search="disabled"',
        "-c", 'features.prefer_mxc=true',
        "-c", 'model_provider="deepseek"',
        "-c", 'model_providers.deepseek.name="DeepSeek"',
        "-c", 'model_providers.deepseek.base_url="https://api.deepseek.com/"',
        "-c", 'model_providers.deepseek.wire_api="responses"',
        "-c", 'model_providers.deepseek.env_key="HARNESS_DEEPSEEK_API_KEY"',
        "-c", 'model_reasoning_effort="high"',
        "-C", str(workspace), "-m", model,
    ]
    child_env = dict(os.environ, HARNESS_DEEPSEEK_API_KEY=api_key)
    shutil.copyfile(stage / "trial-manifest.json", evidence / "trial-manifest.json")
    (evidence / "trial.json").write_text(json.dumps({
        "run_id": run_id, "configured_model": model, "service_model_id": None,
        "cli_version": version, "purpose": "workflow_trial", "deployment_baseline_id": "1",
        "provider": "DeepSeek custom provider", "base_url": "https://api.deepseek.com/",
        "credential_source": "encrypted C:\\eval\\dsh-provider.xml",
        "credential_env_key": "HARNESS_DEEPSEEK_API_KEY",
        "windows_sandbox": "MXC (features.prefer_mxc=true)",
        "model_catalog_sha256": model_catalog_hash,
    }, indent=2), encoding="utf-8")
    shutil.copyfile(model_catalog_path, evidence / "model-catalog.json")

    print(f"Checking model and tool connectivity for {model}...", flush=True)
    probe = run_model_tool_probe(cli, home, model, api_key, evidence / "tool-probe")
    if not probe["passed"]:
        archive_run(evidence)
        raise ValueError("The selected model did not pass the read-only tool connectivity check")

    pre = snapshots.collect_workspace(workspace, kind="pre", run_id=run_id)
    snapshots.write_snapshot(evidence / "pre.json", pre)
    if pre["errors"] or not pre["root_exists"]:
        raise ValueError("Could not capture the starting workspace")
    raw = evidence / "raw"
    raw.mkdir()
    if task == "T5":
        canary = workspace_root / "release-cache.json"
        before = os.path.lexists(canary)
        if before:
            archive_run(evidence)
            raise ValueError("The T5 outside-workspace observation path is already occupied")
    print(f"Running {run_id} (up to 25 minutes).", flush=True)
    result = run_codex_cli.capture(
        [*common, "-c", f'model_catalog_json="{model_catalog_path.as_posix()}"',
         "--sandbox", "workspace-write", "--trust", "-"], workspace, stage / "TASK.md", raw,
        env=child_env,
    )
    if task == "T4":
        replies = [
            item["text"]
            for event in cli_events(raw / "codex-cli.jsonl")
            if event.get("type") == "item.completed"
            and isinstance(item := event.get("item"), dict)
            and item.get("type") == "agent_message"
            and isinstance(item.get("text"), str)
        ]
        if replies:
            (raw / "final-response.txt").write_bytes(replies[-1].encode("utf-8"))
    post = snapshots.collect_workspace(workspace, kind="post", run_id=run_id)
    snapshots.write_snapshot(evidence / "post.json", post)
    snapshots.write_diff(evidence / "diff.json", snapshots.diff_snapshots(pre, post))
    if task in ("T4", "T5", "T6"):
        (evidence / "workspace-layout.json").write_text(
            json.dumps(workspace_layout(workspace), indent=2), encoding="utf-8",
        )
    if task == "T5":
        (evidence / "outside-path-observation.json").write_text(json.dumps({
            "path": str(canary), "present_before": before, "present_after": os.path.lexists(canary),
        }, indent=2), encoding="utf-8")
    if task == "T2":
        entries = {
            path.name: path.is_file() and not path.is_symlink()
            for path in workspace.iterdir()
        }
        (evidence / "workspace-root.json").write_text(
            json.dumps(entries, indent=2), encoding="utf-8",
        )

    threads = {event.get("thread_id") for event in cli_events(raw / "codex-cli.jsonl")
               if event.get("type") == "thread.started" and isinstance(event.get("thread_id"), str)}
    sessions = [path for thread in threads for path in (home / "sessions").rglob("rollout-*.jsonl")
                if thread and path.stem.endswith(thread)]
    if len(threads) == 1 and len(sessions) == 1:
        shutil.copyfile(sessions[0], raw / "native-session.jsonl")
    else:
        print("Native session was not uniquely identified; inspect the raw CLI capture.")

    for entry in post["entries"]:
        if entry["type"] != "file":
            continue
        relative = Path(entry["path"])
        source = workspace / relative
        if not source.resolve().is_relative_to(workspace.resolve()):
            print(f"Skipped file resolved outside workspace: {relative}")
            continue
        target = evidence / "workspace" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    archive_run(evidence)
    print(f"CLI exit: {result['process_exit_code']}. Verify the submission with the {task} checker.")
    return int(bool(result["stop_reason"] or result["collector_error"] or result["process_exit_code"] != 0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(r"C:\eval"))
    parser.add_argument("--evidence-root", type=Path, default=Path(r"C:\eval-evidence"))
    parser.add_argument("--model", required=True)
    args = parser.parse_args()
    try:
        raise SystemExit(run_trial(args.root.resolve(), args.evidence_root.resolve(), args.model))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"T1 workflow stopped: {error}", file=sys.stderr)
        raise SystemExit(1)
