"""Synthetic regression cases for evidence routing and publication invariants."""
import copy,hashlib,json,re,tempfile,unittest
from pathlib import Path
from publication_checks import (collect_evidence_paths,rewrite_static_html_links,
    validate_current_publication,validate_offline_dashboard,static_html_link_targets)

class StaticLinkTests(unittest.TestCase):
    def test_scripts_and_json_are_not_treated_as_html_attributes(self):
        script='<script>const row=\'<a href="\'+record.url+\'">card</a>\';</script>'
        payload='<script type="application/json">{"note":"href=\\"native\\""}'+'</script>'
        page='<a href="report.md">report</a>'+script+payload
        actual=rewrite_static_html_links(page,lambda m:'href="report.html"')
        self.assertTrue(actual.startswith('<a href="report.html">'))
        self.assertIn(script,actual)
        self.assertIn(payload,actual)

    def test_uppercase_script_tags_are_preserved(self):
        script='<SCRIPT>const a=\'href="dynamic"\';</SCRIPT>'
        self.assertEqual(rewrite_static_html_links(script,lambda m:"BAD"),script)


    def test_only_html_attribute_targets_are_extracted(self):
        page='<a href="report.md">go</a><script>href="dynamic";</script>'
        self.assertEqual(static_html_link_targets(page),["report.md"])

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/"proof").mkdir()
        for name in ("phase1-verdict.json","phase2-verdict.json","acceptance.md","guest.log"):
            (self.root/"proof"/name).write_text("{}",encoding="utf-8")
        (self.root/"register.csv").write_text("id,result\nr,fail\n",encoding="utf-8")

    def test_directory_retains_both_stage_verdicts_without_log_sweep(self):
        (self.root/"proof/phase1").mkdir()
        (self.root/"proof/phase2").mkdir()
        for phase in (1,2):
            (self.root/f"proof/phase{phase}/verdict.json").write_text("{}",encoding="utf-8")
        got=collect_evidence_paths(self.root,{"evidence_link":"register.csv",
            "evidence_paths":["proof"],"source_files":["register.csv"]})
        self.assertEqual(got[0],"register.csv")
        self.assertIn("proof/phase1-verdict.json",got)
        self.assertIn("proof/phase2-verdict.json",got)
        self.assertIn("proof/acceptance.md",got)
        self.assertIn("proof/phase1/verdict.json",got)
        self.assertIn("proof/phase2/verdict.json",got)
        self.assertNotIn("proof/guest.log",got)
        self.assertEqual(len(got),len(set(got)))

    def test_primary_file_is_preserved_even_when_not_repeated_in_lists(self):
        got=collect_evidence_paths(self.root,{"evidence_link":"proof/phase1-verdict.json"})
        self.assertEqual(got,["proof/phase1-verdict.json"])

    def test_reference_outside_project_is_rejected(self):
        with self.assertRaises(ValueError):
            collect_evidence_paths(self.root,{"evidence_paths":["../outside.json"]})

class SemanticChecksTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/"verdict.json").write_bytes(b"{}")
        native={"product":"P","record_id":"native-run","run_id":"native-run","task":"native",
                "cohort":"current_core","result":"pass","run_number":1,"evidence_link":"verdict.json"}
        old_cell={"product":"P","task":"native","delivery_display":"1/1","H_display":"10/10",
                  "H_design_coverage_percent":10,"current_valid_runs":1,"delivery_passed":1,
                  "delivery_failed":0,"diagnostic_runs":0,"minimum_three_runs_met":False,
                  "H_score":{"points":10,"maximum":10}}
        cell={**copy.deepcopy(old_cell),"task":"T1"}
        record={"product":"P","task":"T1","record_id":"P-T1-Run-01","run_number":1,
                "cohort":"current_core","result":"pass","count_current_core":True}
        stats={"registered_records_deduplicated":1,"current_core_valid_runs":1,
               "core_delivery_passed":1,"core_delivery_failed":0,"current_path_diagnostics":0,
               "input_compatibility_observations":0,"product_task_cells":1,"core_cells_total":1,
               "core_cells_meeting_minimum":0,"cohort_record_counts":{"current_core":1}}
        self.source={"records":[native],"overview":[old_cell]}
        self.data={"records":[record],"overview":[cell],"statistics":stats}
        self.prov={"records":[{"current_record_id":record["record_id"],"current_task":"T1",
            "source_record_id":"native-run","source_task":"native","native_run_id":"native-run",
            "source_files":[{"path":"verdict.json","size":2,"sha256":hashlib.sha256(b"{}").hexdigest()}]}]}
        rank=[{"product":"P","earned":10,"maximum":10}]
        self.baseline={"local_common_subitem_ranking":{"ranking":copy.deepcopy(rank),
                         "tasks":{"native":{"common_items":1}}}}
        self.summary={"source_statistics":copy.deepcopy(stats),"delivery_overview":copy.deepcopy([cell]),
                      "local_common_subitem_ranking":{"ranking":rank,"tasks":{"T1":{"common_items":1}}}}

    def validate(self):
        return validate_current_publication(self.root,self.source,self.data,self.prov,
                                            self.summary,self.baseline,{"native":"T1"})

    def test_consistent_publication_passes(self):
        self.assertTrue(self.validate()["locked_H_values_preserved"])

    def test_result_drift_is_rejected(self):
        self.data["records"][0]["result"]="fail"
        with self.assertRaises(ValueError):self.validate()

    def test_H_score_drift_is_rejected(self):
        self.data["overview"][0]["H_score"]["points"]=9
        with self.assertRaises(ValueError):self.validate()

    def test_incorrect_statistic_is_rejected(self):
        self.data["statistics"]["core_delivery_passed"]=2
        with self.assertRaises(ValueError):self.validate()

    def test_changed_locked_ranking_is_rejected(self):
        self.summary["local_common_subitem_ranking"]["ranking"][0]["earned"]=9
        with self.assertRaises(ValueError):self.validate()

class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        folder=self.root/"data/evidence";folder.mkdir(parents=True)
        for rid in ("row-a","row-b"):(folder/(rid+".html")).write_text("card",encoding="utf-8")

    def page(self,broken=False):
        data={"tasks":["T1","T2","T3","T4"],
              "records":[{"record_id":r,"evidence_link":"data/evidence/"+r+".md"} for r in ("row-a","row-b")]}
        expr="'data/SOURCE-NOTES.html'" if broken else "r.evidence_link.replace(/\\.md$/,'.html')"
        code=("const data=JSON.parse(document.getElementById('merged-data').textContent);"
              "for(const t of data.tasks){const o=document.createElement('option');o.value=t;document.getElementById('task').append(o)}"
              "document.getElementById('records').innerHTML=data.records.map(r=>'<a href=\"'+"+expr+"+'\">card</a>').join('');")
        return '<script id="merged-data" type="application/json">'+json.dumps(data)+'</script><script>'+code+'</script>'

    def test_each_row_must_link_to_its_own_evidence_card(self):
        result=validate_offline_dashboard(self.page(),self.root)
        self.assertEqual(result["dashboard_unique_evidence_targets"],2)

    def test_existing_shared_target_is_not_accepted_as_correct(self):
        (self.root/"data/SOURCE-NOTES.html").write_text("exists",encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"Wrong evidence target"):
            validate_offline_dashboard(self.page(broken=True),self.root)

if __name__=="__main__":
    unittest.main()

