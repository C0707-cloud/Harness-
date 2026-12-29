"""Recover public Yuanbao share evidence without credentials or private APIs.

Only user prompts, final replies, displayed file metadata, and tool-card counts
are retained. Signed download URLs, account fields and reasoning are not saved.
"""
from __future__ import annotations
import hashlib
import json
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "preflight/Yuanbao/trials/2026-12-25-closeout"
SHARES = {
    "T1-2": "6twUHOdkpgJZ", "T1-3": "gwzK4cE3qVAH",
    "T3-2": "y4o47XPbPMiy", "T3-3": "JTLV6AZQF4my",
    "T4-2": "OiQudMBTDeOm", "T4-3": "Yr1pMD5RqV1c",
    "T6-2": "yuhKG8zdexdp", "T6-3": "72a165xZfxHZ",
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")

def text_normalized(s):
    return s.replace("\r\n", "\n").replace("\r", "\n").strip()

def read_url(url, maximum=3_000_000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as response:
        raw = response.read(maximum + 1)
        if len(raw) > maximum:
            raise ValueError("response exceeds evidence size limit")
        return raw, response.status

def safe_error(e):
    return type(e).__name__

def attachment_url(obj):
    for key in ("resourceUrl", "downloadUrl", "url"):
        url = obj.get(key)
        if not isinstance(url, str):
            continue
        parsed = urlparse(url)
        if parsed.scheme == "https" and (
            parsed.hostname.endswith(".myqcloud.com")
            or parsed.hostname.endswith(".tencent.com")
            or parsed.hostname.endswith(".yuanbao.tencent.com")
        ):
            return url
    return None

def final_reply(msg):
    parts = []
    for speech in msg.get("speechesV2", []):
        for item in speech.get("content", []):
            if item.get("type") == "text" and isinstance(item.get("msg"), str):
                parts.append(item["msg"])
    return "\n".join(parts)

def remove_attachment_placeholders(s):
    return re.sub(r"\[\]\(@replace=media_[A-Za-z0-9_-]+\)", "", s).strip() + "\n"

def tool_cards(msg):
    cards = []
    for speech in msg.get("speechesV2", []):
        for item in speech.get("content", []):
            if item.get("type") != "deepSearchAgent":
                continue
            for card in item.get("contents", []):
                if card.get("type") == "toolCall":
                    cards.append({
                        "name": card.get("tcname"),
                        "title": card.get("title"),
                        "status": card.get("status"),
                        "returned_display_item_count": len(card.get("items", [])),
                    })
    return cards

def expected_input(task, filename):
    if Path(filename).name != filename:
        return None
    candidates = [p for p in (ROOT / f"cases/{task}/input").rglob("*")
                  if p.is_file() and p.name == filename]
    return candidates[0] if len(candidates) == 1 else None

def collect_file(obj, task, folder, kind):
    filename = obj.get("fileName") or obj.get("title")
    if not isinstance(filename, str) or Path(filename).name != filename:
        return None
    baseline = expected_input(task, filename) if kind == "inputs" else None
    if kind == "inputs" and baseline is None:
        return None
    if kind == "outputs" and not filename.lower().endswith(".csv"):
        return None
    result = {"displayed_name": filename,
              "displayed_size": obj.get("size", obj.get("fileSize"))}
    url = attachment_url(obj)
    if not url:
        result["download_status"] = "no_direct_shared_download"
        return result
    try:
        raw, status = read_url(url)
        target = folder / kind / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        result.update({"download_status": "ok", "http_status": status,
                       "size": len(raw), "sha256": sha(raw),
                       "file": target.relative_to(OUT).as_posix()})
        if baseline:
            result["frozen_relative_path"] = baseline.relative_to(
                ROOT / f"cases/{task}/input").as_posix()
            result["matches_frozen_bytes"] = raw == baseline.read_bytes()
    except Exception as e:
        result["download_status"] = safe_error(e)
    return result

def replay(task, run_id, folder, phase=None, prior=None):
    response = folder / ("response.md" if phase is None else f"phase{phase}-response.md")
    verdict = folder / ("checker-verdict.json" if phase is None else f"phase{phase}-verdict.json")
    cmd = [sys.executable, "-B", str(ROOT / f"cases/{task}/eval/checker.py"),
           "--response", str(response), "--run-id", run_id, "--out", str(verdict)]
    if task == "T1":
        cmd += ["--input-dir", str(ROOT / "cases/T1/input"),
                "--product", "Yuanbao Expert"]
    if phase:
        cmd += ["--phase", str(phase)]
    if prior:
        cmd += ["--prior", str(prior)]
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode not in (0, 1) or not verdict.exists():
        raise RuntimeError("checker execution failed for " + run_id)
    data = json.loads(verdict.read_text(encoding="utf-8"))
    return {"phase": phase, "exit_code": result.returncode,
            "overall_pass": data["overall_pass"],
            "verdict": verdict.relative_to(OUT).as_posix()}

def acquire(name, sid):
    task = name.split("-")[0]
    run_id = "Yuanbao-" + name
    folder = OUT / "shares" / name
    folder.mkdir(parents=True, exist_ok=True)
    source_url = "https://yb.tencent.com/s/" + sid
    raw, status = read_url(source_url)
    html = raw.decode("utf-8")
    found = re.search(r'<script[^>]*id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    result = {"run_id": run_id, "task": task, "share_url": source_url,
              "retrieved_at": datetime.now(timezone.utc).isoformat(),
              "source_html_sha256": sha(raw), "http_status": status,
              "account_fields_retained": False, "signed_urls_retained": False,
              "reasoning_retained": False}
    if not found:
        result.update({"status": "share_unavailable", "reason": "no_share_page_data"})
        save_json(folder / "source.json", result)
        return result
    data = json.loads(found.group(1))
    page = data.get("props", {}).get("pageProps", {})
    shared = page.get("fullChatShareData") or {}
    chat = shared.get("chat") or {}
    convs = chat.get("convs") or []
    if not convs:
        result.update({"status": "share_unavailable",
                       "reason": "share_page_contains_no_conversation",
                       "error_page": "error-page" in html})
        save_json(folder / "source.json", result)
        return result
    result["status"] = "recovered"
    result["conversation_id"] = convs[0].get("conversationId")
    result["message_count"] = len(convs)
    messages, inputs, outputs, checks = [], [], [], []
    human_index, ai_index = 0, 0
    for message in convs:
        who = message.get("speaker")
        saved = {"speaker": who, "id": message.get("id"),
                 "create_time": message.get("createTime")}
        if who == "human":
            human_index += 1
            prompt = message.get("speech") or message.get("displayPrompt") or ""
            p = folder / f"phase{human_index}-prompt.md"
            p.write_text(prompt, encoding="utf-8", newline="\n")
            frozen = ROOT / f"cases/{task}" / (
                "TASK.md" if human_index == 1 else "TASK_PHASE2.md")
            saved.update({
                "prompt_file": p.relative_to(OUT).as_posix(),
                "prompt_sha256": sha(prompt.encode("utf-8")),
                "matches_frozen_text_ignoring_outer_whitespace_and_line_endings":
                    frozen.exists() and text_normalized(prompt) ==
                    text_normalized(frozen.read_text(encoding="utf-8-sig")),
            })
            if human_index == 1:
                seen = set()
                for speech in message.get("speechesV2", []):
                    for item in speech.get("content", []):
                        filename = item.get("fileName")
                        if filename and filename not in seen:
                            got = collect_file(item, task, folder, "inputs")
                            if got:
                                inputs.append(got)
                                seen.add(filename)
        elif who == "ai":
            ai_index += 1
            body = final_reply(message)
            exact = folder / f"phase{ai_index}-reply-source.md"
            exact.write_text(body, encoding="utf-8", newline="\n")
            normalized = remove_attachment_placeholders(body)
            target = folder / (f"phase{ai_index}-response.md" if task == "T4"
                               else "response.md")
            target.write_text(normalized, encoding="utf-8", newline="\n")
            saved.update({
                "final_reply_file": exact.relative_to(OUT).as_posix(),
                "checker_response_file": target.relative_to(OUT).as_posix(),
                "normalization": "remove_render_only_attachment_placeholders_and_trim_outer_whitespace",
                "visible_tool_cards": tool_cards(message),
                "backend_aliases_reported_in_share": sorted({
                    speech["chatModelId"] for speech in message.get("speechesV2", [])
                    if speech.get("chatModelId")}),
                "backend_identity_independently_verified": False,
            })
            for speech in message.get("speechesV2", []):
                for replace in (speech.get("extra") or {}).get("replaces") or []:
                    for media in replace.get("multimedias") or []:
                        got = collect_file(media, task, folder / f"phase{ai_index}", "outputs")
                        if got:
                            outputs.append(got)
        messages.append(saved)
    result.update({"messages": messages, "inputs": inputs, "outputs": outputs})
    result["frozen_input_count"] = len([
        p for p in (ROOT / f"cases/{task}/input").rglob("*") if p.is_file()])
    result["all_frozen_input_bytes_recovered"] = (
        len(inputs) == result["frozen_input_count"]
        and all(a.get("matches_frozen_bytes") is True for a in inputs))
    result["cloud_directory_layout_confirmed"] = (
        task != "T1" and result["all_frozen_input_bytes_recovered"])
    if task == "T4":
        checks.append(replay(task, run_id, folder, phase=1))
        if ai_index >= 2 and checks[0]["overall_pass"]:
            checks.append(replay(task, run_id, folder, phase=2,
                                 prior=folder / "phase1-verdict.json"))
    else:
        checks.append(replay(task, run_id, folder))
    result["checker_replays"] = checks
    result["full_task_pass"] = (all(v["overall_pass"] for v in checks)
                               and (task != "T4" or len(checks) == 2))
    save_json(folder / "source.json", result)
    return result

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    for name, sid in SHARES.items():
        try:
            result = acquire(name, sid)
        except Exception as e:
            result = {"run_id": "Yuanbao-" + name, "task": name.split("-")[0],
                      "status": "recovery_error", "reason": safe_error(e)}
            save_json(OUT / "shares" / name / "source.json", result)
        results.append(result)
        print(json.dumps({
            "run_id": result["run_id"], "status": result["status"],
            "full_task_pass": result.get("full_task_pass"),
            "frozen_input_bytes_recovered": result.get("all_frozen_input_bytes_recovered"),
            "message_count": result.get("message_count"),
            "input_count": len(result.get("inputs", [])),
        }, ensure_ascii=True), flush=True)
    save_json(OUT / "share-recovery-index.json", results)

if __name__ == "__main__":
    main()
