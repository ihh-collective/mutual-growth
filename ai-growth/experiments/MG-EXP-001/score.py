#!/usr/bin/env python3
"""MG-EXP-001 v0.2: walidacja danych, miary i werdykt.

Tylko biblioteka standardowa. Schemat plików: material.md §5 (jedyne źródło).
Użycie:
    python3 score.py --manifest manifest.csv --key key.csv --runs runs.csv \
        --findings findings.csv [--stage pilot|full] [--boot 2000] [--seed 1]

Kod wyjścia: 0 = obliczono werdykt (także INCONCLUSIVE), 2 = błąd walidacji danych.
Reguły werdyktu (VERDICTS, THRESHOLDS) muszą być zgodne z README §7; test to sprawdza.
"""
import argparse
import csv
import math
import random
import statistics
import sys
from collections import defaultdict

THRESHOLDS = dict(
    practical=0.15,      # minimalna różnica praktycznie istotna R_w (kierunek)
    equivalence=0.10,    # margines równoważności dla CI efektu łącznego
    precision_margin=0.10,  # H3: precyzja wyższego ramienia nie gorsza o więcej niż
    cost_ratio=1.5,      # czas rozpatrzenia recenzji: wyższe ramię ≤ 1.5 × niższe
)
VERDICTS = {
    "INCONCLUSIVE_DATA": "dane niekompletne lub brak pomiaru wymaganego do warunku; brak rekomendacji",
    "PRACTICAL_ADVANTAGE": "przewaga ≥ progu w obu kierunkach autorstwa, dolna granica CI efektu łącznego > 0, precyzja i koszt w normie",
    "ADVANTAGE_UNACCEPTABLE": "przewaga jak wyżej, ale precyzja lub koszt poza normą",
    "ASYMMETRY": "przewaga ≥ progu tylko w jednym kierunku albo |asymetria| ≥ progu; brak rekomendacji ogólnej",
    "EQUIVALENCE": "całe CI efektu łącznego w ±margines równoważności; brak praktycznej przewagi w badanych warunkach",
    "INCONCLUSIVE": "żaden z powyższych warunków; brak rekomendacji",
}
VARIANTS = ("A", "B", "C")
COMPARISONS = (("C", "B", "efekt innego modelu (główny)"),
               ("B", "A", "efekt pakietu kontekstu autora (pomocniczy)"))


class DataError(Exception):
    pass


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def need(row, cols, where):
    missing = [c for c in cols if c not in row]
    if missing:
        raise DataError(f"{where}: brak kolumn {missing}")


def num(value, where, lo=None, hi=None, allowed=None):
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise DataError(f"{where}: wartość nieliczbowa {value!r}")
    if not math.isfinite(x) or (lo is not None and x < lo) or (hi is not None and x > hi) \
            or (allowed is not None and x not in allowed):
        raise DataError(f"{where}: wartość poza zakresem {value!r}")
    return x


# ---------- walidacja i miary pojedynczej recenzji ----------

