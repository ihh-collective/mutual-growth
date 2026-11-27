"""Testy regresji score.py. Uruchomienie z katalogu MG-EXP-001:
    python3 -m unittest discover -s tests
"""
import copy
import io
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import score  # noqa: E402
import simulate  # noqa: E402


def run(data, stage="full", extra=()):
    with tempfile.TemporaryDirectory() as d:
        p = simulate.write(data, d)
        out = io.StringIO()
        code = score.main(["--manifest", p["manifest"], "--key", p["key"], "--runs", p["runs"],
                           "--findings", p["findings"], "--stage", stage, "--boot", "300", *extra], out=out)
        return code, out.getvalue()


def verdicts(text):
    return re.findall(r"WERDYKT: (\w+)", text)


class Scenarios(unittest.TestCase):
    def test_cross_effect(self):
        code, out = run(simulate.generate("cross"))
        self.assertEqual(code, 0)
        self.assertEqual(verdicts(out)[0], "PRACTICAL_ADVANTAGE")

    def test_fresh_eyes_only(self):
        code, out = run(simulate.generate("fresh"))
        v = verdicts(out)
        self.assertNotIn(v[0], ("PRACTICAL_ADVANTAGE", "ADVANTAGE_UNACCEPTABLE"))
        self.assertEqual(v[1], "PRACTICAL_ADVANTAGE")

    def test_reviewer_quality_is_not_cross_effect(self):
        code, out = run(simulate.generate("quality"))
        self.assertEqual(verdicts(out)[0], "ASYMMETRY")

    def test_pilot_gives_no_recommendation(self):
        code, out = run(simulate.generate("cross"), stage="pilot")
        self.assertEqual(verdicts(out), [])
        self.assertIn("bez rekomendacji", out)


