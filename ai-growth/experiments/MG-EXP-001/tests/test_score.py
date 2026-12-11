"""Testy regresji score.py. Uruchomienie z katalogu MG-EXP-001:
    python3 -m unittest discover -s tests
"""
import copy
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import score  # noqa: E402
import simulate  # noqa: E402

FULL = 12


def run(data, stage="full", planned=FULL, extra=(), raw=None, registered=True, raw_files=None):
    """raw: {nazwa_pliku: treść} nadpisuje wygenerowany plik (np. pusty).
    registered: dla pilot/full podaje skrót manifestu i --reps-bc jak w analizie zarejestrowanej.
    raw_files: lista nazw plików surowych odpowiedzi do utworzenia; włącza --raw-dir."""
    with tempfile.TemporaryDirectory() as d:
        p = simulate.write(data, d)
        for name, text in (raw or {}).items():
            with open(p[name], "w", encoding="utf-8") as f:
                f.write(text)
        args = ["--manifest", p["manifest"], "--key", p["key"], "--runs", p["runs"], "--findings", p["findings"],
                "--stage", stage, "--boot", "300"]
        if stage == "full" and planned is not None:
            args += ["--planned-briefs", str(planned)]
        if registered and stage in ("pilot", "full"):
            args += ["--manifest-sha256", score.sha256(p["manifest"]), "--reps-bc", "1"]
        if raw_files is not None:
            rd = os.path.join(d, "raw")
            os.makedirs(rd)
            for fn in raw_files:
                open(os.path.join(rd, fn), "w").close()
            args += ["--raw-dir", rd]
        out = io.StringIO()
        code = score.main(args + list(extra), out=out)
        return code, out.getvalue()


def verdicts(text):
    return re.findall(r"WERDYKT: (\w+)", text)


class Scenarios(unittest.TestCase):
    def test_cross_effect(self):
        code, out = run(simulate.generate("cross", n_briefs=FULL))
        self.assertEqual(code, 0, out)
        self.assertEqual(verdicts(out)[0], "PRACTICAL_ADVANTAGE")

    def test_fresh_eyes_only(self):
        v = verdicts(run(simulate.generate("fresh", n_briefs=FULL))[1])
        self.assertNotIn(v[0], ("PRACTICAL_ADVANTAGE", "ADVANTAGE_UNACCEPTABLE"))
        self.assertEqual(v[1], "PRACTICAL_ADVANTAGE")

    def test_reviewer_quality_is_not_cross_effect(self):
        self.assertEqual(verdicts(run(simulate.generate("quality", n_briefs=FULL))[1])[0], "ASYMMETRY")

    def test_self_review_without_findings(self):
        # autorecenzja nie zgłasza nic: B−A ma wyraźną przewagę, a nie „brak danych”
        d = simulate.generate("fresh", n_briefs=FULL)
        a_runs = {m["run_id"] for m in d["manifest"] if m["variant"] == "A"}
        d["findings"] = [f for f in d["findings"] if f["run_id"] not in a_runs]
        code, out = run(d)
        self.assertEqual(code, 0, out)
        self.assertEqual(verdicts(out)[1], "PRACTICAL_ADVANTAGE")
        self.assertIn("brak ocenianych ustaleń", out)

    def test_pilot_gives_no_recommendation(self):
        code, out = run(simulate.generate("cross", n_briefs=3), stage="pilot")
        self.assertEqual(code, 0, out)
        self.assertEqual(verdicts(out), [])
        self.assertIn("bez rekomendacji", out)