def load(manifest, key, runs, findings):
    errors = []
    for rows, cols, name in ((manifest, ["run_id", "brief_id", "doc_id", "author_model", "variant", "reviewer_model", "rep"], "manifest"),
                             (key, ["doc_id", "defect_id", "cls", "category", "weight", "status"], "key"),
                             (runs, ["run_id", "status", "review_minutes"], "runs"),
                             (findings, ["run_id", "finding_uid", "match_defect_id", "match", "adjud", "n_issue_id", "n_weight", "actionable"], "findings")):
        if rows:
            need(rows[0], cols, name)

    man = {}
    for r in manifest:
        if r["run_id"] in man:
            errors.append(f"manifest: zduplikowany run_id {r['run_id']}")
        if r["variant"] not in VARIANTS:
            errors.append(f"manifest {r['run_id']}: nieznany wariant {r['variant']!r}")
        man[r["run_id"]] = r
    authors = sorted({r["author_model"] for r in man.values()})
    if len(authors) != 2:
        errors.append(f"manifest: wymagani dokładnie dwaj autorzy, jest {authors}")
    for r in man.values():
        if r["variant"] in "AB" and r["reviewer_model"] != r["author_model"]:
            errors.append(f"manifest {r['run_id']}: w wariancie {r['variant']} recenzent musi być modelem autora")
        if r["variant"] == "C" and (r["reviewer_model"] == r["author_model"] or r["reviewer_model"] not in authors):
            errors.append(f"manifest {r['run_id']}: w wariancie C recenzentem musi być drugi autor")
    doc_of = {}
    for r in man.values():
        pair = (r["brief_id"], r["author_model"])
        if doc_of.setdefault(pair, r["doc_id"]) != r["doc_id"]:
            errors.append(f"manifest {r['run_id']}: para brief×autor {pair} ma więcej niż jeden doc_id")
    if len(set(doc_of.values())) != len(doc_of):
        errors.append("manifest: ten sam doc_id użyty dla różnych par brief×autor")
    cells = defaultdict(set)
    for r in man.values():
        cells[r["brief_id"]].add((r["author_model"], r["variant"]))
    full = {(a, v) for a in authors for v in VARIANTS}
    for b, have in cells.items():
        if have != full:
            errors.append(f"manifest: brief {b} nie ma pełnej macierzy autor×wariant (brak {sorted(full - have)})")

    keyd = defaultdict(dict)
    for k in key:
        w = f"key {k['doc_id']}/{k['defect_id']}"
        if k["defect_id"] in keyd[k["doc_id"]]:
            errors.append(f"{w}: zduplikowany defect_id")
        if k["cls"] not in ("P", "I", "T"):
            errors.append(f"{w}: cls musi być P, I lub T")
        if k["status"] not in ("introduced", "not_introduced"):
            errors.append(f"{w}: status musi być introduced lub not_introduced")
        try:
            wt = num(k["weight"], w, allowed={0, 1, 2, 3})
            if (k["cls"] == "T") != (wt == 0):
                errors.append(f"{w}: pułapka T ma wagę 0, błędy P/I wagę 1–3")
        except DataError as e:
            errors.append(str(e))
        keyd[k["doc_id"]][k["defect_id"]] = k
    for doc in sorted({r["doc_id"] for r in man.values()}):
        if doc not in keyd:
            errors.append(f"key: brak klucza dla dokumentu {doc}")
        elif not any(k["cls"] in ("P", "I") and k["status"] == "introduced" for k in keyd[doc].values()):
            errors.append(f"key: dokument {doc} nie ma żadnego wprowadzonego błędu P lub I")

    runsd = {}
    for r in runs:
        if r["run_id"] not in man:
            errors.append(f"runs: run_id {r['run_id']} spoza manifestu")
            continue
        if r["run_id"] in runsd:
            errors.append(f"runs: zduplikowany run_id {r['run_id']}")
        if r["status"] not in ("completed", "failed"):
            errors.append(f"runs {r['run_id']}: status musi być completed lub failed")
        runsd[r["run_id"]] = r
    missing_runs = sorted(set(man) - {k for k, v in runsd.items() if v["status"] == "completed"})

    by_run = defaultdict(list)
    seen_uid = set()
    for f in findings:
        w = f"findings {f['run_id']}/{f['finding_uid']}"
        if f["run_id"] not in runsd or runsd[f["run_id"]]["status"] != "completed":
            errors.append(f"{w}: ustalenie dla recenzji spoza ukończonych runs")
            continue
        if f["finding_uid"] in seen_uid:
            errors.append(f"{w}: zduplikowany finding_uid")
        seen_uid.add(f["finding_uid"])
        did, adj = f["match_defect_id"].strip(), f["adjud"].strip()
        if bool(did) == bool(adj):
            errors.append(f"{w}: wymagane dokładnie jedno z match_defect_id albo adjud")
            continue
        doc = keyd[man[f["run_id"]]["doc_id"]]
        if did:
            if did not in doc:
                errors.append(f"{w}: nieznany defect_id {did}")
                continue
            if doc[did]["status"] != "introduced":
                errors.append(f"{w}: dopasowanie do niewprowadzonego {did}; takie ustalenie idzie do adjudykacji")
                continue
            if doc[did]["cls"] != "T":
                try:
                    num(f["match"], w, allowed={0.5, 1})
                except DataError as e:
                    errors.append(str(e) + " (dopasowanie tylko 0.5 lub 1; brak zgodności istoty → adjudykacja)")
                    continue
        else:
            if adj not in ("real", "false", "neutral"):
                errors.append(f"{w}: adjud musi być real, false lub neutral")
                continue
            if adj == "real":
                if not f["n_issue_id"].strip():
                    errors.append(f"{w}: adjud=real wymaga n_issue_id")
                    continue
                try:
                    num(f["n_weight"], w, allowed={1, 2, 3})
                except DataError as e:
                    errors.append(str(e))
                    continue
        if f["actionable"] not in ("0", "1"):
            errors.append(f"{w}: actionable musi być 0 lub 1")
            continue
        by_run[f["run_id"]].append(f)
    if errors:
        raise DataError("\n".join(errors))
    return man, keyd, runsd, by_run, authors, missing_runs


