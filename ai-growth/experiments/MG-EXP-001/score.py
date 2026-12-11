#!/usr/bin/env python3
"""MG-EXP-001: walidacja danych, miary i werdykt.

Tylko biblioteka standardowa. Schemat plików: material.md §5 (jedyne źródło).
Użycie (etap pełny):
    python3 score.py --manifest manifest.csv --key key.csv --runs runs.csv \
        --findings findings.csv --stage full --planned-briefs N --reps-bc R \
        --manifest-sha256 <skrót z R1> [--boot 2000] [--seed 1] [--output wynik.txt]
Pilotaż: --stage pilot (dokładnie 3 briefy; tylko kategoria kierunkowa, bez werdyktu).
Próba sucha: --stage dry (dokładnie 1 brief; diagnostyka procedury, bez kategorii i werdyktu).
Dla pilot/full analiza zarejestrowana wymaga --manifest-sha256 i jawnego --reps-bc; bez nich tylko z
--diagnostic, a wynik jest oznaczony jako diagnostyczny.

Kod wyjścia: 0 = obliczono (także INCONCLUSIVE*), 2 = błąd walidacji danych lub parametrów (brak werdyktu).
Wersja, progi i reguły (PROTOCOL_VERSION, THRESHOLDS, VERDICTS) muszą być zgodne z README; test to sprawdza.
"""
import argparse
import csv
import hashlib
import math
import os
import random
import statistics
import sys
from collections import defaultdict

PROTOCOL_VERSION = "0.5"
THRESHOLDS = dict(
    practical=0.15,         # minimalna różnica praktycznie istotna R_w w kierunku
    equivalence=0.1,        # margines równoważności dla CI każdego kierunku
    precision_margin=0.1,   # margines różnicy precyzji
    precision_floor=0.5,    # minimalna precyzja wyższego ramienia, gdy niższe nie ma ocenianych ustaleń
    cost_ratio=1.5,         # dopuszczalny stosunek czasu rozpatrzenia recenzji
)
MIN_BOOT = 200
STAGE_BRIEFS = dict(dry=1, pilot=3, full_min=12)
VERDICTS = {
    "INCONCLUSIVE_DATA": "brakująca recenzja albo brak pomiaru potrzebnego do warunku; brak rekomendacji",
    "PRACTICAL_ADVANTAGE": "przewaga ≥ progu w obu kierunkach, dolna granica CI efektu łącznego > 0, precyzja i koszt w normie",
    "ADVANTAGE_UNACCEPTABLE": "przewaga jak wyżej, ale precyzja lub koszt poza normą",
    "REVERSE_EFFECT": "niższe ramię lepsze o ≥ próg w obu kierunkach, górna granica CI efektu łącznego < 0; brak rekomendacji wyższego ramienia",
    "ASYMMETRY": "|asymetria| ≥ progu; brak rekomendacji ogólnej",
    "EQUIVALENCE": "CI obu kierunków w ±marginesie, precyzja i koszt równoważne; brak praktycznej przewagi w badanych warunkach",
    "INCONCLUSIVE": "żaden z powyższych warunków; brak rekomendacji",
}
VARIANTS = ("A", "B", "C")
CATEGORIES = {f"K{i}" for i in range(1, 12)}
COLUMNS = dict(
    manifest=["run_id", "brief_id", "doc_id", "author_model", "variant", "reviewer_model", "rep"],
    key=["doc_id", "defect_id", "cls", "category", "weight", "status", "section", "essence", "correct_version"],
    runs=["run_id", "status", "review_minutes", "raw_file"],
    findings=["run_id", "finding_uid", "match_defect_id", "match", "adjud", "n_issue_id", "n_weight", "actionable"],
    mapping=["finding_uid", "run_id", "raw_file", "raw_item"],
)
COMPARISONS = (("C", "B", "efekt innego modelu (główny)"),
               ("B", "A", "efekt pakietu kontekstu autora (pomocniczy)"))


class DataError(Exception):
    pass


