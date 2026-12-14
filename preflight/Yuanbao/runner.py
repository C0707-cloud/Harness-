"""Prepare Yuanbao runs and collect their replies for independent checking."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
from uuid import uuid4
from zipfile import ZipFile


REPO = Path(__file__).resolve().parents[2]
RUNS = Path(__file__).resolve().parent / "runs"
TASKS = ("T1", "T3", "T4", "T6")
PRODUCT = "Yuanbao Expert"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def package_members(task):
    archive = REPO / "cases" / task / "input.zip"
    with ZipFile(archive) as bundle:
        members = {}
        for entry in bundle.infolist():
            if entry.is_dir():
                continue
            path = PurePosixPath(entry.filename)
            if (
                path.is_absolute()
                or ".." in path.parts
                or not path.parts
                or path.as_posix() != entry.filename
                or "\\" in entry.filename
                or ":" in entry.filename
            ):
                raise ValueError(f"Unsafe input path in {archive.name}: {entry.filename}")
            if entry.filename in members:
                raise ValueError(f"Duplicate input path in {archive.name}: {entry.filename}")
            members[entry.filename] = bundle.read(entry)
    if not members:
        raise ValueError(f"No input files found in {archive}")
    if task == "T1":
        manifest = json.loads((REPO / "cases/T1/eval/input_manifest.json").read_text(encoding="utf-8"))
        if digest(archive.read_bytes()) != manifest["zip_sha256"]:
            raise ValueError("T1 input.zip differs from the frozen manifest")
        if content_hash(members) != manifest["content_hash"]:
            raise ValueError("T1 input files differ from the frozen content hash")
    return archive, members


def content_hash(members):
    hasher = hashlib.sha256()
    for name, data in sorted(members.items()):
        hasher.update(name.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(data)
    return hasher.hexdigest()


def task_prompt(task, phase):
    name = "TASK_PHASE2.md" if task == "T4" and phase == 2 else "TASK.md"
    return REPO / "cases" / task / name


def prepare(args):
    task, phase = args.task, args.phase
    if task != "T4" and phase != 1:
        raise ValueError("Only T4 has two phases")
    archive, members = package_members(task)
    prompt = task_prompt(task, phase)
    if not prompt.is_file():
        raise ValueError(f"Missing task prompt: {prompt}")
    prior = None
    if task == "T4" and phase == 2:
        if not args.prior_run:
            raise ValueError("T4 phase 2 requires --prior-run from an accepted phase 1")
        prior_dir = run_dir(args.prior_run)
        prior = read_json(prior_dir / "verdict.json")
        prior_ledger = read_json(prior_dir / "run-ledger.json")
        if prior.get("overall_pass") is not True or prior.get("phase") != 1:
            raise ValueError("T4 phase 2 requires an accepted phase 1 verdict")
        if prior_ledger.get("task") != "T4" or prior_ledger.get("phase") != 1:
            raise ValueError("The prior run is not a T4 phase 1 run")
        if not prior_ledger.get("session_reference"):
            raise ValueError("Record T4 phase 1 --session-reference before preparing phase 2")
        if not prior_ledger.get("input", {}).get("upload_confirmed_by_operator"):
            raise ValueError("Confirm the phase 1 input upload before preparing phase 2")
        if prior_ledger.get("phase2"):
            raise ValueError("T4 phase 2 is already staged for this run")
        phase_folder = prior_dir / "phase2"
        if phase_folder.exists():
            raise ValueError("T4 phase 2 directory already exists")
        with tempfile.TemporaryDirectory(prefix=".phase2-", dir=prior_dir) as temporary:
            staging = Path(temporary)
            prompt_copy = staging / prompt.name
            shutil.copyfile(prompt, prompt_copy)
            (staging / "dispatch.txt").write_text(
                f"Continue run {args.prior_run} in the same Yuanbao conversation.\n"
                f"Prompt: {phase_folder / prompt.name}\nDo not upload the input again.\n",
                encoding="utf-8",
            )
            staging.rename(phase_folder)
        prior_ledger["phase2"] = {
            "prepared_at": datetime.now(timezone.utc).isoformat(),
            "prompt": {"file": f"phase2/{prompt.name}", "sha256": digest(prompt.read_bytes())},
            "session_reference": prior_ledger["session_reference"],
            "sent_at": None,
            "finished_at": None,
            "checker": None,
        }
        write_json(prior_dir / "run-ledger.json", prior_ledger)
        print(json.dumps({
            "run_id": args.prior_run,
            "run_dir": str(prior_dir),
            "prompt": str(phase_folder / prompt.name),
            "attachments": None,
            "official_run_eligible": True,
            "note": "Continue in the same Yuanbao conversation. The phase 1 run ID is reused.",
        }, ensure_ascii=False, indent=2))
        return

    exact_file_upload = all("/" not in name for name in members)
    if args.form == "files" and task == "T1" and not args.diagnostic_flat:
        raise ValueError(
            "T1 contains data/ and notes/ subdirectories. Yuanbao's flat file uploads "
            "cannot preserve those paths. Use --diagnostic-flat only for a diagnostic run."
        )

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ").lower()
    run_id = f"{task.lower()}-yuanbao-{timestamp}-{uuid4().hex[:8]}"
    folder = RUNS / run_id
    flattened = {}
    if args.form == "files" and not (task == "T4" and phase == 2):
        for name, data in members.items():
            basename = PurePosixPath(name).name
            if basename.casefold() in {existing.casefold() for existing in flattened}:
                raise ValueError(f"Flat uploads would collide at {basename}")
            flattened[basename] = data

    prompt_sha = digest(prompt.read_bytes())
    paths_preserved = args.form == "zip" or exact_file_upload
    upload_form = "session_continuation" if task == "T4" and phase == 2 else args.form
    eligible = paths_preserved
    with tempfile.TemporaryDirectory(prefix=f".{run_id}-", dir=RUNS) as temporary:
        staging = Path(temporary)
        attachment_dir = staging / "attachments"
        attachment_dir.mkdir()
        shutil.copyfile(archive, staging / "input.zip")
        if args.form == "files":
            for name, data in flattened.items():
                (attachment_dir / name).write_bytes(data)
        elif args.form == "zip":
            shutil.copyfile(archive, attachment_dir / "input.zip")

        prompt_copy = staging / prompt.name
        shutil.copyfile(prompt, prompt_copy)
        attachments_manifest = [
            {"name": path.name, "sha256": digest(path.read_bytes()), "size": path.stat().st_size}
            for path in sorted(attachment_dir.iterdir()) if path.is_file()
        ]
        ledger = {
            "run_id": run_id,
            "product": PRODUCT,
            "task": task,
            "phase": phase,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "form": upload_form,
            "input": {
                "archive_sha256": digest(archive.read_bytes()),
                "content_hash": content_hash(members),
                "member_paths": sorted(members),
                "upload_paths_preserved": paths_preserved,
                "upload_confirmed_by_operator": (
                    prior_ledger["input"]["upload_confirmed_by_operator"] if prior else False
                ),
                "official_run_eligible": eligible,
            },
            "prompt": {"file": prompt_copy.name, "sha256": prompt_sha},
            "attachments": attachments_manifest,
            "prior_run": args.prior_run,
            "session_reference": prior_ledger.get("session_reference") if prior else None,
            "sent_at": None,
            "finished_at": None,
            "termination_reason": None,
            "tool_calls_total": None,
            "tool_calls_unknown": True,
            "protocol_classification": "pending_input_confirmation" if eligible else "diagnostic_input_path_mismatch",
            "phase2": None,
            "evidence": [],
        }
        write_json(staging / "run-ledger.json", ledger)
        (staging / "dispatch.txt").write_text(
            f"Run: {run_id}\nTask: {task} phase {phase}\n"
            f"Prompt: {folder / prompt.name}\nAttachments: {folder / 'attachments'}\n"
            f"Input paths preserved: {paths_preserved}\n"
            "In Yuanbao, choose Expert mode, attach these files, paste the exact prompt, "
            "verify the draft and attachments, then send. Record the session and send time "
            "in run-ledger.json.\n",
            encoding="utf-8",
        )
        staging.rename(folder)
    attachment_dir = folder / "attachments"
    prompt_copy = folder / prompt.name
    print(json.dumps({
        "run_id": run_id,
        "run_dir": str(folder),
        "prompt": str(prompt_copy),
        "attachments": str(attachment_dir),
        "official_run_eligible": eligible,
        "note": None if eligible else "Diagnostic only. Flat attachments lose T1 subdirectory paths.",
    }, ensure_ascii=False, indent=2))


def run_dir(run_id):
    if not re.fullmatch(r"[a-z0-9-]+", run_id):
        raise ValueError("Invalid run ID")
    folder = (RUNS / run_id).resolve()
    if folder.parent != RUNS.resolve():
        raise ValueError("Run ID resolves outside the Yuanbao runs directory")
    if not folder.is_dir():
        raise ValueError(f"Unknown Yuanbao run: {run_id}")
    return folder


def archive_evidence(source, target, folder, evidence):
    data = source.read_bytes()
    if target.exists():
        if target.read_bytes() != data:
            raise ValueError(f"Evidence already exists with different bytes: {target}")
    else:
        shutil.copyfile(source, target)
    item = {"file": str(target.relative_to(folder)), "sha256": digest(data)}
    if item not in evidence:
        evidence.append(item)


def collect(args):
    folder = run_dir(args.run_id)
    ledger = read_json(folder / "run-ledger.json")
    task, phase = ledger["task"], args.phase
    if task != "T4" and phase != 1:
        raise ValueError("Only T4 has two collection phases")
    if task == "T4" and phase == 2:
        if not ledger.get("phase2"):
            raise ValueError("Prepare T4 phase 2 before collecting it")
        if ledger.get("checker", {}).get("overall_pass") is not True:
            raise ValueError("T4 phase 2 requires a passing phase 1 verdict")
    phase_name = f"phase{phase}" if task == "T4" else ""
    evidence = folder / "evidence" / phase_name if phase_name else folder / "evidence"
    evidence.mkdir(parents=True, exist_ok=True)
    response_source = args.response.resolve()
    if not response_source.is_file():
        raise ValueError(f"Response file does not exist: {response_source}")
    response_target = evidence / "response.md"
    archive_evidence(response_source, response_target, folder, ledger["evidence"])

    output_dir = evidence / "attachments"
    output_dir.mkdir(exist_ok=True)
    for source in args.attachment:
        source = source.resolve()
        if not source.is_file():
            raise ValueError(f"Output attachment does not exist: {source}")
        target = output_dir / source.name
        archive_evidence(source, target, folder, ledger["evidence"])

    checker = REPO / "cases" / task / "eval" / "checker.py"
    verdict_path = folder / ("phase2-verdict.json" if task == "T4" and phase == 2 else "verdict.json")
    command = [sys.executable, "-B", str(checker), "--response", str(response_target),
               "--run-id", args.run_id, "--out", str(verdict_path)]
    if task == "T1":
        command += ["--input-dir", str(REPO / "cases/T1/input"), "--product", PRODUCT]
    if task == "T4":
        command += ["--phase", str(phase)]
        if phase == 2:
            command += ["--prior", str(folder / "verdict.json")]
    result = subprocess.run(command, check=False, timeout=90)
    if not verdict_path.is_file():
        raise ValueError(f"Checker produced no verdict (exit {result.returncode})")
    verdict = read_json(verdict_path)
    passed = verdict.get("overall_pass")
    if type(passed) is not bool or result.returncode != int(not passed):
        raise ValueError("Checker exit code does not agree with its verdict")

    ledger["finished_at"] = datetime.now(timezone.utc).isoformat()
    if args.sent_at:
        ledger["sent_at"] = args.sent_at
    if args.input_confirmed:
        ledger["input"]["upload_confirmed_by_operator"] = True
    if task == "T4" and phase == 2:
        ledger["actual_session_reference"] = args.session_reference
    else:
        if args.session_reference:
            ledger["session_reference"] = args.session_reference
        ledger["checker"] = {"overall_pass": passed, "verdict": verdict_path.name}
    if task == "T1" and not ledger["input"]["upload_paths_preserved"]:
        ledger["protocol_classification"] = "infrastructure_invalid_input_mismatch"
    elif task == "T4" and phase == 2:
        continuity_verified = (
            bool(args.session_reference)
            and args.session_reference == ledger.get("session_reference")
        )
        ledger["phase2"].update(
            sent_at=args.sent_at,
            finished_at=ledger["finished_at"],
            actual_session_reference=args.session_reference,
            session_continuity_verified=continuity_verified,
            checker={"overall_pass": passed, "verdict": verdict_path.name},
        )
        ledger["protocol_classification"] = (
            "eligible_result" if continuity_verified and ledger["input"]["upload_confirmed_by_operator"]
            else "session_continuity_unverified" if not continuity_verified
            else "input_upload_unverified"
        )
    else:
        ledger["protocol_classification"] = (
            "eligible_result" if args.input_confirmed else "input_upload_unverified"
        )
        if task == "T4":
            ledger["session_reference"] = args.session_reference
            ledger["phase2"] = ledger.get("phase2")
    if task == "T4" and phase == 1:
        ledger["phase1_finished_at"] = ledger["finished_at"]
    write_json(folder / "run-ledger.json", ledger)
    print(f"{args.run_id}: overall_pass={passed} | classification={ledger['protocol_classification']} | {verdict_path}")
    return result.returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    stage = actions.add_parser("prepare", help="Stage a task prompt and verified attachments")
    stage.add_argument("task", choices=TASKS)
    stage.add_argument("--phase", type=int, choices=(1, 2), default=1)
    stage.add_argument("--prior-run")
    stage.add_argument("--form", choices=("files", "zip"), default="files")
    stage.add_argument("--diagnostic-flat", action="store_true")
    finish = actions.add_parser("collect", help="Archive a reply and run its task checker")
    finish.add_argument("run_id")
    finish.add_argument("--response", type=Path, required=True)
    finish.add_argument("--attachment", type=Path, action="append", default=[])
    finish.add_argument("--session-reference")
    finish.add_argument("--sent-at")
    finish.add_argument("--phase", type=int, choices=(1, 2), default=1)
    finish.add_argument("--input-confirmed", action="store_true")
    args = parser.parse_args()
    RUNS.mkdir(parents=True, exist_ok=True)
    if args.action == "prepare":
        prepare(args)
        return 0
    return collect(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(f"Yuanbao runner stopped: {error}")
