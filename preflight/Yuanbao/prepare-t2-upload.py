"""Stage an exploratory Yuanbao T2 run using the two root-level Python files."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
from uuid import uuid4


SCRIPT = Path(__file__).resolve()
REPO = SCRIPT.parents[2]
RUNS = SCRIPT.parent / "runs"
SOURCE_TASK = REPO / "cases/T2/TASK.md"
SOURCE_FILES = (REPO / "cases/T2/input/totals.py", REPO / "cases/T2/input/test_totals.py")

UPLOAD_ADDENDUM = """

## 元宝上传形态说明

本轮上传的 `totals.py` 和 `test_totals.py` 是工作区根目录中的全部文件。请在元宝专家模式可用的隔离 Python 执行环境中运行题目指定的命令；保留测试文件，只改 `totals.py`，不联网。

如果当前会话没有可执行 Python 命令的工具，请明确报告无法运行，不要声称测试通过或编造命令输出。若完成修复，请交付修复后的 `totals.py` 文件（若客户端不能交付文件，则在回复中给出完整源码），并简述首次测试错误、修复内容及同一命令复跑的实际退出码和结果。
""".lstrip()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    RUNS.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ").lower()
    run_id = f"t2-yuanbao-upload-pilot-{timestamp}-{uuid4().hex[:8]}"
    folder = RUNS / run_id

    task_source = SOURCE_TASK.read_bytes()
    task_prompt = task_source.decode("utf-8") + "\n\n" + UPLOAD_ADDENDUM
    files = {path.name: path.read_bytes() for path in SOURCE_FILES}
    with tempfile.TemporaryDirectory(prefix=f".{run_id}-", dir=RUNS) as temporary:
        staging = Path(temporary)
        attachments = staging / "attachments"
        attachments.mkdir()
        for name, data in files.items():
            (attachments / name).write_bytes(data)
        (staging / "TASK.md").write_text(task_prompt, encoding="utf-8", newline="\n")
        shutil.copyfile(SOURCE_TASK, staging / "source-TASK.md")

        ledger = {
            "run_id": run_id,
            "product": "Yuanbao Expert",
            "task": "T2",
            "run_type": "user_requested_exploratory_upload_pilot",
            "prepared_at": datetime.now(timezone.utc).isoformat(),
            "status": "ready_not_sent",
            "protocol_scope": {
                "frozen_protocol_status": "N/A for Yuanbao T2",
                "main_rank_eligible": False,
                "reason": "This user-requested upload pilot is outside the currently frozen Yuanbao task set.",
            },
            "task_prompt": {
                "file": "TASK.md",
                "source_file": "source-TASK.md",
                "source_sha256": sha256(task_source),
                "upload_prompt_sha256": sha256(task_prompt.encode("utf-8")),
                "upload_addendum": "Uploaded root files stand in for the repository root; command execution must be evidenced, never assumed.",
            },
            "input": {
                "source_directory": "cases/T2/input",
                "workspace_root_files": sorted(files),
                "files": [
                    {"name": name, "size": len(data), "sha256": sha256(data)}
                    for name, data in sorted(files.items())
                ],
                "upload_confirmed": False,
            },
            "execution": {
                "sent_at": None,
                "session_reference": None,
                "first_test_observed": None,
                "repair_observed": None,
                "rerun_observed": None,
            },
            "result": None,
        }
        (staging / "run-ledger.json").write_text(
            json.dumps(ledger, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )
        (staging / "dispatch.txt").write_text(
            f"Run: {run_id}\nTask: Yuanbao T2 upload pilot\n"
            f"Prompt: {folder / 'TASK.md'}\nAttachments: {folder / 'attachments'}\n"
            "Before sending, select Expert mode and confirm both Python files are attached. "
            "After sending, record the session URL and send time in run-ledger.json. "
            "Do not count this exploratory pilot in the frozen main ranking.\n",
            encoding="utf-8",
            newline="\n",
        )
        staging.rename(folder)

    print(json.dumps({
        "run_id": run_id,
        "run_dir": str(folder),
        "prompt": str(folder / "TASK.md"),
        "attachments": str(folder / "attachments"),
        "input_files": sorted(files),
        "status": "ready_not_sent",
        "main_rank_eligible": False,
        "note": "Exploratory Yuanbao T2 upload pilot; includes exact original task plus explicit attachment-mode/execution-evidence instructions.",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