def read(path, name):
    """Wczytuje CSV w UTF-8 (także z BOM, jak zapisuje arkusz kalkulacyjny); plik nieczytelny, w innym kodowaniu,
    pusty, bez wymaganego nagłówka, ze zduplikowanym nagłówkiem albo z wierszem o innej liczbie pól to błąd.
    Sam nagłówek to poprawny plik bez wierszy."""
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            r = csv.DictReader(f)
            if not r.fieldnames:
                raise DataError(f"{name}: pusty plik lub brak nagłówka")
            dup = sorted({c for c in r.fieldnames if r.fieldnames.count(c) > 1})
            if dup:
                raise DataError(f"{name}: zduplikowane kolumny nagłówka {dup}")
            missing = [c for c in COLUMNS[name] if c not in r.fieldnames]
            if missing:
                hint = " (separatorem jest średnik; wymagany przecinek)" \
                    if len(r.fieldnames) == 1 and ";" in r.fieldnames[0] else ""
                raise DataError(f"{name}: brak kolumn {missing}{hint}")
            rows = []
            for row in r:
                if None in row or any(v is None for v in row.values()):
                    raise DataError(f"{name} linia {r.line_num}: liczba pól różna od nagłówka")
                rows.append(row)
            return rows
    except OSError as e:
        raise DataError(f"{name}: nie można odczytać pliku {path!r} ({e.strerror or e})")
    except UnicodeDecodeError:
        raise DataError(f"{name}: plik nie jest w kodowaniu UTF-8; zapisz go jako CSV UTF-8 rozdzielany przecinkami")


def num(value, where, allowed=None, min_value=None):
    try:
        x = float(value)
    except (TypeError, ValueError):
        raise DataError(f"{where}: wartość nieliczbowa {value!r}")
    if not math.isfinite(x) or (allowed is not None and x not in allowed) or (min_value is not None and x < min_value):
        raise DataError(f"{where}: wartość poza zakresem {value!r}")
    return x


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---------- walidacja ----------

def validate_manifest(manifest, stage, planned_briefs, reps_bc, errors):
    man = {}
    slots = set()
    for i, r in enumerate(manifest, 2):
        w = f"manifest wiersz {i}"
        empty = [c for c in COLUMNS["manifest"] if not r[c].strip()]
        if empty:
            errors.append(f"{w}: puste pola {empty}")
            continue
        if not r["rep"].isdigit():
            errors.append(f"{w}: rep musi być liczbą całkowitą ≥ 0, jest {r['rep']!r}")
            continue
        if r["variant"] not in VARIANTS:
            errors.append(f"{w}: nieznany wariant {r['variant']!r}")
            continue
        if r["run_id"] in man:
            errors.append(f"{w}: zduplikowany run_id {r['run_id']}")
            continue
        slot = (r["brief_id"], r["author_model"], r["variant"], int(r["rep"]))
        if slot in slots:
            errors.append(f"{w}: zduplikowana komórka brief×autor×wariant×rep {slot}")
            continue
        slots.add(slot)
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
    expected = {"A": {0}, "B": set(range(reps_bc)), "C": set(range(reps_bc))}
    reps = defaultdict(set)
    for (b, au, v, rep) in slots:
        reps[(b, au, v)].add(rep)
    briefs = sorted({s[0] for s in slots})
    for b in briefs:
        for au in authors:
            for v in VARIANTS:
                if reps.get((b, au, v), set()) != expected[v]:
                    errors.append(f"manifest: brief {b}, autor {au}, wariant {v}: powtórzenia "
                                  f"{sorted(reps.get((b, au, v), set()))}, oczekiwane {sorted(expected[v])}")
    if stage in ("dry", "pilot") and len(briefs) != STAGE_BRIEFS[stage]:
        errors.append(f"manifest: etap {stage} wymaga {STAGE_BRIEFS[stage]} briefów, jest {len(briefs)}")
    if stage == "full" and (len(briefs) < STAGE_BRIEFS["full_min"] or len(briefs) != planned_briefs):
        errors.append(f"manifest: etap pełny wymaga ≥ {STAGE_BRIEFS['full_min']} briefów i dokładnie "
                      f"zarejestrowanej liczby ({planned_briefs}), jest {len(briefs)}")
    return man, authors, briefs


