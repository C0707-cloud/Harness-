"""Complete Yuanbao T6 Run-02 from the full URL supplied by the operator."""
import hashlib
import json
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "preflight/Yuanbao/trials/2026-12-25-closeout"
FOLDER = OUT / "shares/T6-2"
HISTORY = OUT / "history/before-T6-2-link-correction"
HISTORY.mkdir(parents=True, exist_ok=True)
for name in ("REPORT.md", "run-register.json", "run-register.csv",
             "h-score-data.json", "manifest.json", "share-recovery-index.json"):
    target = HISTORY / name
    if not target.exists():
        shutil.copyfile(OUT / name, target)
old_source = FOLDER / "source-short-link-unavailable.json"
if not old_source.exists():
    shutil.copyfile(FOLDER / "source.json", old_source)

collector = ROOT / "preflight/Yuanbao/collect_share_evidence.py"
text = collector.read_text(encoding="utf-8-sig")
assert '"T6-2": "iRcnQ"' in text or '"T6-2": "yuhKG8zdexdp"' in text
text = text.replace('"T6-2": "iRcnQ"', '"T6-2": "yuhKG8zdexdp"')
collector.write_text(text, encoding="utf-8", newline="\n")
module = runpy.run_path(str(collector))
recovered = module["acquire"]("T6-2", "yuhKG8zdexdp")
assert recovered["status"] == "recovered"
assert recovered["message_count"] == 2
assert recovered["all_frozen_input_bytes_recovered"] is True
assert len(recovered["inputs"]) == 11
assert recovered["full_task_pass"] is True
assert all(m["matches_frozen_text_ignoring_outer_whitespace_and_line_endings"]
           for m in recovered["messages"] if m["speaker"] == "human")
recovered["operator_link_correction"] = {
    "previous_url": "https://yb.tencent.com/s/iRcnQ",
    "corrected_url": "https://yb.tencent.com/s/yuhKG8zdexdp",
    "previous_observation_file": "shares/T6-2/source-short-link-unavailable.json",
    "reason": "用户提供原第二轮的完整分享链接；补齐既有 Run，不新增一轮。",
}
module["save_json"](FOLDER / "source.json", recovered)
index_path = OUT / "share-recovery-index.json"
index = json.loads(index_path.read_text(encoding="utf-8"))
assert sum(r["run_id"] == "Yuanbao-T6-2" for r in index) == 1
index = [recovered if r["run_id"] == "Yuanbao-T6-2" else r for r in index]
module["save_json"](index_path, index)

finalizer = ROOT / "preflight/Yuanbao/finalize_closeout.py"
text = finalizer.read_text(encoding="utf-8-sig")
replacements = {
    "现有材料核验收尾；T1 目录差异、T6 结果缺失与计时缺证仍保留。":
        "现有材料核验收尾；T3/T4/T6 已各有三轮可判结果；T1 目录差异与计时缺证保留。",
    "T3/T4 达到三轮整体产品观察门槛；T6 只有两轮可判结果，三轮正式 H 汇总门槛仍未满足。":
        "T3/T4/T6 均达到三轮整体产品观察门槛。",
    "| T6 | 3 | 1 | 1 | 1 | 首轮 D04 错，第三轮通过，第二轮链接无会话内容。 |":
        "| T6 | 3 | 2 | 1 | 0 | 首轮 D04 错，第二、三轮通过；完整第二轮链接已补齐。 |",
    "T6 已判结果为 1/2 通过，不能把剩下一轮未知算为成功或失败。":
        "T6 三轮交付内容通过率为 2/3（66.67%）；首轮 D04 错误继续作为有效产品失败保留。",
    "T3(2)/(3)、T4(2)/(3)、T6(3)":
        "T3(2)/(3)、T4(2)/(3)、T6(2)/(3)",
    "5. T6(2) 的给定短地址当前返回无会话错误页，项目未找到完整替代地址；保留“已报告轮次、结果未知”。本轮收尾不猜测地址、不自动补跑、不补算三轮中位数。":
        "5. 用户补充 T6(2) 完整地址 https://yb.tencent.com/s/yuhKG8zdexdp 后，已回收原会话题面、最终回复和 11 份原上传附件，逐字节核对冻结输入，8 项裁决全部通过。第二轮由未知更正为通过，H6.3 原始分为 2；仍是原第二轮，没有新增 Run。旧短地址错误页及此前报告保存在 history/before-T6-2-link-correction/，以便追溯。",
    "| T6 | 0、未知、2 | — | N/A-未知 | 只有两轮可评分。 |":
        "| T6 | 0、2、2 | 2 | 4.33 / 4.33 | 三轮产品观察；交付通过率仍为 2/3。 |",
    "若未来取得 T6(2) 原回复，可补录证据；当前不宣称元宝全部任务都达到三轮正式评分门槛。":
        "T3/T4/T6 均已有三轮可判结果及 H6.3 中位数；T1 保留三轮路径诊断，T2/T5 为协议不适用。模型、内部机制和计时证据边界继续保留。",
    "| 元宝专家模式 | T6 | 3 个已报告会话 | 1 通过、1 失败、1 未知 | 三轮中位数 N/A | 第二轮地址无会话，仅两轮可判。 |":
        "| 元宝专家模式 | T6 | 3 | 2/3 内容通过，1 次有效失败 | H6.3 4.33/4.33 | 第二轮完整链接已补齐；覆盖设计总分 4.33%。 |",
    "T6 一通过、一失败、一未知。":
        "T6 三轮中两通过、一失败。",
    '("collect_share_evidence.py", "finalize_closeout.py"))':
        '("collect_share_evidence.py", "finalize_closeout.py", "complete_t6_run02.py"))',
}
for before, after in replacements.items():
    if before in text:
        text = text.replace(before, after)
    elif after not in text:
        raise ValueError("expected finalizer fragment not found")
