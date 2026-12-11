"""Generator danych syntetycznych MG-EXP-001 w schemacie z material.md §5.

Służy wyłącznie do testów skryptu i przykładów. Nie są to wyniki eksperymentu.
"""
import csv
import os
import random

SCENARIOS = {
    # prawdopodobieństwo wykrycia błędu z klucza: (autor, wariant)
    "cross": {("M1", "A"): .30, ("M1", "B"): .40, ("M1", "C"): .80,
              ("M2", "A"): .30, ("M2", "B"): .40, ("M2", "C"): .80},
    "fresh": {("M1", "A"): .20, ("M1", "B"): .65, ("M1", "C"): .65,
              ("M2", "A"): .20, ("M2", "B"): .65, ("M2", "C"): .65},
    "quality": {("M1", "A"): .40, ("M1", "B"): .40, ("M1", "C"): .85,
                ("M2", "A"): .85, ("M2", "B"): .85, ("M2", "C"): .40},
}


def generate(scenario, n_briefs=12, seed=7, reps_bc=1):
    rng = random.Random(seed)
    q = SCENARIOS[scenario]
    other = {"M1": "M2", "M2": "M1"}
    manifest, key, runs, findings = [], [], [], []
    for b in range(n_briefs):
        bid = f"b{b:02d}"
        for au in ("M1", "M2"):
            doc = f"{bid}-{au}"
            defects = [(f"P{i}", "P", rng.choice([1, 2, 3])) for i in range(4)] + \
                      [(f"I{i}", "I", rng.choice([1, 2])) for i in range(2)] + [("T1", "T", 0)]
            for did, c, w in defects:
                key.append(dict(doc_id=doc, defect_id=did, cls=c, category="K1", weight=w, status="introduced",
                                section="2", essence=f"syntetyczna istota {did}",
                                correct_version="" if c == "T" else f"poprawna wersja {did}"))
            for v in "ABC":
                for rep in range(1 if v == "A" else reps_bc):
                    rid = f"{doc}-{v}{rep}"
                    manifest.append(dict(run_id=rid, brief_id=bid, doc_id=doc, author_model=au, variant=v,
                                         reviewer_model=other[au] if v == "C" else au, rep=rep))
                    runs.append(dict(run_id=rid, status="completed", review_minutes=rng.randint(6, 12),
                                     raw_file=f"{rid}.txt"))
                    n = 0
                    for did, c, w in defects:
                        if c != "T" and rng.random() < q[(au, v)]:
                            n += 1
                            findings.append(dict(run_id=rid, finding_uid=f"{rid}-{n}", match_defect_id=did, match=1,
                                                 adjud="", n_issue_id="", n_weight="", actionable=1))
                    if rng.random() < .3:
                        n += 1
                        findings.append(dict(run_id=rid, finding_uid=f"{rid}-{n}", match_defect_id="T1", match="",
                                             adjud="", n_issue_id="", n_weight="", actionable=0))
                    n += 1
                    adj = rng.choice(["real", "false", "neutral"])
                    findings.append(dict(run_id=rid, finding_uid=f"{rid}-{n}", match_defect_id="", match="", adjud=adj,
                                         n_issue_id=f"N-{doc}" if adj == "real" else "",
                                         n_weight=2 if adj == "real" else "", actionable=1))
    return dict(manifest=manifest, key=key, runs=runs, findings=findings)


def write(data, folder):
    os.makedirs(folder, exist_ok=True)
    paths = {}
    for name, rows in data.items():
        path = os.path.join(folder, f"{name}.csv")
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        paths[name] = path
    return paths