def run_metrics(run, doc, fs):
    scored = {d: v for d, v in doc.items() if v["cls"] in ("P", "I") and v["status"] == "introduced"}
    best = defaultdict(float)
    n_issues = {}
    false = dup = neutral = 0
    for f in fs:
        did = f["match_defect_id"].strip()
        if did:
            if doc[did]["cls"] == "T":
                false += 1
            elif did in best:
                dup += 1
                best[did] = max(best[did], float(f["match"]))
            else:
                best[did] = float(f["match"])
        elif f["adjud"] == "real":
            if f["n_issue_id"] in n_issues:
                dup += 1
            n_issues[f["n_issue_id"]] = float(f["n_weight"])
        elif f["adjud"] == "false":
            false += 1
        else:
            neutral += 1
    out = dict(unique_real=len(best) + len(n_issues), false=false, dup=dup, neutral=neutral,
               n_findings=len(fs), actionable=sum(int(f["actionable"]) for f in fs),
               N_w=sum(n_issues.values()), minutes=run["review_minutes"].strip())
    for cls in ("P", "I", "PI"):
        sub = {d: v for d, v in scored.items() if v["cls"] in cls}
        tw = sum(float(v["weight"]) for v in sub.values())
        hw = sum(float(sub[d]["weight"]) * m for d, m in best.items() if d in sub)
        out[f"hit_w_{cls}"], out[f"tot_w_{cls}"] = hw, tw
    out["net"] = out["hit_w_PI"] + out["N_w"] - false
    return out


# ---------- agregacja po briefach ----------

def cell_table(man, keyd, runsd, by_run):
    """(brief, author, variant) -> lista miar recenzji (powtórzenia)."""
    t = defaultdict(list)
    for rid, r in man.items():
        if rid in runsd and runsd[rid]["status"] == "completed":
            t[(r["brief_id"], r["author_model"], r["variant"])].append(
                run_metrics(runsd[rid], keyd[r["doc_id"]], by_run.get(rid, [])))
    return t


def rw(ms, cls="PI"):
    vals = [m[f"hit_w_{cls}"] / m[f"tot_w_{cls}"] for m in ms if m[f"tot_w_{cls}"] > 0]
    return statistics.fmean(vals) if vals else None


def stats_for(t, briefs, authors, hi, lo):
    """Statystyki porównania hi−lo na zbiorze briefów (może zawierać powtórzenia z bootstrapu)."""
    res = {}
    for au in authors:
        d = [rw(t[(b, au, hi)]) - rw(t[(b, au, lo)]) for b in briefs
             if rw(t[(b, au, hi)]) is not None and rw(t[(b, au, lo)]) is not None]
        res[au] = statistics.fmean(d) if d else None
        prec = {}
        for v in (hi, lo):  # precyzja micro: unikalne trafienia / (unikalne trafienia + fałszywe alarmy)
            ms = [m for b in briefs for m in t[(b, au, v)]]
            real, false = sum(m["unique_real"] for m in ms), sum(m["false"] for m in ms)
            prec[v] = real / (real + false) if real + false else None
        res[(au, "prec")] = None if None in prec.values() else prec[hi] - prec[lo]
        mins = {}
        for v in (hi, lo):
            vals = [m["minutes"] for b in briefs for m in t[(b, au, v)]]
            mins[v] = None if not vals or any(x == "" for x in vals) else statistics.fmean(float(x) for x in vals)
        res[(au, "cost")] = None if None in mins.values() or not mins[lo] else mins[hi] / mins[lo]
    dirs = [res[a] for a in authors]
    res["pooled"] = None if None in dirs else statistics.fmean(dirs)
    res["asym"] = None if None in dirs else (dirs[0] - dirs[1]) / 2
    return res


def bootstrap(t, briefs, authors, hi, lo, n, rng):
    vals = []
    for _ in range(n):
        s = stats_for(t, rng.choices(briefs, k=len(briefs)), authors, hi, lo)["pooled"]
        if s is not None:
            vals.append(s)
    vals.sort()
    if len(vals) < n * 0.95:
        return None
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def verdict(s, ci, authors, data_ok):
    th = THRESHOLDS
    dirs = [s[a] for a in authors]
    if not data_ok or None in dirs or ci is None:
        return "INCONCLUSIVE_DATA"
    both = all(x >= th["practical"] for x in dirs)
    if both and ci[0] > 0:
        precs = [s[(a, "prec")] for a in authors]
        costs = [s[(a, "cost")] for a in authors]
        if None in precs or None in costs:
            return "INCONCLUSIVE_DATA"
        ok = all(p >= -th["precision_margin"] for p in precs) and all(c <= th["cost_ratio"] for c in costs)
        return "PRACTICAL_ADVANTAGE" if ok else "ADVANTAGE_UNACCEPTABLE"
    if both:  # przewaga w obu kierunkach, ale CI efektu łącznego obejmuje 0
        return "INCONCLUSIVE"
    if any(x >= th["practical"] for x in dirs) or abs(s["asym"]) >= th["practical"]:
        return "ASYMMETRY"
    if -th["equivalence"] <= ci[0] and ci[1] <= th["equivalence"]:
        return "EQUIVALENCE"
    return "INCONCLUSIVE"


