"""Evidence and aggregation boundaries for the approved five-product ranking."""
import copy, json, unittest
from pathlib import Path
from product_ranking import calculate_product_ranking

def fixture():
    products=["WorkBuddy","DSH","Codex","豆包工作","元宝专家模式"]
    counts={
        "WorkBuddy":[(3,3)]*4,"DSH":[(4,4),(3,3),(3,3),(3,3)],
        "Codex":[(3,3),(3,3),(0,3),(3,3)],
        "豆包工作":[(0,5),(2,3),(3,3),(3,3)],
        "元宝专家模式":[(0,0),(3,3),(3,3),(2,3)]}
    records=[]
    for product, cells in counts.items():
        for task,(passed,total) in zip(["T1","T2","T3","T4"],cells):
            for i in range(total):
                records.append({"product":product,"task":task,"record_id":product+task+str(i),
                    "cohort":"current_core","result":"pass" if i<passed else "fail"})
    records.append({"product":"元宝专家模式","task":"T1","record_id":"compat",
        "cohort":"input_incompatible","result":"fail"})
    for i in range(3):
        records.append({"product":"元宝专家模式","task":"T1","record_id":"diagnostic"+str(i),
            "cohort":"diagnostic_current","result":"fail"})
    return {"products":products,"tasks":["T1","T2","T3","T4"],"records":records}

class ProductRankingTests(unittest.TestCase):
    def test_five_products_ranked_and_exact_ties_retained(self):
        rows=calculate_product_ranking(fixture())["ranking"]
        self.assertEqual([(r["product"],r["rank"],r["score"]) for r in rows],[
            ("WorkBuddy",1,100.0),("DSH",1,100.0),("Codex",3,75.0),
            ("豆包工作",4,66.67),("元宝专家模式",4,66.67)])
        self.assertEqual([r["product"] for r in rows if r["provisional"]],["元宝专家模式"])

    def test_compatibility_not_reclassified_or_diagnostics_counted(self):
        data=fixture(); before=copy.deepcopy(data)
        result=calculate_product_ranking(data)
        self.assertEqual(data,before)
        self.assertEqual(result["population"],{"valid_core_runs":60,
            "input_compatibility_observations":1,"excluded_path_diagnostics":3})
        yuanbao=next(r for r in result["ranking"] if r["product"]=="元宝专家模式")
        self.assertEqual(yuanbao["tasks"][0]["record_ids"],["compat"])
        self.assertEqual(yuanbao["tasks"][0]["core_runs"],0)

    def test_unknown_is_rejected_instead_of_becoming_zero(self):
        data=fixture()
        data["records"]=[r for r in data["records"] if r["record_id"]!="compat"]
        with self.assertRaisesRegex(ValueError,"Unknown task result"):
            calculate_product_ranking(data)

    def test_unresolved_run_is_rejected(self):
        data=fixture(); data["records"][0]["result"]="unknown"
        with self.assertRaisesRegex(ValueError,"Unresolved result"):
            calculate_product_ranking(data)

    def test_repeating_same_task_observations_does_not_change_task_weight(self):
        data=fixture(); before=calculate_product_ranking(data)["ranking"]
        extra=[]
        for r in data["records"]:
            if r["product"]=="豆包工作" and r["task"]=="T1" and r["cohort"]=="current_core":
                extra.append({**r,"record_id":r["record_id"]+"-extra"})
        data["records"]+=extra
        after=calculate_product_ranking(data)["ranking"]
        self.assertEqual([(r["product"],r["score_exact"],r["rank"]) for r in before],
                         [(r["product"],r["score_exact"],r["rank"]) for r in after])

    def test_actual_registered_observations_match_approved_scores(self):
        root=Path(__file__).resolve().parents[1]
        data=json.loads((root/"preflight/current-20261229/register.json").read_text(encoding="utf-8-sig"))
        actual=calculate_product_ranking(data)
        self.assertEqual({r["product"]:(r["rank"],r["score_exact"]) for r in actual["ranking"]},
            {"WorkBuddy":(1,"1"),"DSH":(1,"1"),"Codex":(3,"3/4"),
             "豆包工作":(4,"2/3"),"元宝专家模式":(4,"2/3")})

    def test_duplicate_evidence_is_rejected(self):
        data=fixture(); data["records"].append(copy.deepcopy(data["records"][0]))
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            calculate_product_ranking(data)

if __name__=="__main__":
    unittest.main()