def validate_key(key, docs, errors):
    keyd = defaultdict(dict)
    for i, k in enumerate(key, 2):
        w = f"key wiersz {i} ({k['doc_id']}/{k['defect_id']})"
        if k["doc_id"] not in docs:
            errors.append(f"{w}: doc_id spoza manifestu")
            continue
        if not k["defect_id"].strip() or k["defect_id"] in keyd[k["doc_id"]]:
            errors.append(f"{w}: pusty lub zduplikowany defect_id")
            continue
        if k["cls"] not in ("P", "I", "T"):
            errors.append(f"{w}: cls musi być P, I lub T")
            continue
        if k["category"] not in CATEGORIES:
            errors.append(f"{w}: category musi być K1–K11")
        if k["status"] not in ("introduced", "not_introduced"):
            errors.append(f"{w}: status musi być introduced lub not_introduced")
        elif k["cls"] in ("I", "T") and k["status"] != "introduced":
            errors.append(f"{w}: błędy I i pułapki T mają zawsze status introduced")
        try:
            wt = num(k["weight"], w, allowed={0, 1, 2, 3})
            if (k["cls"] == "T") != (wt == 0):
                errors.append(f"{w}: pułapka T ma wagę 0, błędy P/I wagę 1–3")
        except DataError as e:
            errors.append(str(e))
        if not k["section"].strip() or not k["essence"].strip():
            errors.append(f"{w}: section i essence są wymagane (potrzebne w ocenie O1)")
        if k["cls"] in ("P", "I") and not k["correct_version"].strip():
            errors.append(f"{w}: correct_version wymagane dla P i I")
        keyd[k["doc_id"]][k["defect_id"]] = k
    for doc in sorted(docs):
        if doc not in keyd:
            errors.append(f"key: brak klucza dla dokumentu {doc}")
        elif not any(k["cls"] in ("P", "I") and k["status"] == "introduced" for k in keyd[doc].values()):
            errors.append(f"key: dokument {doc} nie ma żadnego wprowadzonego błędu P lub I")
    return keyd


def validate_runs(runs, man, errors):
    runsd = {}
    for i, r in enumerate(runs, 2):
        w = f"runs wiersz {i} ({r['run_id']})"
        if r["run_id"] not in man:
            errors.append(f"{w}: run_id spoza manifestu")
            continue
        if r["run_id"] in runsd:
            errors.append(f"{w}: zduplikowany run_id")
            continue
        if r["status"] not in ("completed", "failed"):
            errors.append(f"{w}: status musi być completed lub failed")
            continue
        if r["status"] == "completed" and not r["raw_file"].strip():
            errors.append(f"{w}: ukończona recenzja wymaga raw_file (surowej odpowiedzi)")
            continue
        minutes = None
        if r["review_minutes"].strip():
            try:
                minutes = num(r["review_minutes"], w + " review_minutes", min_value=0)
            except DataError as e:
                errors.append(str(e))
                continue
        runsd[r["run_id"]] = dict(r, minutes=minutes)
    return runsd


def validate_findings(findings, man, keyd, runsd, errors):
    by_run = defaultdict(list)
    seen_uid = set()
    n_weight_of = {}
    for i, f in enumerate(findings, 2):
        w = f"findings wiersz {i} ({f['run_id']}/{f['finding_uid']})"
        if f["run_id"] not in runsd or runsd[f["run_id"]]["status"] != "completed":
            errors.append(f"{w}: ustalenie dla recenzji spoza ukończonych runs")
            continue
        if not f["finding_uid"].strip() or f["finding_uid"] in seen_uid:
            errors.append(f"{w}: pusty lub zduplikowany finding_uid")
            continue
        seen_uid.add(f["finding_uid"])
        did, adj = f["match_defect_id"].strip(), f["adjud"].strip()
        if bool(did) == bool(adj):
            errors.append(f"{w}: wymagane dokładnie jedno z match_defect_id albo adjud")
            continue
        doc_id = man[f["run_id"]]["doc_id"]
        doc = keyd.get(doc_id, {})
        if did and (f["n_issue_id"].strip() or f["n_weight"].strip()):
            errors.append(f"{w}: przy dopasowaniu do klucza n_issue_id i n_weight pozostają puste")
            continue
        if adj and f["match"].strip():
            errors.append(f"{w}: przy adjudykacji pole match pozostaje puste")
            continue
        if did:
            if did not in doc:
                errors.append(f"{w}: nieznany defect_id {did}")
                continue
            if doc[did]["status"] != "introduced":
                errors.append(f"{w}: dopasowanie do niewprowadzonego {did}; takie ustalenie idzie do adjudykacji")
                continue
            if doc[did]["cls"] == "T":
                if f["match"].strip():
                    errors.append(f"{w}: przy pułapce T pole match pozostaje puste")
                    continue
            else:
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
                    nw = num(f["n_weight"], w, allowed={1, 2, 3})
                except DataError as e:
                    errors.append(str(e))
                    continue
                k = (doc_id, f["n_issue_id"])
                if n_weight_of.setdefault(k, nw) != nw:
                    errors.append(f"{w}: niespójna waga błędu N {k} w puli ({n_weight_of[k]} vs {nw})")
                    continue
            elif f["n_issue_id"].strip() or f["n_weight"].strip():
                errors.append(f"{w}: n_issue_id i n_weight tylko przy adjud=real")
                continue
        if f["actionable"] not in ("0", "1"):
            errors.append(f"{w}: actionable musi być 0 lub 1")
            continue
        by_run[f["run_id"]].append(f)
    return by_run