def fmt(x, spec="+.3f"):
    return "n/d" if x is None else format(x, spec)


def main(argv=None, out=sys.stdout):
    p = argparse.ArgumentParser(description="MG-EXP-001 scoring")
    for name in ("manifest", "key", "runs", "findings"):
        p.add_argument(f"--{name}", required=True)
    p.add_argument("--stage", choices=("pilot", "full"), required=True)
    p.add_argument("--boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args(argv)
    try:
        man, keyd, runsd, by_run, authors, missing = load(read(a.manifest), read(a.key), read(a.runs), read(a.findings))
    except DataError as e:
        print("BŁĄD WALIDACJI DANYCH (brak werdyktu):\n" + str(e), file=out)
        return 2
    t = cell_table(man, keyd, runsd, by_run)
    briefs = sorted({r["brief_id"] for r in man.values()})
    rng = random.Random(a.seed)
    pr = lambda *x: print(*x, file=out)

    pr(f"# MG-EXP-001 – wynik ({a.stage}); briefy: {len(briefs)}; autorzy: {', '.join(authors)}")
    if missing:
        pr(f"Brakujące lub nieudane recenzje ({len(missing)}): {', '.join(missing)}")
    pr("\n## Średnie po briefach")
    pr("autor | wariant | R_w | R_w(P) | R_w(I) | N_w | fałszywe | duplikaty | actionable | min. rozpatrzenia")
    for au in authors:
        for v in VARIANTS:
            ms = [m for b in briefs for m in t[(b, au, v)]]
            per_b = [rw(t[(b, au, v)], c) for b in briefs for c in ("PI",)]
            row = [statistics.fmean([x for x in per_b if x is not None]) if any(x is not None for x in per_b) else None]
            for c in ("P", "I"):
                xs = [rw(t[(b, au, v)], c) for b in briefs]
                xs = [x for x in xs if x is not None]
                row.append(statistics.fmean(xs) if xs else None)
            nf = sum(m["n_findings"] for m in ms)
            mins = [m["minutes"] for m in ms]
            row_s = [fmt(x, ".2f") for x in row] + [
                fmt(statistics.fmean(m["N_w"] for m in ms) if ms else None, ".2f"),
                str(sum(m["false"] for m in ms)), str(sum(m["dup"] for m in ms)),
                fmt(sum(m["actionable"] for m in ms) / nf if nf else None, ".2f"),
                "brak" if not mins or "" in mins else f"{statistics.fmean(float(x) for x in mins):.1f}"]
            pr(f"{au} | {v} | " + " | ".join(row_s))
    not_intro = sum(1 for d in keyd.values() for k in d.values() if k["cls"] == "P" and k["status"] == "not_introduced")
    pr(f"Przesłanki P nieodzwierciedlone przez autorów (wyłączone z mianownika): {not_intro}")
    pr("N_w to wykryte i potwierdzone błędy naturalne, nie czułość na wszystkie błędy naturalne.")

    data_ok = not missing
    for hi, lo, label in COMPARISONS:
        s = stats_for(t, briefs, authors, hi, lo)
        ci = bootstrap(t, briefs, authors, hi, lo, a.boot, rng)
        pr(f"\n## {hi}−{lo}: {label}")
        for au in authors:
            pr(f"{au}: ΔR_w={fmt(s[au])}  Δprecyzji={fmt(s[(au, 'prec')])}  koszt {hi}/{lo}={fmt(s[(au, 'cost')], '.2f')}")
        pr(f"efekt łączny (średnia kierunków) = {fmt(s['pooled'])}  95% CI po briefach = "
           f"{'n/d' if ci is None else f'[{ci[0]:+.3f}, {ci[1]:+.3f}]'}  asymetria = {fmt(s['asym'])}")
        v = verdict(s, ci, authors, data_ok)
        if a.stage == "pilot":
            pr(f"Kategoria (kierunkowa, pilotaż, bez rekomendacji): {v}")
        else:
            pr(f"WERDYKT: {v} – {VERDICTS[v]}")
    pr("\nZałożenie interpretacji: średnia kierunków znosi różnicę jakości recenzentów tylko przy addytywności "
       "(brak interakcji autor×recenzent). Wynik dotyczy badanych modeli, wersji i warunków.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
