
from pathlib import Path
ROOT=Path.cwd();OUT=ROOT/"preflight/full-audit-20261229"
p=OUT/"replay_retained_content.py";s=p.read_text(encoding="utf-8-sig")
s=s.replace(' candidates=[]\n for name in ("recovered-workspace"', ' candidates=[base] if (base/"output").is_dir() else []\n for name in ("recovered-workspace"',1)
anchor='  zipped=[]\n'
extra='''  if r["product"]=="豆包工作":
   number=r["run_number"];db=ROOT/"preflight/Doubao/trials"
   if task=="T3":
    bases.insert(0,db/"2026-12-09-T3-manual" if number==1 else db/"2026-12-20-T3-runs"/f"Run-{number:02d}")
   elif task=="T6":
    bases.insert(0,db/"2026-12-11-T6-manual" if number==1 else db/"2026-12-20-T6-runs"/f"Run-{number:02d}")
   elif task=="T4" and number==1:
    base=db/"2026-12-09-T4-manual"
    # The actual two checkpoint workspaces and transcribed replies are retained separately.
    for phase,wsname in ((1,"workspace"),(2,"phase2-workspace")):
     dest=temp/f"db-t4-{phase}";dest.mkdir()
     import shutil
     shutil.copytree(base/wsname,dest/"workspace")
     (dest/"response.txt").write_bytes((base/f"stage{phase}-response-visible-transcription.txt").read_bytes())
     stages[phase]=dest
'''
if extra not in s:s=s.replace(anchor,extra+anchor,1)
anchor='   prior=None\n'
extra='''   for base in bases:
    for phase in (1,2):
     if (base/f"phase{phase}-response.md").is_file():stages.setdefault(phase,base)
'''
if extra not in s:s=s.replace(anchor,extra+anchor,1)
p.write_text(s,encoding="utf-8")
# Extend the existing evidence-routing regression to cover the real nested stage layout.
p=ROOT/"tests/test_publication.py";s=p.read_text(encoding="utf-8")
anchor='    def test_directory_retains_both_stage_verdicts_without_log_sweep(self):\n'
if '(self.root/"proof/phase1").mkdir()' not in s:
 s=s.replace(anchor,anchor+'''        (self.root/"proof/phase1").mkdir()
        (self.root/"proof/phase2").mkdir()
        for phase in (1,2):
            (self.root/f"proof/phase{phase}/verdict.json").write_text("{}",encoding="utf-8")
''',1)
 s=s.replace('        self.assertIn("proof/acceptance.md",got)\n','''        self.assertIn("proof/acceptance.md",got)
        self.assertIn("proof/phase1/verdict.json",got)
        self.assertIn("proof/phase2/verdict.json",got)
''',1);p.write_text(s,encoding="utf-8")
print("Added explicit retained-content adapters and nested-stage regression.")

