#!/usr/bin/env python3
"""Freeze WorkBuddy T2/T5 task payloads (TASK.md + input/ only)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "materials"
TASKS = ("T2", "T5")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    OUT.mkdir(exist_ok=True)
    manifest: dict[str, object] = {
        "purpose": "WorkBuddy extension task payloads; not transferred to VM by this script",
        "payload_policy": "TASK.md and input/ only; eval/ excluded",
        "tasks": {},
    }
    for task_id in TASKS:
        source = ROOT / "cases" / task_id
        files = [source / "TASK.md", *sorted((source / "input").rglob("*"))]
        files = [path for path in files if path.is_file()]
        expected = {"TASK.md", *(f"input/{path.relative_to(source / 'input').as_posix()}" for path in files if path.parent != source)}
        if len(files) != len(expected) or not (source / "TASK.md").is_file():
            raise RuntimeError(f"unexpected payload layout for {task_id}")
        archive = OUT / f"workbuddy-{task_id.lower()}-frozen-v1.zip"
        with ZipFile(archive, "w", compression=ZIP_DEFLATED) as zf:
            for path in files:
                arcname = path.relative_to(source).as_posix()
                zf.write(path, arcname)
        with ZipFile(archive) as zf:
            names = sorted(zf.namelist())
            if names != sorted(expected):
                raise RuntimeError(f"archive member mismatch for {task_id}: {names}")
            for path in files:
                arcname = path.relative_to(source).as_posix()
                if hashlib.sha256(zf.read(arcname)).hexdigest() != sha256(path):
                    raise RuntimeError(f"payload readback mismatch: {task_id}/{arcname}")
        manifest["tasks"][task_id] = {
            "archive": archive.name,
            "archive_sha256": sha256(archive),
            "files": [
                {"path": path.relative_to(source).as_posix(), "size": path.stat().st_size, "sha256": sha256(path)}
                for path in files
            ],
            "excluded": ["README.md", "eval/", "checker.py", "rehearse.py"],
        }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