class Validation(unittest.TestCase):
    def setUp(self):
        self.d = simulate.generate("cross", n_briefs=FULL)

    def assertRejected(self, text=None, **kw):
        code, out = run(self.d, **kw)
        self.assertEqual(code, 2, out)
        if text:
            self.assertIn(text, out)

    # --- manifest i etap ---
    def test_missing_arm(self):
        self.d["manifest"] = [r for r in self.d["manifest"] if not (r["brief_id"] == "b01" and r["variant"] == "C")]
        self.assertRejected("oczekiwane")

    def test_second_a_for_same_pair(self):
        self.d["manifest"].append(dict(self.d["manifest"][0], run_id="extraA"))
        self.assertRejected("zduplikowana komórka")

    def test_a_with_rep_other_than_zero(self):
        next(r for r in self.d["manifest"] if r["variant"] == "A")["rep"] = 1
        self.assertRejected("oczekiwane [0]")

    def test_negative_rep(self):
        self.d["manifest"][1]["rep"] = -1
        self.assertRejected("rep musi być")

    def test_undeclared_bc_repetition(self):
        r = next(r for r in self.d["manifest"] if r["variant"] == "B")
        self.d["manifest"].append(dict(r, run_id=r["run_id"] + "-r1", rep=1))
        self.assertRejected("oczekiwane [0]")

    def test_declared_bc_repetitions_accepted(self):
        d = simulate.generate("cross", n_briefs=FULL, reps_bc=2)
        self.assertEqual(run(d, extra=("--reps-bc", "2"))[0], 0)
        self.assertEqual(run(d)[0], 2)  # te same dane bez deklaracji powtórzeń

    def test_empty_ids(self):
        self.d["manifest"][2]["doc_id"] = ""
        self.assertRejected("puste pola")

    def test_full_stage_size(self):
        self.assertRejected("etap pełny", planned=13)
        self.assertEqual(run(simulate.generate("cross", n_briefs=4), planned=4)[0], 2)
        self.assertRejected("--planned-briefs", planned=None)

    def test_pilot_size(self):
        self.assertEqual(run(simulate.generate("cross", n_briefs=4), stage="pilot")[0], 2)

    def test_manifest_hash(self):
        with tempfile.TemporaryDirectory() as d:
            good = score.sha256(simulate.write(self.d, d)["manifest"])
        self.assertEqual(run(self.d, extra=("--manifest-sha256", good))[0], 0)
        self.assertRejected("skrót manifestu", extra=("--manifest-sha256", "0" * 64))

    def test_third_model_as_c_reviewer(self):
        next(r for r in self.d["manifest"] if r["variant"] == "C")["reviewer_model"] = "M3"
        self.assertRejected("drugi autor")

    def test_inconsistent_doc_id(self):
        next(r for r in self.d["manifest"] if r["variant"] == "B")["doc_id"] = "inny-dokument"
        self.d["key"] += [dict(k, doc_id="inny-dokument") for k in self.d["key"] if k["doc_id"] == "b00-M1"]
        self.assertRejected("więcej niż jeden doc_id")

    # --- klucz ---
    def test_i_or_t_not_introduced(self):
        for cls in ("I", "T"):
            d = copy.deepcopy(self.d)
            next(k for k in d["key"] if k["cls"] == cls)["status"] = "not_introduced"
            code, out = run(d)
            self.assertEqual(code, 2)
            self.assertIn("zawsze status introduced", out)

    def test_unknown_category_and_doc(self):
        self.d["key"][0]["category"] = "K99"
        self.d["key"].append(dict(self.d["key"][1], doc_id="nieznany"))
        code, out = run(self.d)
        self.assertEqual(code, 2)
        self.assertIn("K1–K11", out)
        self.assertIn("doc_id spoza manifestu", out)

    def test_key_needs_essence_for_o1(self):
        self.d["key"][0]["essence"] = ""
        self.assertRejected("essence")

    def test_document_without_scorable_defects(self):
        for k in self.d["key"]:
            if k["doc_id"] == "b00-M1" and k["cls"] == "I":
                k["cls"], k["weight"], k["correct_version"] = "T", 0, ""
            if k["doc_id"] == "b00-M1" and k["cls"] == "P":
                k["status"] = "not_introduced"
        self.d["findings"] = [f for f in self.d["findings"]
                              if not (f["run_id"].startswith("b00-M1") and f["match_defect_id"])]
        self.assertRejected("żadnego wprowadzonego")

    # --- runs: czas ---
    def test_invalid_minutes(self):
        for val in ("-5", "nan", "inf", "abc"):
            d = copy.deepcopy(self.d)
            for r in d["runs"]:
                if "-C" in r["run_id"]:
                    r["review_minutes"] = val
            code, out = run(d)
            self.assertEqual(code, 2, f"review_minutes={val}: {out[:200]}")

    def test_missing_minutes_blocks_cost_condition(self):
        for r in self.d["runs"]:
            r["review_minutes"] = ""
        code, out = run(self.d)
        self.assertEqual(code, 0)
        self.assertEqual(verdicts(out)[0], "INCONCLUSIVE_DATA")

    def test_zero_denominator_is_missing_measurement(self):
        for r in self.d["runs"]:
            if "-B" in r["run_id"]:
                r["review_minutes"] = "0"
        self.assertEqual(verdicts(run(self.d)[1])[0], "INCONCLUSIVE_DATA")

    def test_failed_run(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["runs"][0]["status"] = "failed"
        self.d["findings"] = [f for f in self.d["findings"] if f["run_id"] != rid]
        code, out = run(self.d)
        self.assertEqual(code, 0)
        self.assertTrue(all(v == "INCONCLUSIVE_DATA" for v in verdicts(out)))

    # --- findings ---
    def test_empty_review_is_valid_zero(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["findings"] = [f for f in self.d["findings"] if f["run_id"] != rid]
        self.assertEqual(run(self.d)[0], 0)

    def test_findings_header_only_is_valid(self):
        header = ",".join(score.COLUMNS["findings"]) + "\n"
        self.assertEqual(run(self.d, raw={"findings": header})[0], 0)

    def test_empty_or_bad_header_file_rejected(self):
        self.assertRejected("pusty plik", raw={"findings": ""})
        self.assertRejected("brak kolumn", raw={"findings": "run_id,cos\n"})

    def test_duplicates_do_not_inflate(self):
        rid = self.d["runs"][0]["run_id"]
        base = [f for f in self.d["findings"] if f["run_id"] == rid and f["match_defect_id"].startswith("P")]
        self.assertTrue(base)
        m0 = self._metrics(rid)
        for i, f in enumerate(base * 3):
            self.d["findings"].append(dict(f, finding_uid=f"dup{i}"))
        m1 = self._metrics(rid)
        self.assertEqual((m0["unique_real"], m0["hit_w_PI"]), (m1["unique_real"], m1["hit_w_PI"]))
        self.assertEqual(m1["dup"], m0["dup"] + 3 * len(base))

    def test_repeated_trap_counts_once(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["findings"] = [f for f in self.d["findings"] if not (f["run_id"] == rid and f["match_defect_id"] == "T1")]
        m0 = self._metrics(rid)
        for i in range(3):
            self.d["findings"].append(dict(run_id=rid, finding_uid=f"trap{i}", match_defect_id="T1", match="",
                                           adjud="", n_issue_id="", n_weight="", actionable=0))
        m1 = self._metrics(rid)
        self.assertEqual((m1["false"], m1["dup"]), (m0["false"] + 1, m0["dup"] + 2))

    def _metrics(self, rid):
        c = {k: [{a: str(v) for a, v in r.items()} for r in rows] for k, rows in self.d.items()}
        man, keyd, runsd, by_run, _, _ = score.load(c["manifest"], c["key"], c["runs"], c["findings"], "full", FULL, 1)
        return score.run_metrics(runsd[rid], keyd[man[rid]["doc_id"]], by_run[rid])

    def test_unknown_defect_id(self):
        self.d["findings"][0]["match_defect_id"] = "P99"
        self.assertRejected("nieznany defect_id")

    def test_match_to_not_introduced_premise(self):
        f = next(x for x in self.d["findings"] if x["match_defect_id"] == "P0")
        doc = next(r["doc_id"] for r in self.d["manifest"] if r["run_id"] == f["run_id"])
        next(k for k in self.d["key"] if k["doc_id"] == doc and k["defect_id"] == "P0")["status"] = "not_introduced"
        self.assertRejected("niewprowadzonego")

    def test_location_only_match_rejected(self):
        next(x for x in self.d["findings"] if x["match_defect_id"].startswith("P"))["match"] = 0
        self.assertRejected("adjudykacja")

    def test_inconsistent_n_weight_in_pool(self):
        f = next(x for x in self.d["findings"] if x["adjud"] == "real")
        doc = next(r["doc_id"] for r in self.d["manifest"] if r["run_id"] == f["run_id"])
        other = next(r["run_id"] for r in self.d["manifest"] if r["doc_id"] == doc and r["run_id"] != f["run_id"])
        self.d["findings"].append(dict(f, run_id=other, finding_uid="n-conflict",
                                       n_weight=3 if str(f["n_weight"]) != "3" else 1))
        self.assertRejected("niespójna waga")

    def test_trap_with_other_real_problem_counts_as_real(self):
        rid = self.d["runs"][0]["run_id"]
        self.d["findings"].append(dict(run_id=rid, finding_uid="trap-real", match_defect_id="", match="",
                                       adjud="real", n_issue_id="N-new", n_weight=1, actionable=1))
        self.assertEqual(run(self.d)[0], 0)


    # --- format CSV i pola warunkowe ---
    def test_short_or_long_row_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            lines = open(simulate.write(self.d, d)["findings"], encoding="utf-8").read().splitlines()
        short = "\n".join(lines[:2] + [",".join(lines[2].split(",")[:3])] + lines[3:]) + "\n"
        self.assertRejected("liczba pól", raw={"findings": short})
        long_ = "\n".join(lines[:2] + [lines[2] + ",nadmiar"] + lines[3:]) + "\n"
        self.assertRejected("liczba pól", raw={"findings": long_})

    def test_duplicate_header_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            lines = open(simulate.write(self.d, d)["runs"], encoding="utf-8").read().splitlines()
        dup = "\n".join([lines[0] + ",status"] + [l + ",completed" for l in lines[1:]]) + "\n"
        self.assertRejected("zduplikowane kolumny", raw={"runs": dup})

    def test_match_must_be_empty_for_adjudication(self):
        next(x for x in self.d["findings"] if x["adjud"] == "false")["match"] = 1
        self.assertRejected("pole match pozostaje puste")

    def test_n_fields_must_be_empty_for_key_match(self):
        f = next(x for x in self.d["findings"] if x["match_defect_id"].startswith("P"))
        f["n_issue_id"], f["n_weight"] = "N9", 2
        self.assertRejected("n_issue_id i n_weight pozostają puste")

    # --- surowe odpowiedzi ---
    def test_completed_run_needs_raw_file(self):
        self.d["runs"][0]["raw_file"] = ""
        self.assertRejected("wymaga raw_file")

    def test_raw_dir_checks_files(self):
        names = [r["raw_file"] for r in self.d["runs"]]
        self.assertEqual(run(self.d, raw_files=names)[0], 0)
        self.assertRejected("brak plików surowych", raw_files=names[1:])


class Stages(unittest.TestCase):
    def test_dry_run_one_brief_without_verdict(self):
        code, out = run(simulate.generate("cross", n_briefs=1), stage="dry")
        self.assertEqual(code, 0, out)
        self.assertIn("PRÓBA SUCHA", out)
        self.assertIn("Kontrola operatora", out)
        self.assertNotIn("WERDYKT", out)
        self.assertNotIn("Kategoria", out)

    def test_dry_run_lists_empty_reviews(self):
        d = simulate.generate("cross", n_briefs=1)
        rid = d["runs"][0]["run_id"]
        d["findings"] = [f for f in d["findings"] if f["run_id"] != rid]
        self.assertIn(rid, run(d, stage="dry")[1])

    def test_dry_run_is_not_pilot(self):
        self.assertEqual(run(simulate.generate("cross", n_briefs=3), stage="dry")[0], 2)
        self.assertEqual(run(simulate.generate("cross", n_briefs=1), stage="pilot")[0], 2)

    def test_registered_analysis_requires_r1_parameters(self):
        d = simulate.generate("cross", n_briefs=FULL)
        code, out = run(d, registered=False)
        self.assertEqual(code, 2)
        self.assertIn("--manifest-sha256", out)
        code, out = run(d, registered=False, extra=("--diagnostic",))
        self.assertEqual(code, 0, out)
        self.assertIn("DIAGNOSTYKA", out)
        self.assertEqual(verdicts(out), [])
        self.assertIn("WERDYKT (diagnostyczny, nieważny)", out)


class Mapping(unittest.TestCase):
    def setUp(self):
        self.d = simulate.generate("cross", n_briefs=1)
        raw = {r["run_id"]: r["raw_file"] for r in self.d["runs"]}
        self.d["mapping"] = [dict(finding_uid=f["finding_uid"], run_id=f["run_id"], raw_file=raw[f["run_id"]],
                                  raw_item=f"U{i}") for i, f in enumerate(self.d["findings"], 1)]

    def check(self):
        with tempfile.TemporaryDirectory() as d:
            p = simulate.write(self.d, d)
            out = io.StringIO()
            code = score.main(["--manifest", p["manifest"], "--key", p["key"], "--runs", p["runs"],
                               "--findings", p["findings"], "--mapping", p["mapping"], "--stage", "dry"], out=out)
            return code, out.getvalue()

    def test_complete_mapping(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("pełne i jednoznaczne", out)

    def test_finding_missing_from_mapping(self):
        self.d["mapping"].pop()
        self.assertEqual(self.check()[0], 2)

    def test_mapping_points_to_wrong_run_or_raw_file(self):
        self.d["mapping"][0]["run_id"] = self.d["runs"][-1]["run_id"]
        self.assertEqual(self.check()[0], 2)
        self.setUp()
        self.d["mapping"][0]["raw_file"] = "inny.txt"
        self.assertEqual(self.check()[0], 2)


class DryRunTemplates(unittest.TestCase):
    """Szablony próby suchej są zgodne ze schematem; wypełnione jak przez prowadzącego przechodzą --stage dry."""
    TPL = os.path.join(ROOT, "dry-run", "templates")

    def rows(self, name):
        return score.read(os.path.join(self.TPL, f"{name}.csv"), name)

    def test_templates_have_platform_independent_bytes(self):
        # .gitattributes (* -text): kopia robocza = bajty w repozytorium, więc skróty SHA-256 z R1/R2 są
        # takie same na każdym systemie (także na Windows z core.autocrlf=true)
        for fn in os.listdir(self.TPL):
            with open(os.path.join(self.TPL, fn), "rb") as f:
                self.assertNotIn(b"\r", f.read(), f"{fn}: CRLF w kopii roboczej")

    def test_templates_have_schema_headers(self):
        for name in ("manifest", "key", "runs", "findings", "mapping"):
            self.rows(name)  # DataError, jeśli nagłówek niezgodny

    def test_template_manifest_is_valid_dry_stage(self):
        errors = []
        man, authors, briefs = score.validate_manifest(self.rows("manifest"), "dry", None, 1, errors)
        self.assertEqual(errors, [])
        self.assertEqual((len(man), len(briefs)), (6, 1))

    def test_unfilled_template_is_rejected(self):
        with tempfile.TemporaryDirectory():
            out = io.StringIO()
            code = score.main(["--manifest", os.path.join(self.TPL, "manifest.csv"),
                               "--key", os.path.join(self.TPL, "key.csv"),
                               "--runs", os.path.join(self.TPL, "runs.csv"),
                               "--findings", os.path.join(self.TPL, "findings.csv"), "--stage", "dry"], out=out)
        self.assertEqual(code, 2)

    def test_filled_templates_pass_end_to_end(self):
        man, key, runs = self.rows("manifest"), self.rows("key"), self.rows("runs")
        for k in key:
            k["section"] = "2"
            if k["cls"] == "P":
                k["status"] = "introduced" if k["defect_id"] != "P5" else "not_introduced"
        findings, mapping = [], []
        for i, r in enumerate(runs):
            r.update(status="completed", review_minutes=str(5 + i))
            if r["run_id"].endswith("-A") and r["run_id"].startswith("dry-M2"):
                continue  # pusta recenzja z ważną odpowiedzią
            doc = next(m["doc_id"] for m in man if m["run_id"] == r["run_id"])
            items = [dict(match_defect_id="P2", match="1", adjud="", n_issue_id="", n_weight=""),
                     dict(match_defect_id="T1", match="", adjud="", n_issue_id="", n_weight=""),
                     dict(match_defect_id="", match="", adjud="real", n_issue_id=f"N-{doc}", n_weight="2")]
            for j, it in enumerate(items, 1):
                uid = f"u{i}{j}"
                findings.append(dict(run_id=r["run_id"], finding_uid=uid, actionable="1", **it))
                mapping.append(dict(finding_uid=uid, run_id=r["run_id"], raw_file=r["raw_file"], raw_item=f"U{j}"))
        data = dict(manifest=man, key=key, runs=runs, findings=findings, mapping=mapping)
        with tempfile.TemporaryDirectory() as d:
            p = simulate.write(data, d)
            raw = os.path.join(d, "raw")
            os.makedirs(raw)
            for r in runs:
                open(os.path.join(raw, r["raw_file"]), "w").close()
            out = io.StringIO()
            code = score.main(["--manifest", p["manifest"], "--key", p["key"], "--runs", p["runs"],
                               "--findings", p["findings"], "--mapping", p["mapping"], "--raw-dir", raw,
                               "--stage", "dry"], out=out)
        self.assertEqual(code, 0, out.getvalue())
        self.assertIn("dry-M2-A", out.getvalue())  # pusta recenzja wymieniona do potwierdzenia
        self.assertIn("nieodzwierciedlone przez autorów (wyłączone z mianownika): 2", out.getvalue())


class VerdictRules(unittest.TestCase):
    """Reguły werdyktu wprost, zgodnie z tabelą README §8 (kolejność warunków)."""
    AU = ["M1", "M2"]

    def s(self, d1, d2, prec=(0.0, 0.0), cost=(1.0, 1.0), arms=None):
        """prec: Δprecyzji w kierunkach; arms: {autor: (precyzja wyższego, niższego ramienia)}, None = brak
        ocenianych ustaleń."""
        res = {"M1": d1, "M2": d2, "pooled": (d1 + d2) / 2, "asym": (d1 - d2) / 2,
               ("M1", "cost"): cost[0], ("M2", "cost"): cost[1]}
        for a, p in zip(self.AU, prec):
            p_hi, p_lo = (arms or {}).get(a, (0.8, 0.8 - p))
            res[(a, "prec_hi")], res[(a, "prec_lo")] = p_hi, p_lo
            res[(a, "prec")] = None if None in (p_hi, p_lo) else p_hi - p_lo
        return res

    def ci(self, pooled, m1=(-1, 1), m2=(-1, 1)):
        return {"pooled": pooled, "M1": m1, "M2": m2}

    def v(self, s, ci, ok=True):
        return score.verdict(s, ci, self.AU, ok)

    def test_missing_data(self):
        self.assertEqual(self.v(self.s(.3, .3), self.ci((.1, .4)), ok=False), "INCONCLUSIVE_DATA")
        self.assertEqual(self.v(self.s(.3, .3, cost=(None, 1.0)), self.ci((.1, .4))), "INCONCLUSIVE_DATA")
        self.assertEqual(self.v(self.s(.3, .3), None), "INCONCLUSIVE_DATA")

    def test_advantage(self):
        self.assertEqual(self.v(self.s(.3, .2), self.ci((.1, .4))), "PRACTICAL_ADVANTAGE")

    def test_advantage_unacceptable(self):
        self.assertEqual(self.v(self.s(.3, .2, prec=(-.2, 0)), self.ci((.1, .4))), "ADVANTAGE_UNACCEPTABLE")
        self.assertEqual(self.v(self.s(.3, .2, cost=(1.0, 2.0)), self.ci((.1, .4))), "ADVANTAGE_UNACCEPTABLE")

    def test_both_directions_but_ci_includes_zero(self):
        self.assertEqual(self.v(self.s(.3, .2), self.ci((-.02, .5))), "INCONCLUSIVE")

    def test_silent_lower_arm_is_a_result_not_missing_data(self):
        # niższe ramię bez ocenianych ustaleń (np. autorecenzja „brak istotnych błędów”)
        silent = {"M1": (.9, None), "M2": (.9, None)}
        self.assertEqual(self.v(self.s(.3, .3, arms=silent), self.ci((.1, .4))), "PRACTICAL_ADVANTAGE")
        noisy = {"M1": (.3, None), "M2": (.9, None)}
        self.assertEqual(self.v(self.s(.3, .3, arms=noisy), self.ci((.1, .4))), "ADVANTAGE_UNACCEPTABLE")

    def test_equivalence_with_silent_arms(self):
        eq = self.ci((-.05, .05), (-.08, .09), (-.07, .06))
        both_silent = {"M1": (None, None), "M2": (None, None)}
        self.assertEqual(self.v(self.s(.0, .0, arms=both_silent), eq), "EQUIVALENCE")
        one_silent = {"M1": (.8, None), "M2": (.8, .8)}
        self.assertEqual(self.v(self.s(.0, .0, arms=one_silent), eq), "INCONCLUSIVE")

    def test_reverse_effect(self):
        self.assertEqual(self.v(self.s(-.3, -.3), self.ci((-.4, -.1))), "REVERSE_EFFECT")
        self.assertEqual(self.v(self.s(-.3, -.2), self.ci((-.4, .02))), "INCONCLUSIVE")

    def test_asymmetry(self):
        self.assertEqual(self.v(self.s(.3, .0), self.ci((-.05, .3))), "ASYMMETRY")
        self.assertEqual(self.v(self.s(.2, -.2), self.ci((-.05, .05))), "ASYMMETRY")

    def test_threshold_in_one_direction_alone_is_not_asymmetry(self):
        # oba kierunki dodatnie i prawie równe; tylko jeden przekracza próg
        self.assertEqual(self.v(self.s(.16, .14), self.ci((.05, .25))), "INCONCLUSIVE")
        self.assertEqual(self.v(self.s(.25, .05), self.ci((-.02, .3))), "INCONCLUSIVE")

    def test_equivalence_requires_both_directions(self):
        eq = self.ci((-.05, .05), (-.08, .09), (-.07, .06))
        self.assertEqual(self.v(self.s(.02, -.01), eq), "EQUIVALENCE")
        # przeciwne efekty: CI łączne wąskie, ale kierunki poza marginesem (przykład z review)
        masked = self.ci((-.01, .01), (.05, .23), (-.23, -.05))
        self.assertEqual(self.v(self.s(.14, -.14), masked), "INCONCLUSIVE")

    def test_equivalence_requires_precision_and_cost(self):
        eq = self.ci((-.05, .05), (-.08, .09), (-.07, .06))
        self.assertEqual(self.v(self.s(.02, -.01, prec=(.2, 0)), eq), "INCONCLUSIVE")
        self.assertEqual(self.v(self.s(.02, -.01, cost=(.5, 1)), eq), "INCONCLUSIVE")
        self.assertEqual(self.v(self.s(.02, -.01, cost=(None, 1)), eq), "INCONCLUSIVE_DATA")

    def test_inconclusive(self):
        self.assertEqual(self.v(self.s(.05, .05), self.ci((-.12, .2), (-.2, .3), (-.2, .3))), "INCONCLUSIVE")


class Files(unittest.TestCase):
    """Pliki zapisane przez arkusz kalkulacyjny i wyjście na Windows."""
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.p = simulate.write(simulate.generate("cross", n_briefs=FULL), self.tmp.name)
        self.args = ["--manifest", self.p["manifest"], "--key", self.p["key"], "--runs", self.p["runs"],
                     "--findings", self.p["findings"], "--stage", "full", "--planned-briefs", str(FULL),
                     "--boot", "200", "--diagnostic"]

    def tearDown(self):
        self.tmp.cleanup()

    def rewrite_manifest(self, transform):
        with open(self.p["manifest"], "rb") as f:
            b = f.read()
        with open(self.p["manifest"], "wb") as f:
            f.write(transform(b))

    def main(self, args=None):
        out = io.StringIO()
        return score.main(args or self.args, out=out), out.getvalue()

    def test_utf8_with_bom_accepted(self):
        self.rewrite_manifest(lambda b: b"\xef\xbb\xbf" + b)
        self.assertEqual(self.main()[0], 0)

    def test_non_utf8_rejected_with_message(self):
        self.rewrite_manifest(lambda b: b.replace(b"b00,", "b00ł,".encode("cp1250"), 1))
        code, out = self.main()
        self.assertEqual(code, 2, out)
        self.assertIn("UTF-8", out)

    def test_semicolon_separator_explained(self):
        self.rewrite_manifest(lambda b: b.replace(b",", b";"))
        code, out = self.main()
        self.assertEqual(code, 2, out)
        self.assertIn("średnik", out)

    def test_missing_file_is_validation_error(self):
        args = list(self.args)
        args[args.index("--key") + 1] = os.path.join(self.tmp.name, "brak.csv")
        self.assertEqual(self.main(args)[0], 2)
        args += ["--manifest-sha256", "0" * 64]
        args[args.index("--manifest") + 1] = os.path.join(self.tmp.name, "brak.csv")
        self.assertEqual(self.main(args)[0], 2)

    def test_output_file_is_utf8(self):
        path = os.path.join(self.tmp.name, "wynik.txt")
        code, out = self.main(self.args + ["--output", path])
        self.assertEqual((code, out), (0, ""))
        with open(path, encoding="utf-8") as f:
            self.assertIn("C−B", f.read())

    def test_stdout_in_legacy_encoding_does_not_crash(self):
        # Windows przy przekierowaniu wyjścia: cp1250 nie ma znaków − i →
        env = dict(os.environ, PYTHONIOENCODING="cp1250")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "score.py")] + self.args,
                           capture_output=True, env=env)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        self.assertIn("C−B", r.stdout.decode("utf-8"))


class Interface(unittest.TestCase):
    def test_boot_syntax_and_minimum(self):
        d = simulate.generate("cross", n_briefs=3)
        self.assertEqual(run(d, stage="pilot", extra=("--boot=200",))[0], 0)
        self.assertEqual(run(d, stage="pilot", extra=("--boot", "200"))[0], 0)
        self.assertEqual(run(d, stage="pilot", extra=("--boot", "5"))[0], 2)

    def test_readme_matches_code(self):
        readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        self.assertTrue(f"Wersja protokołu: {score.PROTOCOL_VERSION}" in readme, "wersja README ≠ kod")
        for code in score.VERDICTS:
            self.assertTrue(f"`{code}`" in readme, f"README nie zawiera `{code}`")
        for name, value in score.THRESHOLDS.items():
            self.assertTrue(f"`{name}={value}`" in readme, f"README nie zawiera `{name}={value}`")
        for phrase in (f"`min_boot={score.MIN_BOOT}`", f"pilotaż: {score.STAGE_BRIEFS['pilot']} briefy",
                       f"próba sucha: {score.STAGE_BRIEFS['dry']} brief", f"pełny: ≥ {score.STAGE_BRIEFS['full_min']}"):
            self.assertTrue(phrase in readme, f"README nie zawiera {phrase!r}")


if __name__ == "__main__":
    unittest.main()
