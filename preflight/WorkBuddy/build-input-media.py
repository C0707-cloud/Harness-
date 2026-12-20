#!/usr/bin/env python3
"""Build read-only input-only ISO media for WorkBuddy local desktop runs."""

from __future__ import annotations

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import pycdlib


REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "materials" / "iso"
TASKS = ("T1", "T2", "T3", "T4", "T5", "T6")


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def payload(task_id: str) -> dict[str, bytes]:
    source = REPO / "cases" / task_id
    items = {"TASK.md": (source / "TASK.md").read_bytes()}
    for path in sorted((source / "input").rglob("*")):
        if path.is_file():
            items[f"input/{path.relative_to(source / 'input').as_posix()}"] = path.read_bytes()
    if not any(name.startswith("input/") for name in items):
        raise RuntimeError(f"{task_id} has no input files")
    return items


def manifest(task_id: str, files: dict[str, bytes]) -> bytes:
    record = {
        "task": task_id,
        "source": f"cases/{task_id}",
        "policy": "input-only read-only ISO; copy TASK.md and input/ into a fresh workspace; eval/ excluded",
        "files": [{"path": name, "size": len(data), "sha256": digest(data)} for name, data in sorted(files.items())],
    }
    return (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def write_iso(task_id: str, destination: Path) -> None:
    files = payload(task_id)
    files["input-manifest.json"] = manifest(task_id, files)
    if destination.exists():
        raise FileExistsError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = pycdlib.PyCdlib()
    image.new(interchange_level=3, joliet=3, vol_ident=f"WB_{task_id}")
    image.add_directory(iso_path="/INPUT", joliet_path="/input")
    iso_directories = {"input": "/INPUT"}
    for number, (name, data) in enumerate(sorted(files.items())):
        if name.startswith("input/"):
            parts = name.split("/")[:-1]
            for depth in range(2, len(parts) + 1):
                directory = "/".join(parts[:depth])
                if directory not in iso_directories:
                    parent = "/".join(parts[:depth - 1])
                    iso_path = f"{iso_directories[parent]}/D{len(iso_directories):03}"
                    image.add_directory(iso_path=iso_path, joliet_path=f"/{directory}")
                    iso_directories[directory] = iso_path
        iso_name = f"/F{number:03}.DAT;1"
        joliet_name = "/" + name
        image.add_fp(BytesIO(data), len(data), iso_path=iso_name, joliet_path=joliet_name)
    try:
        with destination.open("xb") as stream:
            image.write_fp(stream)
    finally:
        image.close()
    image = pycdlib.PyCdlib()
    image.open(str(destination))
    try:
        for name, expected in files.items():
            actual = BytesIO()
            image.get_file_from_iso_fp(actual, joliet_path="/" + name)
            if actual.getvalue() != expected:
                raise RuntimeError(f"ISO read-back mismatch: {task_id}/{name}")
    finally:
        image.close()
    print(f"{task_id}: {destination} ({len(files)} files, ISO SHA-256 {sha256(destination.read_bytes()).hexdigest()})")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", nargs="*", choices=TASKS, default=list(TASKS))
    parser.add_argument("--out-dir", type=Path, default=OUT)
    args = parser.parse_args()
    index: dict[str, object] = {
        "policy": "read-only ISO per task; TASK.md + input/ + input-manifest.json; eval/ excluded",
        "tasks": {},
    }
    for task_id in args.tasks:
        destination = args.out_dir / f"workbuddy-{task_id.lower()}-input-v1.iso"
        write_iso(task_id, destination)
        index["tasks"][task_id] = {
            "iso": destination.name,
            "size": destination.stat().st_size,
            "sha256": sha256(destination.read_bytes()).hexdigest(),
            "payload_file_count": len(payload(task_id)) + 1,
        }
    (args.out_dir / "iso-index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
