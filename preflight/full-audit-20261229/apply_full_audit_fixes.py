
from pathlib import Path
import hashlib, shutil
ROOT=Path.cwd()
hist=ROOT/"preflight/renumber-20261229/history/preflight/dispatch-codex-vm.py"
p=ROOT/"preflight/dispatch-codex-vm.py"
if not hist.exists():
 hist.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,hist)
s=p.read_text(encoding="utf-8")
needle='def case_name(task):'
guard='''WORKBUDDY_SUBMISSION_POLICY = (
    "WorkBuddy submissions and probes through this legacy dispatcher are disabled. "
    "Use the desktop bridge in preflight/WorkBuddy/VM-Runbook.md. "
    "Historical fetch remains available for evidence recovery."
)


def ensure_supported_submission(task: str) -> None:
    if task in (*WB_TASKS, "probe-workbuddy", "workbuddy-suite"):
        raise ValueError(WORKBUDDY_SUBMISSION_POLICY)


'''
if "def ensure_supported_submission" not in s:
 s=s.replace(needle,guard+needle,1)
 for sig in (
  "def run_guest_trial(root: Path, task: str, model: str, expected_digest: str) -> int:\n",
  "def guest_main(root: Path, task: str, model: str, expected_digest: str) -> int:\n",
 ):
  assert sig in s;s=s.replace(sig,sig+"    ensure_supported_submission(task)\n",1)
 anchor="    args = parser.parse_args()\n"
 assert anchor in s
 s=s.replace(anchor,anchor+'''    try:
        ensure_supported_submission(
            args.task if args.action in ("run", "guest") else args.action
        )
    except ValueError as error:
        parser.error(str(error))
''',1)
 p.write_text(s,encoding="utf-8")
p=ROOT/"preflight/full-audit-20261229/check_vendor_integrity.py"
s=p.read_text(encoding="utf-8")
s=s.replace('parts[0]!="package"','parts[0] not in ("package",Path(name).name)')
p.write_text(s,encoding="utf-8")
print("Updated legacy submission policy and vendor archive-root handling.")