class Validation(unittest.TestCase):
    def setUp(self):
        self.d = simulate.generate("cross", n_briefs=4)

    def test_missing_arm_in_manifest(self):
        self.d["manifest"] = [r for r in self.d["manifest"] if not (r["brief_id"] == "b01" and r["variant"] == "C")]
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("pełnej macierzy", out)

    def test_failed_run_gives_inconclusive_data(self):
        self.d["runs"][0]["status"] = "failed"
        self.d["findings"] = [f for f in self.d["findings"] if f["run_id"] != self.d["runs"][0]["run_id"]]
        code, out = run(self.d)
        self.assertEqual(code, 0)
        self.assertTrue(all(v == "INCONCLUSIVE_DATA" for v in verdicts(out)))

    def test_empty_review_is_valid_zero(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["findings"] = [f for f in self.d["findings"] if f["run_id"] != rid]
        code, out = run(self.d)
        self.assertEqual(code, 0)

    def test_duplicates_do_not_inflate(self):
        rid = self.d["runs"][0]["run_id"]
        base = [f for f in self.d["findings"] if f["run_id"] == rid and f["match_defect_id"].startswith("P")]
        self.assertTrue(base)
        m0 = self._metrics(rid)
        for i, f in enumerate(base * 3):
            g = copy.deepcopy(f)
            g["finding_uid"] = f"dup{i}"
            self.d["findings"].append(g)
        m1 = self._metrics(rid)
        self.assertEqual(m0["unique_real"], m1["unique_real"])
        self.assertEqual(m0["hit_w_PI"], m1["hit_w_PI"])
        self.assertEqual(m1["dup"], m0["dup"] + 3 * len(base))

    def _metrics(self, rid):
        as_csv = {k: [{c: str(v) for c, v in r.items()} for r in rows] for k, rows in self.d.items()}
        man, keyd, runsd, by_run, _, _ = score.load(as_csv["manifest"], as_csv["key"], as_csv["runs"], as_csv["findings"])
        return score.run_metrics(runsd[rid], keyd[man[rid]["doc_id"]], by_run[rid])

    def test_unknown_defect_id(self):
        self.d["findings"][0]["match_defect_id"] = "P99"
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("nieznany defect_id", out)

    def test_match_to_not_introduced_premise(self):
        f = next(x for x in self.d["findings"] if x["match_defect_id"] == "P0")
        doc = next(r["doc_id"] for r in self.d["manifest"] if r["run_id"] == f["run_id"])
        next(k for k in self.d["key"] if k["doc_id"] == doc and k["defect_id"] == "P0")["status"] = "not_introduced"
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("niewprowadzonego", out)

    def test_location_only_match_rejected(self):
        f = next(x for x in self.d["findings"] if x["match_defect_id"].startswith("P"))
        f["match"] = 0
        code, out = run(self.d)
        self.assertEqual(code, 2)

    def test_missing_minutes_blocks_cost_condition(self):
        for r in self.d["runs"]:
            r["review_minutes"] = ""
        code, out = run(self.d)
        self.assertEqual(code, 0)
        self.assertNotIn("WERDYKT: PRACTICAL_ADVANTAGE", out)

    def test_single_author_rejected(self):
        self.d["manifest"] = [r for r in self.d["manifest"] if r["author_model"] == "M1"]
        code, out = run(self.d)
        self.assertEqual(code, 2)

    def test_trap_with_other_real_problem_counts_as_real(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["findings"].append(dict(run_id=rid, finding_uid="trap-real", match_defect_id="", match="", adjud="real",
                                       n_issue_id="N-new", n_weight=1, actionable=1))
        self.assertEqual(run(self.d)[0], 0)

    def test_third_model_as_c_reviewer_rejected(self):
        next(r for r in self.d["manifest"] if r["variant"] == "C")["reviewer_model"] = "M3"
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("drugi autor", out)

    def test_inconsistent_doc_id_rejected(self):
        next(r for r in self.d["manifest"] if r["variant"] == "B")["doc_id"] = "inny-dokument"
        self.d["key"] += [dict(k, doc_id="inny-dokument") for k in self.d["key"] if k["doc_id"] == "b00-M1"]
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("więcej niż jeden doc_id", out)

    def test_document_without_scorable_defects_rejected(self):
        for k in self.d["key"]:
            if k["doc_id"] == "b00-M1" and k["cls"] == "I":
                k["cls"], k["weight"] = "T", 0
            if k["doc_id"] == "b00-M1" and k["cls"] == "P":
                k["status"] = "not_introduced"
        self.d["findings"] = [f for f in self.d["findings"] if not (f["run_id"].startswith("b00-M1") and f["match_defect_id"])]
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("żadnego wprowadzonego", out)


class VerdictRules(unittest.TestCase):
    """Reguły werdyktu wprost, zgodnie z tabelą README §8 (kolejność warunków)."""
    AU = ["M1", "M2"]

    def s(self, d1, d2, prec=(0.0, 0.0), cost=(1.0, 1.0)):
        return {"M1": d1, "M2": d2, "pooled": (d1 + d2) / 2, "asym": (d1 - d2) / 2,
                ("M1", "prec"): prec[0], ("M2", "prec"): prec[1], ("M1", "cost"): cost[0], ("M2", "cost"): cost[1]}

    def v(self, s, ci, ok=True):
        return score.verdict(s, ci, self.AU, ok)

    def test_missing_data(self):
        self.assertEqual(self.v(self.s(.3, .3), (.1, .4), ok=False), "INCONCLUSIVE_DATA")
        self.assertEqual(self.v(self.s(.3, .3, cost=(None, 1.0)), (.1, .4)), "INCONCLUSIVE_DATA")

    def test_advantage(self):
        self.assertEqual(self.v(self.s(.3, .2), (.1, .4)), "PRACTICAL_ADVANTAGE")

    def test_advantage_unacceptable(self):
        self.assertEqual(self.v(self.s(.3, .2, prec=(-.2, 0)), (.1, .4)), "ADVANTAGE_UNACCEPTABLE")
        self.assertEqual(self.v(self.s(.3, .2, cost=(1.0, 2.0)), (.1, .4)), "ADVANTAGE_UNACCEPTABLE")

    def test_both_directions_but_ci_includes_zero_is_inconclusive(self):
        self.assertEqual(self.v(self.s(.3, .2), (-.02, .5)), "INCONCLUSIVE")

    def test_asymmetry(self):
        self.assertEqual(self.v(self.s(.3, .0), (-.05, .3)), "ASYMMETRY")
        self.assertEqual(self.v(self.s(.2, -.2), (-.05, .05)), "ASYMMETRY")

    def test_equivalence_and_inconclusive(self):
        self.assertEqual(self.v(self.s(.02, -.01), (-.08, .09)), "EQUIVALENCE")
        self.assertEqual(self.v(self.s(.05, .05), (-.12, .2)), "INCONCLUSIVE")


class Interface(unittest.TestCase):
    def test_boot_both_syntaxes(self):
        d = simulate.generate("cross", n_briefs=3)
        self.assertEqual(run(d, extra=("--boot=200",))[0], 0)
        self.assertEqual(run(d, extra=("--boot", "200"))[0], 0)

    def test_readme_matches_code(self):
        readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        for code in score.VERDICTS:
            self.assertTrue(f"`{code}`" in readme, f"README nie zawiera `{code}`")
        for name, value in score.THRESHOLDS.items():
            self.assertTrue(f"`{name}={value}`" in readme, f"README nie zawiera `{name}={value}`")


if __name__ == "__main__":
    unittest.main()