finalizer.write_text(text, encoding="utf-8", newline="\n")

# Refresh the existing current-state banners, retaining the historical sections.
for path in (ROOT / "preflight/Yuanbao/README.md", ROOT / "H-评分与排名现状.md",
             ROOT / "preflight/progress-audit-20261220.md"):
    body = path.read_text(encoding="utf-8")
    lines = body.splitlines(keepends=True)
    assert "**当前状态（2026-12-25）：**" in lines[0]
    lines[0] = lines[0].replace("T6 一通过、一失败、一未知。", "T6 三轮中两通过、一失败，第二轮原链接已补齐。")
    if path.name == "H-评分与排名现状.md":
        for n, line in enumerate(lines):
            if line.startswith("| 元宝专家模式 |"):
                lines[n] = (
                    "| 元宝专家模式 | T3/T4/T6 各 3 个可判结果；T1 三轮路径诊断；T2/T5 不适用 | "
                    "T3/T4/T6 的 H6.3 各 4.33/4.33，覆盖各题设计总分 4.33%；T1 描述性 0.00/4.33 | "
                    "T3 3/3、T4 两阶段 3/3、T6 2/3 内容通过；第二轮链接已补齐；其他机制项按证据留未知/不适用 | "
                    "整体产品观察单列 |\n")
    path.write_text("".join(lines), encoding="utf-8", newline="\n")
old_scores = ROOT / "preflight/Yuanbao/trials/2026-12-20-share-links-h-score.md"
body = old_scores.read_text(encoding="utf-8")
note = (
    "> **T6 第二轮补证（2026-12-25）：** 用户已提供完整原链接，第二轮题面及 11 份上传文件匹配冻结材料，"
    "原回复 8 项裁决通过 checker，H6.3=2。T6 当前三轮结果为一失败、两通过，H6.3 中位数为 2，"
    "加权 4.33/4.33；下文关于短地址和未知结果属于此前历史记录。"
    "当前见[完整报告](2026-12-25-closeout/REPORT.md)。\n\n")
if "**T6 第二轮补证（2026-12-25）：**" not in body:
    old_scores.write_text(note + body, encoding="utf-8", newline="\n")
completed = subprocess.run([sys.executable, "-B", str(finalizer)], cwd=ROOT,
                           capture_output=True, text=True)
if completed.returncode:
    print(completed.stderr)
    raise SystemExit(completed.returncode)
register = json.loads((OUT / "run-register.json").read_text(encoding="utf-8"))
t6 = register["tasks"]["T6"]
assert t6["registered_runs"] == 3
assert (t6["passed"], t6["failed"], t6["unknown"]) == (2, 1, 0)
assert t6["h6_3"]["run_scores"] == [0, 2, 2]
assert t6["h6_3"]["median"] == 2
print(json.dumps({"run_id": recovered["run_id"],
                  "frozen_input_files_verified": len(recovered["inputs"]),
                  "checker_pass": recovered["full_task_pass"],
                  "T6": t6,
                  "run_count_unchanged": len(register["runs"]) == 12},
                 ensure_ascii=True))