def validate_mapping(mapping, findings, runsd):
    """Mapowanie surowa odpowiedź → finding_uid musi być pełne i jednoznaczne (kontrola próby suchej)."""
    errors = []
    found = {f["finding_uid"]: f["run_id"] for f in findings}
    seen = set()
    for i, m in enumerate(mapping, 2):
        w = f"mapping wiersz {i} ({m['finding_uid']})"
        if m["finding_uid"] in seen:
            errors.append(f"{w}: zduplikowany finding_uid")
            continue
        seen.add(m["finding_uid"])
        if m["finding_uid"] not in found:
            errors.append(f"{w}: brak w findings.csv")
        elif found[m["finding_uid"]] != m["run_id"]:
            errors.append(f"{w}: run_id różny od findings.csv")
        if m["run_id"] in runsd and runsd[m["run_id"]]["raw_file"] != m["raw_file"]:
            errors.append(f"{w}: raw_file różny od runs.csv")
        if not m["raw_item"].strip():
            errors.append(f"{w}: brak raw_item (np. U3)")
    for uid in sorted(set(found) - seen):
        errors.append(f"findings {uid}: brak w mapowaniu do surowej odpowiedzi")
    if errors:
        raise DataError("\n".join(errors))


def load(manifest, key, runs, findings, stage="full", planned_briefs=None, reps_bc=1):
    errors = []
    man, authors, briefs = validate_manifest(manifest, stage, planned_briefs, reps_bc, errors)
    keyd = validate_key(key, {r["doc_id"] for r in man.values()}, errors)
    runsd = validate_runs(runs, man, errors)
    by_run = validate_findings(findings, man, keyd, runsd, errors)
    if errors:
        raise DataError("\n".join(errors))
    missing = sorted(set(man) - {k for k, v in runsd.items() if v["status"] == "completed"})
    return man, keyd, runsd, by_run, authors, missing


# ---------- miary ----------

def run_metrics(run, doc, fs):
    scored = {d: v for d, v in doc.items() if v["cls"] in ("P", "I") and v["status"] == "introduced"}
    best = defaultdict(float)
    n_issues = {}
    traps = set()
    false = dup = neutral = 0
    for f in fs:
        did = f["match_defect_id"].strip()
        if did:
            if doc[did]["cls"] == "T":
                if did in traps:  # ta sama pułapka ponownie: duplikat, neutralny (README §7)
                    dup += 1
                else:
                    traps.add(did)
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
               N_w=sum(n_issues.values()), minutes=run["minutes"])
    for cls in ("P", "I", "PI"):
        sub = {d: v for d, v in scored.items() if v["cls"] in cls}
        out[f"tot_w_{cls}"] = sum(float(v["weight"]) for v in sub.values())
        out[f"hit_w_{cls}"] = sum(float(sub[d]["weight"]) * m for d, m in best.items() if d in sub)
    out["net"] = out["hit_w_PI"] + out["N_w"] - false
    return out


