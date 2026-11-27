#!/usr/bin/env python3
"""MG-EXP-001: obliczenie miar i werdyktu według README §6–§7.

Tylko biblioteka standardowa. Użycie:
    python3 score.py key.csv runs.csv findings.csv [--boot 2000] [--seed 1]

key.csv:      doc_id,defect_id,cls,weight,status
              cls: P | I | T (pułapka, weight 0); status: wprowadzona | niewprowadzona
runs.csv:     run_id,doc_id,author_model,variant,reviewer_model,human_minutes
findings.csv: run_id,finding_id,match_defect_id,match,adjud,n_issue_id,n_weight,actionable
              match: 0 | 0.5 | 1 (gdy match_defect_id niepusty)
              adjud (dla niedopasowanych): real | false | neutral
              n_issue_id: identyfikator błędu N po deduplikacji w puli; n_weight: 1–3
"""
import csv
import random
import statistics
import sys
from collections import defaultdict

THRESHOLD = 0.15      # minimalna różnica praktycznie istotna (README §7)
PRECISION_MARGIN = 0.10
COST_RATIO = 1.5


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_metrics(key, runs, findings):
    keyd = defaultdict(dict)
    for k in key:
        keyd[k["doc_id"]][k["defect_id"]] = k
    by_run = defaultdict(list)
    for f in findings:
        by_run[f["run_id"]].append(f)
    out = {}
    for r in runs:
        doc = keyd[r["doc_id"]]
        scored = {d: v for d, v in doc.items()
                  if v["cls"] in ("P", "I") and v["status"] == "wprowadzona"}
        total_w = sum(float(v["weight"]) for v in scored.values())
        best = defaultdict(float)
        real = false = 0
        n_issues = {}
        actionable = 0
        fs = by_run[r["run_id"]]
        for f in fs:
            did = f["match_defect_id"].strip()
            if did:
                cls = doc.get(did, {}).get("cls")
                if cls == "T":
                    false += 1
                elif cls in ("P", "I"):
                    real += 1
                    best[did] = max(best[did], float(f["match"] or 0))
            elif f["adjud"] == "real":
                real += 1
                n_issues[f["n_issue_id"]] = float(f["n_weight"] or 1)
            elif f["adjud"] == "false":
                false += 1
            actionable += int(f.get("actionable") or 0)
        hit_w = sum(float(scored[d]["weight"]) * m for d, m in best.items() if d in scored)
        rw = hit_w / total_w if total_w else float("nan")
        nw = sum(n_issues.values())
        out[r["run_id"]] = dict(
            doc=r["doc_id"], author=r["author_model"], variant=r["variant"],
            reviewer=r["reviewer_model"], R_w=rw, N_w=nw,
            precision=real / (real + false) if real + false else float("nan"),
            net=hit_w + nw - false, false_alarms=false,
            actionable=actionable / len(fs) if fs else float("nan"),
            minutes=float(r["human_minutes"] or "nan"))
    return out


def per_doc(metrics, author, variant, field):
    vals = defaultdict(list)  # powtórzenia na tym samym dokumencie uśredniamy
    for m in metrics.values():
        if m["author"] == author and m["variant"] == variant:
            vals[m["doc"]].append(m[field])
    return {d: statistics.fmean(v) for d, v in vals.items()}


def paired_diff(metrics, author, hi, lo, field, boot, rng):
    a, b = per_doc(metrics, author, hi, field), per_doc(metrics, author, lo, field)
    docs = sorted(set(a) & set(b))
    diffs = [a[d] - b[d] for d in docs]
    if not diffs:
        return None
    mean = statistics.fmean(diffs)
    samples = sorted(statistics.fmean(rng.choices(diffs, k=len(diffs))) for _ in range(boot))
    lo_ci, hi_ci = samples[int(0.025 * boot)], samples[int(0.975 * boot) - 1]
    return dict(n_docs=len(docs), mean=mean, ci=(lo_ci, hi_ci))


def mean_of(metrics, author, variant, field):
    v = list(per_doc(metrics, author, variant, field).values())
    return statistics.fmean(v) if v else float("nan")


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a.split("=") if "=" in a else (a, None) for a in argv if a.startswith("--"))
    boot = int(opts.get("--boot") or 2000)
    rng = random.Random(int(opts.get("--seed") or 1))
    key, runs, findings = (read(p) for p in args[:3])
    m = run_metrics(key, runs, findings)
    authors = sorted({x["author"] for x in m.values()})

    print("## Średnie na wariant (po dokumentach)")
    print("autor | wariant | R_w | N_w | precyzja | netto | min. człowieka")
    for au in authors:
        for v in "ABC":
            row = [mean_of(m, au, v, f) for f in ("R_w", "N_w", "precision", "net", "minutes")]
            print(f"{au} | {v} | " + " | ".join(f"{x:.2f}" for x in row))

    print("\n## Różnice parami (R_w), 95% CI bootstrap po dokumentach")
    res = {}
    for au in authors:
        for hi, lo in (("C", "B"), ("B", "A")):
            d = paired_diff(m, au, hi, lo, "R_w", boot, rng)
            res[(au, hi, lo)] = d
            if d:
                print(f"{au}: {hi}-{lo} = {d['mean']:+.3f}  CI [{d['ci'][0]:+.3f}, {d['ci'][1]:+.3f}]  n={d['n_docs']}")

    cb = [res[(au, "C", "B")]["mean"] for au in authors if res.get((au, "C", "B"))]
    ba = [res[(au, "B", "A")]["mean"] for au in authors if res.get((au, "B", "A"))]
    if len(cb) == 2:
        print(f"\nEfekt krzyżowy (średnia kierunków C-B): {statistics.fmean(cb):+.3f}")
        print(f"Połowa różnicy kierunków (przewaga recenzenta): {(cb[0] - cb[1]) / 2:+.3f}")

    print("\n## Werdykt (README §7; pilotaż najwyżej D1)")
    prec_ok = all(mean_of(m, au, "C", "precision") >= mean_of(m, au, "B", "precision") - PRECISION_MARGIN
                  for au in authors)
    cost_ok = all(mean_of(m, au, "C", "minutes") <= COST_RATIO * mean_of(m, au, "B", "minutes")
                  for au in authors)
    if len(cb) == 2 and all(x >= THRESHOLD for x in cb) and prec_ok and cost_ok:
        print("Efekt innego modelu: rekomendacja recenzji innym modelem dla zmian zasad, bezpieczeństwa i poufności.")
    elif len(cb) == 2 and any(x >= THRESHOLD for x in cb):
        print("Efekt tylko w jednym kierunku lub niespełnione H3/koszt: jakość konkretnego recenzenta, bez rekomendacji ogólnej.")
    elif ba and all(x >= THRESHOLD for x in ba):
        print("Efekt świeżego spojrzenia: rekomendacja prostszej praktyki (nowa instancja tego samego modelu).")
    else:
        print("Brak efektu powyżej progu: wynik negatywny do zapisania.")
    print(f"(precyzja C względem B w normie: {prec_ok}; koszt człowieka C ≤ {COST_RATIO}×B: {cost_ok})")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1:])
