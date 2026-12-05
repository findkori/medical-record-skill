"""Stage 2 calculator: lab trends and derived indices from the tables the model has built.

The model builds analysis/tables/labs.csv, vitals.csv, background.csv and biovar.csv from records/
(stage 2 step 1). This script only does the arithmetic, so the same input always gives the same
numbers. It reads nothing else and writes two files, both fully regenerated on every run:

  analysis/tables/lab_trends.csv   one row per test key per laboratory (trends use one lab only)
  analysis/tables/derived.csv      derived indices per same-day, same-lab group, plus BMI and
                                   weight change from vitals.csv

Indices that need inputs from clinical notes (Child-Pugh, QTc, cardiovascular risk scores,
pack-years, blood-pressure grade by local guideline) are not calculated here; the model writes
them to analysis/tables/derived-extra.csv with the inputs, formula and record ids.

Usage:  python -X utf8 calc_labs.py <patient folder> [--sex F|M] [--dob YYYY-MM-DD]
        (sex and date of birth default to the "sex" and "date of birth" rows of background.csv)

Input columns (extra columns are ignored):
  labs.csv        date, rid, institution, key, value, unit, ref_low, ref_high; optional lab_group, time
                  value: number only, empty when the result is not numeric or censored (<, >)
                  lab_group: fill only when there is evidence that differently named institutions
                  use one laboratory system (state the evidence in the note column); rows with the
                  same lab_group are treated as one laboratory. Empty: the institution is the lab.
                  Results from a different method on the same day (e.g. albumin by electrophoresis)
                  need their own key (e.g. Alb_SPE); the same key twice in one record (same rid, lab and
                  date) is reported and only the first row in file order is used. Repeat draws on
                  the same day are separate records and are all kept.
                  time: collection time HH:MM, when the source gives it. Fill it when one lab has
                  more than one draw on a day: trends are ordered by date and time, and derived
                  indices are grouped by date, lab and time. Without it, an index whose input was
                  measured in more than one record that day is left empty (draws are not mixed),
                  and a change next to a same-day draw without time is marked "order unknown".
  vitals.csv      date, rid, weight_kg, height_cm
  biovar.csv      key, CVi_percent, source           (within-subject biological variation;
                  start from references/biovar-ricos2014.csv next to tools/)
  background.csv  item, value

Test keys and the units the formulas expect (other units are reported, not converted):
  TP, Alb g/L; Creat, TBil, Fe, TIBC umol/L; Na, K, Cl, HCO3, Ca, Urea, Glu_fasting, Glu_random,
  TC, HDL, TG mmol/L; ALT, AST, ALP U/L; PLT, Neut, Lymph 10^9/L; INR (no unit); uACR mg/mmol;
  HbA1c %.
"""
import csv, datetime as dt, math, re, sys, pathlib
from collections import defaultdict

UNITS = {
    "g/L": {"TP", "Alb"},
    "umol/L": {"Creat", "TBil", "Fe", "TIBC"},
    "mmol/L": {"Na", "K", "Cl", "HCO3", "Ca", "Urea", "Glu_fasting", "Glu_random", "TC", "HDL", "TG"},
    "U/L": {"ALT", "AST", "ALP"},
    "10^9/L": {"PLT", "Neut", "Lymph"},
    "": {"INR"},
    "mg/mmol": {"uACR"},
    "%": {"HbA1c"},
}
EXPECT = {k: u for u, ks in UNITS.items() for k in ks}
ALIAS = {"umol/l": "umol/L", "µmol/l": "umol/L", "mmol/l": "mmol/L", "g/l": "g/L", "u/l": "U/L", "iu/l": "U/L",
         "10*9/l": "10^9/L", "x10*9/l": "10^9/L", "x10^9/l": "10^9/L", "10^9/l": "10^9/L", "giga/l": "10^9/L",
         "mg/mmol": "mg/mmol", "mg/mmol cr": "mg/mmol", "%": "%", "": "", "ratio": "", "inr": ""}


def unit_ok(key, unit):
    if key not in EXPECT:
        return True
    return ALIAS.get((unit or "").strip().lower(), (unit or "").strip()) == EXPECT[key]