def cell_table(man, keyd, runsd, by_run):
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
    res = {}
    for au in authors:
        d = [rw(t[(b, au, hi)]) - rw(t[(b, au, lo)]) for b in briefs
             if rw(t[(b, au, hi)]) is not None and rw(t[(b, au, lo)]) is not None]
        res[au] = statistics.fmean(d) if d else None
        prec = {}
        for v in (hi, lo):  # precyzja micro
            ms = [m for b in briefs for m in t[(b, au, v)]]
            real, false = sum(m["unique_real"] for m in ms), sum(m["false"] for m in ms)
            prec[v] = real / (real + false) if real + false else None
        # None = recenzje ramienia bez ocenianych ustaleń (ani trafnych, ani fałszywych): wynik, nie brak danych
        res[(au, "prec_hi")], res[(au, "prec_lo")] = prec[hi], prec[lo]
        res[(au, "prec")] = None if None in prec.values() else prec[hi] - prec[lo]
        mins = {}
        for v in (hi, lo):
            vals = [m["minutes"] for b in briefs for m in t[(b, au, v)]]
            mins[v] = None if not vals or None in vals else statistics.fmean(vals)
        # zerowy mianownik traktujemy jak brak pomiaru (stosunek nieokreślony)
        res[(au, "cost")] = None if None in mins.values() or mins[lo] == 0 else mins[hi] / mins[lo]
    dirs = [res[a] for a in authors]
    res["pooled"] = None if None in dirs else statistics.fmean(dirs)
    res["asym"] = None if None in dirs else (dirs[0] - dirs[1]) / 2
    return res


def bootstrap(t, briefs, authors, hi, lo, n, rng):
    """CI efektu łącznego i każdego kierunku; brief losowany razem z oboma autorami."""
    keys = ["pooled"] + authors
    vals = {k: [] for k in keys}
    for _ in range(n):
        s = stats_for(t, rng.choices(briefs, k=len(briefs)), authors, hi, lo)
        if all(s[k] is not None for k in keys):
            for k in keys:
                vals[k].append(s[k])
    if len(vals["pooled"]) < n * 0.95:
        return None
    ci = {}
    for k in keys:
        v = sorted(vals[k])
        ci[k] = (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1])
    return ci


def precision_ok(s, a, mode):
    """Warunek precyzji w kierunku a (README §8). Precyzja ramienia bez ocenianych ustaleń jest nieokreślona."""
    th = THRESHOLDS
    p_hi, p_lo = s[(a, "prec_hi")], s[(a, "prec_lo")]
    if mode == "advantage":
        if p_hi is None:
            return None  # przewaga bez ocenianych ustaleń wyższego ramienia: dane niespójne
        if p_lo is None:
            return p_hi >= th["precision_floor"]
        return p_hi - p_lo >= -th["precision_margin"]
    if p_hi is None or p_lo is None:  # równoważność
        return p_hi is None and p_lo is None
    return abs(p_hi - p_lo) <= th["precision_margin"]


def verdict(s, ci, authors, data_ok):
    """Reguły w kolejności z README §8."""
    th = THRESHOLDS
    dirs = [s[a] for a in authors]
    if not data_ok or None in dirs or ci is None:
        return "INCONCLUSIVE_DATA"
    costs = [s[(a, "cost")] for a in authors]
    both = all(x >= th["practical"] for x in dirs)
    if both and ci["pooled"][0] > 0:
        precs = [precision_ok(s, a, "advantage") for a in authors]
        if None in precs or None in costs:
            return "INCONCLUSIVE_DATA"
        ok = all(precs) and all(c <= th["cost_ratio"] for c in costs)
        return "PRACTICAL_ADVANTAGE" if ok else "ADVANTAGE_UNACCEPTABLE"
    reverse = all(x <= -th["practical"] for x in dirs)
    if reverse and ci["pooled"][1] < 0:
        return "REVERSE_EFFECT"
    if both or reverse:
        return "INCONCLUSIVE"
    if abs(s["asym"]) >= th["practical"]:
        return "ASYMMETRY"
    if all(-th["equivalence"] <= ci[a][0] and ci[a][1] <= th["equivalence"] for a in authors):
        if None in costs:
            return "INCONCLUSIVE_DATA"
        if all(precision_ok(s, a, "equivalence") for a in authors) and \
                all(1 / th["cost_ratio"] <= c <= th["cost_ratio"] for c in costs):
            return "EQUIVALENCE"
    return "INCONCLUSIVE"


def fmt(x, spec="+.3f"):
    return "n/d" if x is None else format(x, spec)


def mean_or_none(xs):
    xs = [x for x in xs if x is not None]
    return statistics.fmean(xs) if xs else None


