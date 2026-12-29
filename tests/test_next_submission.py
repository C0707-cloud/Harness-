"""Checks for the follow-up alignment, leave-one-out, blind-review kit and offline H recompute."""
import csv, json, math, random, unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "preflight/current-20261229"
BLIND = ROOT / "preflight/blind-review-20261229"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


class HSubitemsTests(unittest.TestCase):
    def test_all_cells_match_locked_two_decimal_scores(self):
        data = load(OUT / "h-subitems.json")
        self.assertEqual(len(data["cells"]), 20)
        self.assertTrue(data["validation"]["all_20_cells_match_locked_two_decimal_scores"])
        for key, cell in data["cells"].items():
            self.assertEqual(cell["display"], cell["locked_display"].replace("诊断 ", "").replace("最终交付 ", ""), key)

    def test_exact_overall_shared_scores_match_published_ranking(self):
        data = load(OUT / "h-subitems.json")
        loo = load(OUT / "leave-one-out.json")
        self.assertEqual(loo["overall"]["products"]["WorkBuddy"]["earned_exact"], "1339/6")
        self.assertEqual(loo["overall"]["products"]["Codex"]["earned_exact"], "1319/6")
        self.assertEqual(loo["overall"]["products"]["DSH"]["earned_exact"], "1303/6")
        self.assertEqual(loo["overall"]["denominator_exact"], "1397/6")
        self.assertEqual(loo["overall"]["order"], ["WorkBuddy", "Codex", "DSH"])
        self.assertEqual(loo["weights"]["item_share_exact"]["H2"], "13/3")
        self.assertEqual(loo["weights"]["item_share_exact"]["H8"], "7/3")

    def test_leave_one_out_only_t3_flips_first_place(self):
        loo = load(OUT / "leave-one-out.json")
        self.assertEqual(loo["leave_one_out"]["T3"]["order"], ["Codex", "WorkBuddy", "DSH"])
        for omit in ("T1", "T2", "T4"):
            self.assertEqual(loo["leave_one_out"][omit]["order"][0], "WorkBuddy", omit)
        self.assertEqual(loo["leave_one_out"]["T3"]["products"]["Codex"]["earned_decimal"], "173.333333")
        self.assertEqual(loo["leave_one_out"]["T3"]["products"]["WorkBuddy"]["earned_decimal"], "165.541667")
        self.assertEqual(loo["leave_one_out"]["T1"]["order"], ["WorkBuddy", "DSH", "Codex"])


class AlignmentTests(unittest.TestCase):
    def test_task_alignment_covers_all_records_with_dates(self):
        data = load(OUT / "task-alignment.json")
        self.assertEqual(len(data["contracts"]), 4)
        self.assertEqual(len(data["records"]), 64)
        self.assertTrue(all(r["date"] for r in data["records"]))
        yuanbao = [r for r in data["records"] if r["product"] == "元宝专家模式" and r["task"] == "T1"]
        self.assertEqual(len(yuanbao), 4)
        self.assertTrue(all("诊断" in r["equivalence"] or "兼容性" in r["equivalence"] for r in yuanbao))
        doubao_partial = [r for r in data["records"] if r["record_id"] in ("doubao-T3-Run-02", "doubao-T3-Run-03")]
        self.assertTrue(all("阶段一过程及终答未回收" in r["equivalence"] for r in doubao_partial))
        contracts = {c["task"]: c for c in data["contracts"]}
        self.assertEqual(contracts["T2"]["old_task"], "3")
        self.assertEqual(contracts["T4"]["old_task"], "6")

    def test_runid_alignment_has_early_and_late_stages(self):
        with (OUT / "runid-alignment.csv").open(encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows), 64)
        early = [r for r in rows if r["stage"].startswith("12-17 首轮")]
        late = [r for r in rows if r["stage"].startswith("12-17 表后")]
        self.assertGreater(len(early), 0)
        self.assertGreater(len(late), 0)
        self.assertEqual(len(early) + len(late), 64)
        dsh = next(r for r in rows if r["record_id"] == "dsh-T1-Run-01")
        self.assertEqual(dsh["date"], "2026-12-15")
        dsh2 = next(r for r in rows if r["record_id"] == "dsh-T1-Run-02")
        self.assertTrue(dsh2["stage"].startswith("12-17 表后"))


class BlindReviewTests(unittest.TestCase):
    def test_kit_is_pending_and_categories_counted(self):
        manifest = load(BLIND / "manifest.json")
        self.assertEqual(manifest["status"], "pending_non_participant_execution")
        self.assertEqual(manifest["counts"], {"failure": 10, "dispute": 12, "preselected_success": 10})
        with (BLIND / "cases.csv").open(encoding="utf-8-sig") as fh:
            cases = list(csv.DictReader(fh))
        self.assertEqual(len(cases), 32)
        self.assertEqual(len(list((BLIND / "case-sheets").glob("*.md"))), 32)

    def test_seeded_success_sampling_is_reproducible(self):
        reg = load(OUT / "register.json")
        key = load(BLIND / "answer-key.sealed.json")
        disputes = {c["blind_id"]: c for c in key["cases"]}
        dispute_records = {c["record_id"] for c in key["cases"] if c["category"] == "dispute"}
        pool = sorted(r["record_id"] for r in reg["records"]
                      if r["cohort"] == "current_core" and r["result"] == "pass" and r["record_id"] not in dispute_records)
        chosen = sorted(random.Random(20261229).sample(pool, 10))
        self.assertEqual(key["seeded_success_sampling"]["selected_ids"], chosen)
        self.assertEqual(key["seeded_success_sampling"]["seed"], 20261229)


class DocumentsTests(unittest.TestCase):
    def test_defense_answers_contain_corrected_numbers(self):
        text = (OUT / "DEFENSE-QA.md").read_text(encoding="utf-8-sig")
        self.assertIn("173.3333", text)
        self.assertIn("165.5417", text)
        self.assertIn("19.92/21.08", text)
        self.assertIn("21.08%", text)
        self.assertIn("旧编号", text)

    def test_recompute_page_embeds_locked_data(self):
        page = (ROOT / "H-RECOMPUTE.html").read_text(encoding="utf-8-sig")
        self.assertIn('id="h-data"', page)
        self.assertIn("computeCell", page)
        self.assertIn("common_subitems", page)

    def test_wording_unified_in_active_documents(self):
        for name in ["README.md", "FINAL-REPORT.md", "SUMMARY.md", "BRIEFING.md", "PUBLIC-CONCLUSIONS.md",
                     "DELIVERY.md", "PRODUCT-RANKING.md", "H-评分与排名现状.md"]:
            text = (ROOT / name).read_text(encoding="utf-8-sig")
            self.assertNotIn("本地轨产品观察", text, name)
            self.assertNotIn("本地产品观察排名", text, name)
        ranking = (OUT / "RANKING.md").read_text(encoding="utf-8-sig")
        self.assertNotIn("本地轨产品观察", ranking)
        self.assertIn("产品配置观察", ranking)

    def test_fixed_five_piece_index_and_extension_decision_exist(self):
        index = (ROOT / "SUBMISSION-INDEX.md").read_text(encoding="utf-8-sig")
        for token in ["固定五件", "本人与 AI 分工", "TASK-ALIGNMENT", "RUNID-ALIGNMENT",
                      "LEAVE-ONE-OUT", "blind-review", "H-RECOMPUTE"]:
            self.assertIn(token, index)
        decision = (OUT / "EXTENSION-DECISION.md").read_text(encoding="utf-8-sig")
        self.assertIn("本轮不启动", decision)


if __name__ == "__main__":
    unittest.main()