def fnum(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8"))) if path.exists() else []


def years(a, b):
    return (dt.date.fromisoformat(b[:10]) - dt.date.fromisoformat(a[:10])).days / 365.25


def g(v):
    return f"{v:g}"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    T = pathlib.Path(sys.argv[1]) / "analysis" / "tables"
    args = sys.argv[2:]
    bg = {r["item"].strip().lower(): r["value"] for r in read(T / "background.csv")}
    sex = args[args.index("--sex") + 1] if "--sex" in args else ("F" if bg.get("sex", "").lower().startswith("f") else "M" if bg.get("sex", "").lower().startswith("m") else "")
    m = re.search(r"\d{4}-\d{2}-\d{2}", args[args.index("--dob") + 1] if "--dob" in args else bg.get("date of birth", ""))
    dob = m.group(0) if m else ""
    if sex not in ("F", "M") or not dob:
        sys.exit("need sex and date of birth: add 'sex' and 'date of birth' rows to background.csv, or pass --sex and --dob")
    female = sex == "F"

    def age(d):
        return int(years(dob, d))

    labs, notes = [], []
    for r in read(T / "labs.csv"):
        v = fnum(r.get("value"))
        if v is None or not r.get("date"):
            continue
        if not unit_ok(r["key"], r.get("unit")):
            notes.append(f"{r['date']} {r['key']} ({r.get('rid')}): unit '{r.get('unit')}' is not {EXPECT[r['key']]}; not used in formulas")
            r["_skip_formula"] = True
        r["_v"] = v
        r["_lab"] = (r.get("lab_group") or "").strip() or (r.get("institution") or "unknown").split(" (")[0].strip()
        r["_t"] = (r.get("time") or "").strip()
        labs.append(r)
    if not labs:
        sys.exit(f"no numeric rows in {T / 'labs.csv'}")
    seen, kept = {}, []
    for r in labs:
        k = (r["key"], r["_lab"], r["date"][:10], r.get("rid"))
        if k in seen:
            first = seen[k]
            notes.append(f"{k[2]} {k[0]} at {k[1]}: {g(r['_v'])} ({r.get('rid')}) dropped, {g(first['_v'])} ({first.get('rid')}) used; "
                         "give a different method its own key")
            continue
        seen[k] = r
        kept.append(r)
    labs = kept

    # ---------------------------------------------------------------- trends (per key, per laboratory)
    cvi = {r["key"]: fnum(r.get("CVi_percent")) for r in read(T / "biovar.csv")}

    def rcv(key):  # 95 % two-sided; CVa assumed 0.5 x CVi
        c = cvi.get(key)
        return 1.96 * math.sqrt(2) * math.sqrt(c ** 2 + (0.5 * c) ** 2) if c else None

    series = defaultdict(list)
    for r in labs:
        series[(r["key"], r["_lab"])].append(r)
    trend = []
    for (key, lab), rs in sorted(series.items()):
        rs.sort(key=lambda r: (r["date"], r["_t"]))
        xs = [years(rs[0]["date"], r["date"]) for r in rs]
        ys = [r["_v"] for r in rs]
        slope = ""
        if len(rs) >= 3 and xs[-1] - xs[0] > 0.5:
            mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
            sxx = sum((x - mx) ** 2 for x in xs)
            slope = round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx, 3) if sxx else ""

        def flag(r):
            lo, hi = fnum(r.get("ref_low")), fnum(r.get("ref_high"))
            return "H" if hi is not None and r["_v"] > hi else "L" if lo is not None and r["_v"] < lo else ""
        out = [r for r in rs if flag(r)]
        rv = rcv(key)
        per_day = defaultdict(int)
        for r in rs:
            per_day[r["date"][:10]] += 1

        def placed(r):  # position known: a time, or the only result that day
            return bool(r["_t"]) or per_day[r["date"][:10]] == 1
        sig = []
        if rv:
            for a, b in zip(rs, rs[1:]):
                if a["_v"]:
                    ch = (b["_v"] - a["_v"]) / a["_v"] * 100
                    if abs(ch) > rv:
                        same_day = a["date"][:10] == b["date"][:10]
                        when = (f"{a['date']} {a['_t']}->{b['_t']}" if same_day and a["_t"] and b["_t"] else
                                f"{a['date']}->{b['date']}")
                        unknown = "" if placed(a) and placed(b) else " order unknown: same-day draw without time"
                        sig.append(f"{when} {g(a['_v'])}->{g(b['_v'])} ({ch:+.0f}%){unknown}")
        last = rs[-1]
        hi, lo = fnum(last.get("ref_high")), fnum(last.get("ref_low"))
        dist = f"{(last['_v'] - hi) / hi * 100:+.0f}% vs ULN {g(hi)}" if hi else f"{(last['_v'] - lo) / lo * 100:+.0f}% vs LLN {g(lo)}" if lo else ""
        trend.append([key, lab, len(rs), rs[0]["date"], g(ys[0]), last["date"], g(ys[-1]), last.get("unit", ""), g(min(ys)), g(max(ys)),
                      slope, f"{out[0]['date']} {g(out[0]['_v'])} ({flag(out[0])})" if out else "", len(out), dist,
                      "" if rv is None else round(rv, 1), "; ".join(sig) if rv else "no CVi in biovar.csv: judge qualitatively",
                      "; ".join(f"{r['date']}={g(r['_v'])}{flag(r)}[{r['rid']}]" for r in rs)])

    # ---------------------------------------------------------------- derived indices per same-day, same-lab group
    groups, repeats = defaultdict(dict), defaultdict(set)
    for r in labs:
        if not r.get("_skip_formula"):
            gk = (r["date"][:10] + (" " + r["_t"] if r["_t"] else ""), r["_lab"])
            if r["key"] in groups[gk] and groups[gk][r["key"]]["rid"] != r.get("rid"):
                repeats[gk].add(r["key"])
            groups[gk].setdefault(r["key"], r)
    acr_rows = sorted((r for r in labs if r["key"] == "uACR" and not r.get("_skip_formula")), key=lambda r: r["date"])
    der = []

    for (d, lab), G in sorted(groups.items()):
        a = age(d[:10])
        rep = repeats[(d, lab)]

        def v(k):
            return G[k]["_v"]

        def add(metric, value, keys, formula, interp="", extra_rids=()):
            rids = sorted({G[k]["rid"] for k in keys if k in G} | set(extra_rids))
            amb = [k for k in keys if k in rep]
            if amb:
                der.append([d, lab, metric, "", ";".join(rids), "", formula,
                            f"not calculated: {', '.join(amb)} measured in more than one record this day; fill the time column"])
                return
            der.append([d, lab, metric, value, ";".join(rids), ", ".join(f"{k}={g(v(k))}" for k in keys if k in G), formula, interp])

        def missing(metric, keys, formula, have):
            der.append([d, lab, metric, "", ";".join(sorted({G[k]["rid"] for k in have if k in G})), "", formula,
                        "missing " + ", ".join(k for k in keys if k not in G)])

        def uln(k):
            return fnum(G[k].get("ref_high"))

        if "TP" in G and "Alb" in G:
            glob = v("TP") - v("Alb")
            add("Globulin (g/L)", round(glob, 1), ["TP", "Alb"], "TP - Alb", "high (>35)" if glob > 35 else "")
            if glob > 0:
                ag = v("Alb") / glob
                add("A/G ratio", round(ag, 2), ["TP", "Alb"], "Alb / (TP - Alb)", "inverted (<1)" if ag < 1 else "")
        elif "Alb" in G or "TP" in G:
            missing("Globulin, A/G ratio", ["TP", "Alb"], "TP - Alb", ["TP", "Alb"])
        if all(k in G for k in ("Na", "Cl", "HCO3")):
            agap = v("Na") - v("Cl") - v("HCO3")
            add("Anion gap (mmol/L)", round(agap, 1), ["Na", "Cl", "HCO3"], "Na - (Cl + HCO3)")
            if "Alb" in G:
                add("Anion gap, albumin-corrected (mmol/L)", round(agap + 0.25 * (40 - v("Alb")), 1), ["Na", "Cl", "HCO3", "Alb"], "AG + 0.25 x (40 - Alb g/L)")
        elif "Na" in G:
            missing("Anion gap", ["Na", "Cl", "HCO3"], "Na - (Cl + HCO3)", ["Na", "Cl", "HCO3"])
        if "Ca" in G and "Alb" in G:
            add("Corrected calcium (mmol/L)", round(v("Ca") + 0.02 * (40 - v("Alb")), 2), ["Ca", "Alb"], "Ca + 0.02 x (40 - Alb g/L)")
        gk = "Glu_fasting" if "Glu_fasting" in G else "Glu_random" if "Glu_random" in G else None
        if gk and "Na" in G and "Urea" in G:
            add("Calculated osmolality (mOsm/kg)", round(2 * v("Na") + v(gk) + v("Urea")), ["Na", gk, "Urea"], "2 Na + glucose + urea")
        if "Creat" in G:
            scr = v("Creat") / 88.4
            k_, al = (0.7, -0.241) if female else (0.9, -0.302)
            e = 142 * min(scr / k_, 1) ** al * max(scr / k_, 1) ** -1.200 * 0.9938 ** a * (1.012 if female else 1)
            st = "G1" if e >= 90 else "G2" if e >= 60 else "G3a" if e >= 45 else "G3b" if e >= 30 else "G4" if e >= 15 else "G5"
            add("eGFR CKD-EPI 2021 creatinine (mL/min/1.73m2)", round(e), ["Creat"], f"CKD-EPI 2021, {'female' if female else 'male'}, age {a}", st)
            if e < 60:
                near = [r for r in acr_rows if abs(years(r["date"], d[:10])) <= 1]
                if near:
                    acr = min(near, key=lambda r: abs(years(r["date"], d[:10])))
                    lp = (-0.2201 * (a / 10 - 7.036) + 0.2467 * ((0 if female else 1) - 0.5642) - 0.5567 * (e / 5 - 7.222)
                          + 0.4510 * (math.log(acr["_v"] * 8.84) - 5.137))
                    add("KFRE 4-variable (non-North America calibration: see note)", f"2y {(1 - 0.9750 ** math.exp(lp)) * 100:.2f}% / 5y {(1 - 0.9240 ** math.exp(lp)) * 100:.2f}%",
                        ["Creat"], f"Tangri 2016 4-variable, North America baseline; age {a}, eGFR {e:.0f}, ACR {g(acr['_v'])} mg/mmol ({acr['date']})",
                        "use the regional calibration if the patient lives outside North America", [acr["rid"]])
                else:
                    missing("KFRE 4-variable", ["uACR within 1 year"], "Tangri 2016", ["Creat"])
        if "uACR" in G:
            x = v("uACR")
            add("ACR category", g(x), ["uACR"], "KDIGO A1 <3, A2 3-30, A3 >30 mg/mmol", "A1" if x < 3 else "A2" if x <= 30 else "A3")
        if "ALT" in G and "ALP" in G and uln("ALT") and uln("ALP"):
            R_ = (v("ALT") / uln("ALT")) / (v("ALP") / uln("ALP"))
            add("Liver injury R ratio", round(R_, 2), ["ALT", "ALP"], "(ALT/ULN) / (ALP/ULN)",
                "hepatocellular (>=5)" if R_ >= 5 else "cholestatic (<=2)" if R_ <= 2 else "mixed")
        elif "ALT" in G:
            missing("Liver injury R ratio", ["ALP"] if "ALP" not in G else ["ULN of ALT/ALP"], "(ALT/ULN) / (ALP/ULN)", ["ALT", "ALP"])
        if "AST" in G and "ALT" in G and v("ALT"):
            r_ = v("AST") / v("ALT")
            add("AST/ALT ratio", round(r_, 2), ["AST", "ALT"], "AST / ALT", ">2 (alcohol or advanced fibrosis?)" if r_ > 2 else ">1" if r_ > 1 else "")
        if all(k in G for k in ("AST", "ALT", "PLT")) and v("ALT") and v("PLT"):
            f4 = a * v("AST") / (v("PLT") * math.sqrt(v("ALT")))
            low = 2.0 if a >= 65 else 1.3
            add("FIB-4", round(f4, 2), ["AST", "ALT", "PLT"], f"age {a} x AST / (PLT x sqrt ALT)",
                f"low risk (<{low})" if f4 < low else "high risk (>2.67)" if f4 > 2.67 else f"indeterminate ({low}-2.67)")
            if uln("AST"):
                ap = (v("AST") / uln("AST")) * 100 / v("PLT")
                add("APRI", round(ap, 2), ["AST", "PLT"], "(AST/ULN) x 100 / PLT", ">1 (cirrhosis possible)" if ap > 1 else "")
        elif "ALT" in G or "AST" in G:
            missing("FIB-4 / APRI", ["AST", "ALT", "PLT"], "age x AST / (PLT x sqrt ALT)", ["AST", "ALT", "PLT"])
        if "TBil" in G and "Alb" in G and v("TBil") > 0:
            albi = 0.66 * math.log10(v("TBil")) - 0.085 * v("Alb")
            add("ALBI score", round(albi, 2), ["TBil", "Alb"], "0.66 log10(bilirubin umol/L) - 0.085 albumin g/L",
                "grade 1 (<=-2.60)" if albi <= -2.60 else "grade 2" if albi <= -1.39 else "grade 3 (>-1.39)")
        if all(k in G for k in ("TBil", "INR", "Creat", "Na", "Alb")):
            b = max(v("TBil") / 17.1, 1.0)
            inr = max(v("INR"), 1.0)
            cr = min(max(v("Creat") / 88.4, 1.0), 3.0)
            na = min(max(v("Na"), 125), 137)
            alb = min(max(v("Alb") / 10, 1.5), 3.5)
            m3 = ((1.33 if female else 0) + 4.56 * math.log(b) + 0.82 * (137 - na) - 0.24 * (137 - na) * math.log(b) + 9.09 * math.log(inr)
                  + 11.14 * math.log(cr) + 1.85 * (3.5 - alb) - 1.83 * (3.5 - alb) * math.log(cr) + 6)
            add("MELD 3.0", round(m3), ["TBil", "INR", "Creat", "Na", "Alb"], f"Kim 2021 MELD 3.0 ({'female' if female else 'male'})")
        elif "TBil" in G:
            missing("MELD 3.0", ["INR", "Creat", "Na", "Alb"], "Kim 2021", ["TBil"])
        if "Fe" in G and "TIBC" in G and v("TIBC"):
            add("TSAT calculated (%)", round(v("Fe") / v("TIBC") * 100, 1), ["Fe", "TIBC"], "Fe / TIBC x 100")
        if "TC" in G and "HDL" in G:
            add("non-HDL cholesterol (mmol/L)", round(v("TC") - v("HDL"), 2), ["TC", "HDL"], "TC - HDL")
        if "TG" in G and "HDL" in G and v("HDL"):
            add("TG/HDL ratio (mmol/L units)", round(v("TG") / v("HDL"), 2), ["TG", "HDL"], "TG / HDL")
        if "Neut" in G and "Lymph" in G and v("Lymph"):
            nlr = v("Neut") / v("Lymph")
            add("NLR", round(nlr, 2), ["Neut", "Lymph"], "Neut / Lymph", "raised (>3)" if nlr > 3 else "")

    # ---------------------------------------------------------------- vitals: BMI and weight change
    vit = [r for r in read(T / "vitals.csv") if fnum(r.get("weight_kg"))]
    vit.sort(key=lambda r: r["date"])
    heights = sorted(((r["date"], fnum(r.get("height_cm"))) for r in read(T / "vitals.csv") if fnum(r.get("height_cm"))))
    for r in vit:
        wt = fnum(r["weight_kg"])
        ht = fnum(r.get("height_cm"))
        src = "same measurement"
        if not ht and heights:
            dd, ht = min(heights, key=lambda h: abs(years(h[0], r["date"])))
            src = f"nearest height {g(ht)} cm ({dd})"
        if ht:
            der.append([r["date"], "vitals", "BMI (kg/m2)", round(wt / (ht / 100) ** 2, 1), r.get("rid", ""), f"weight={g(wt)} kg, height={g(ht)} cm ({src})",
                        "weight / height^2", ""])
    for a_, b_ in zip(vit, vit[1:]):
        w1, w2 = fnum(a_["weight_kg"]), fnum(b_["weight_kg"])
        der.append([b_["date"], "vitals", "Weight change", f"{w2 - w1:+.1f} kg ({(w2 - w1) / w1 * 100:+.1f}%) over {years(a_['date'], b_['date']):.1f} y",
                    f"{a_.get('rid', '')};{b_.get('rid', '')}", f"{a_['date']} {g(w1)} kg -> {b_['date']} {g(w2)} kg", "(w2 - w1) / w1",
                    "unintentional loss >=5% in 6-12 months is significant"])
    if len(heights) >= 2:
        (d1, h1), (d2, h2) = heights[0], heights[-1]
        der.append([d2, "vitals", "Height change", f"{h2 - h1:+.1f} cm", "", f"{g(h1)} cm ({d1}) -> {g(h2)} cm ({d2})", "difference",
                    "loss >=2 cm on follow-up (or >=4 cm from young adult height) suggests vertebral fracture; check same device"])

    der.sort(key=lambda r: (r[0], r[1], r[2]))
    with open(T / "lab_trends.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "lab", "n", "first_date", "first_value", "last_date", "last_value", "unit", "min", "max", "slope_per_year",
                    "first_out_of_range", "n_out_of_range", "last_vs_limit", "RCV_percent", "RCV_significant_changes", "all_values"])
        w.writerows(trend)
    with open(T / "derived.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "lab", "metric", "value", "rids", "inputs", "formula", "interpretation"])
        w.writerows(der)
    print(f"sex {sex}, born {dob}; {len(labs)} numeric lab rows")
    print(f"lab_trends.csv: {len(trend)} series (key x lab); derived.csv: {len(der)} rows")
    for n in notes[:40]:
        print("note:", n)
    if len(notes) > 40:
        print(f"note: ... and {len(notes) - 40} more unit mismatches")


if __name__ == "__main__":
    main()