def main(argv=None, out=sys.stdout):
    p = argparse.ArgumentParser(description=f"MG-EXP-001 scoring, protokół {PROTOCOL_VERSION}")
    for name in ("manifest", "key", "runs", "findings"):
        p.add_argument(f"--{name}", required=True)
    p.add_argument("--mapping", help="mapping.csv: finding_uid → run_id → raw_file/raw_item (kontrola kompletności)")
    p.add_argument("--stage", choices=("dry", "pilot", "full"), required=True)
    p.add_argument("--planned-briefs", type=int, help="liczba briefów z R1 (wymagana dla full)")
    p.add_argument("--reps-bc", type=int, help="zarejestrowana liczba powtórzeń B i C (wymagana dla pilot/full)")
    p.add_argument("--manifest-sha256", help="skrót manifestu z R1 (wymagany dla pilot/full)")
    p.add_argument("--diagnostic", action="store_true",
                   help="pilot/full bez kontroli R1; wynik oznaczony jako diagnostyczny, nie jest analizą")
    p.add_argument("--raw-dir", help="katalog surowych odpowiedzi; sprawdza istnienie plików raw_file")
    p.add_argument("--boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--output", help="zapisz wynik do pliku (UTF-8) zamiast na standardowe wyjście; do archiwum (§6)")
    a = p.parse_args(argv)
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            return analyze(a, f)
    return analyze(a, out)


def analyze(a, out):
    pr = lambda *x: print(*x, file=out)
    problems = []
    registered = a.stage in ("pilot", "full") and not a.diagnostic
    if registered and (not a.manifest_sha256 or a.reps_bc is None):
        problems.append("analiza pilot/full wymaga --manifest-sha256 i --reps-bc z R1 (albo jawnego --diagnostic)")
    if a.reps_bc is None:
        a.reps_bc = 1
    if a.boot < MIN_BOOT:
        problems.append(f"--boot musi być ≥ {MIN_BOOT}")
    if a.reps_bc < 1:
        problems.append("--reps-bc musi być ≥ 1")
    if a.stage == "full" and a.planned_briefs is None:
        problems.append("--planned-briefs jest wymagane dla etapu full")
    if a.manifest_sha256:
        try:
            if sha256(a.manifest) != a.manifest_sha256.lower():
                problems.append("skrót manifestu niezgodny z R1")
        except OSError as e:
            problems.append(f"manifest: nie można odczytać pliku {a.manifest!r} ({e.strerror or e})")
    try:
        if problems:
            raise DataError("\n".join(problems))
        data = {n: read(getattr(a, n), n) for n in ("manifest", "key", "runs", "findings")}
        man, keyd, runsd, by_run, authors, missing = load(data["manifest"], data["key"], data["runs"], data["findings"],
                                                          a.stage, a.planned_briefs, a.reps_bc)
        if a.mapping:
            validate_mapping(read(a.mapping, "mapping"), data["findings"], runsd)
        if a.raw_dir:
            lost = [r["run_id"] for r in runsd.values() if r["status"] == "completed"
                    and not os.path.isfile(os.path.join(a.raw_dir, r["raw_file"]))]
            if lost:
                raise DataError(f"runs: brak plików surowych odpowiedzi dla {lost}")
    except DataError as e:
        pr("BŁĄD WALIDACJI (brak werdyktu):\n" + str(e))
        return 2
    t = cell_table(man, keyd, runsd, by_run)
    briefs = sorted({r["brief_id"] for r in man.values()})
    rng = random.Random(a.seed)

    boot_info = "" if a.stage == "dry" else f"; bootstrap {a.boot}, ziarno {a.seed}"
    pr(f"# MG-EXP-001 v{PROTOCOL_VERSION} – wynik ({a.stage}); briefy: {len(briefs)}; autorzy: {', '.join(authors)}{boot_info}")
    if a.stage == "dry":
        pr("PRÓBA SUCHA – diagnostyka procedury na spalonym briefie; brak wyniku badawczego.")
        pr("Wartości liczbowe poniżej służą tylko sprawdzeniu przepływu danych i nie mają znaczenia dowodowego.")
    elif a.diagnostic:
        pr("DIAGNOSTYKA – bez kontroli parametrów R1; to nie jest zarejestrowana analiza.")
    if a.stage != "dry" and not a.manifest_sha256:
        pr("Uwaga: skrót manifestu nie został sprawdzony (--manifest-sha256).")
    if missing:
        pr(f"Brakujące lub nieudane recenzje ({len(missing)}): {', '.join(missing)}")
    pr("\n## Średnie po briefach")
    pr("autor | wariant | R_w | R_w(P) | R_w(I) | N_w | fałszywe | duplikaty | actionable | min. rozpatrzenia")
    for au in authors:
        for v in VARIANTS:
            ms = [m for b in briefs for m in t[(b, au, v)]]
            nf = sum(m["n_findings"] for m in ms)
            mins = [m["minutes"] for m in ms]
            row = [fmt(mean_or_none([rw(t[(b, au, v)], c) for b in briefs]), ".2f") for c in ("PI", "P", "I")]
            row += [fmt(statistics.fmean(m["N_w"] for m in ms) if ms else None, ".2f"),
                    str(sum(m["false"] for m in ms)), str(sum(m["dup"] for m in ms)),
                    fmt(sum(m["actionable"] for m in ms) / nf if nf else None, ".2f"),
                    "brak" if not mins or None in mins else f"{statistics.fmean(mins):.1f}"]
            pr(f"{au} | {v} | " + " | ".join(row))
    not_intro = sum(1 for d in keyd.values() for k in d.values() if k["cls"] == "P" and k["status"] == "not_introduced")
    pr(f"Przesłanki P nieodzwierciedlone przez autorów (wyłączone z mianownika): {not_intro}")
    pr("N_w to wykryte i potwierdzone błędy naturalne, nie czułość na wszystkie błędy naturalne.")

    if a.stage == "dry":
        zero = sorted(rid for rid, r in runsd.items() if r["status"] == "completed" and not by_run.get(rid))
        no_min = sorted(rid for rid, r in runsd.items() if r["status"] == "completed" and r["minutes"] is None)
        pr("\n## Kontrola operatora (do zapisu w dzienniku próby suchej)")
        pr(f"Recenzje bez ustaleń – potwierdź ważną odpowiedź w raw_file: {', '.join(zero) or 'brak'}")
        pr(f"Recenzje bez pomiaru czasu: {', '.join(no_min) or 'brak'}")
        pr(f"Brakujące lub nieudane recenzje: {', '.join(missing) or 'brak'}")
        pr("Plików surowych odpowiedzi nie sprawdzono (--raw-dir)." if not a.raw_dir else "Pliki surowych odpowiedzi: obecne.")
        pr("Mapowania nie sprawdzono (--mapping)." if not a.mapping else "Mapowanie surowe odpowiedzi → findings.csv: pełne i jednoznaczne.")
        return 0
    data_ok = not missing
    label_v = "WERDYKT (diagnostyczny, nieważny)" if a.diagnostic else "WERDYKT"
    for hi, lo, label in COMPARISONS:
        s = stats_for(t, briefs, authors, hi, lo)
        ci = bootstrap(t, briefs, authors, hi, lo, a.boot, rng)
        pr(f"\n## {hi}−{lo}: {label}")
        for au in authors:
            ci_s = "n/d" if ci is None else f"[{ci[au][0]:+.3f}, {ci[au][1]:+.3f}]"
            prec_s = f"Δprecyzji={fmt(s[(au, 'prec')])}" if s[(au, "prec")] is not None else \
                f"precyzja {hi}={fmt(s[(au, 'prec_hi')], '.2f')}, {lo}={fmt(s[(au, 'prec_lo')], '.2f')} " \
                f"(n/d = brak ocenianych ustaleń)"
            pr(f"{au}: ΔR_w={fmt(s[au])} CI {ci_s}  {prec_s}  koszt {hi}/{lo}={fmt(s[(au, 'cost')], '.2f')}")
        ci_p = "n/d" if ci is None else f"[{ci['pooled'][0]:+.3f}, {ci['pooled'][1]:+.3f}]"
        pr(f"efekt łączny = {fmt(s['pooled'])}  CI {ci_p}  asymetria = {fmt(s['asym'])}")
        v = verdict(s, ci, authors, data_ok)
        if a.stage == "pilot":
            pr(f"Kategoria (kierunkowa, pilotaż, bez rekomendacji): {v}")
        else:
            pr(f"{label_v}: {v} – {VERDICTS[v]}")
    pr("\nZałożenie interpretacji: średnia kierunków znosi różnicę jakości recenzentów tylko przy addytywności "
       "(brak interakcji autor×recenzent). Wynik dotyczy badanych modeli, wersji i warunków.")
    return 0


if __name__ == "__main__":
    # Wynik zawiera znaki spoza stron kodowych konsoli (np. cp1250 na Windows przy przekierowaniu): zawsze UTF-8.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
