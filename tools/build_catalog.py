# -*- coding: utf-8 -*-
"""Build catalog.json: a quick index of one person's folder, for agents.

An agent that has to answer a question, present a report or check something
reads catalog.json first and then opens only the files and line ranges it
needs, instead of loading whole folders into context. The context stays free
for talking with the user and for analysis.

Usage:  python -X utf8 build_catalog.py <person folder>

Run it at the end of every step that changes analysis/, verify/, present/ or
records/ (see the stage documents), and commit catalog.json with that change.

Writes <person folder>/catalog.json. It holds paths, sizes, row counts, column
names, section headings with line ranges and the one-line text of
verify/INDEX.md. Level-1 headings are left out because a document title may
carry the person's name. It is a local working file: never copy it into
present/ or publish it.

The folder layout and file names follow naming.md; files the layout does not
know are still listed, without a description.
"""
import csv
import datetime
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

# What each file in the standard layout is for: (pattern, kind, audience, summary).
# audience: user = meant for the person to open; internal = working file.
DESCRIBE = [
    ("README.md", "entry", "user", "Start here: where things are, how to report back. Points agents to catalog.json."),
    ("profile.md", "profile", "internal", "Profile: date of birth, residence and travel history, occupation, habits, family history, clinics."),
    ("analysis/report-lay.md", "report", "user", "Stage 2 report in plain language (source text for any lay presentation)."),
    ("analysis/report-pro.md", "report", "user", "Stage 2 report for clinicians (source text for any professional presentation)."),
    ("analysis/review.md", "review", "internal", "Independent review rounds: what was checked, what changed, commit ids."),
    ("analysis/targeted/INDEX.md", "targeted", "internal", "Register of targeted analyses (T numbers)."),
    ("analysis/targeted/*/plan.md", "targeted", "internal", "Question and plan of one targeted analysis."),
    ("analysis/targeted/*/result.md", "targeted", "user", "Answer of one targeted analysis, with its effect on the main analysis."),
    ("analysis/targeted/*/review.md", "targeted", "internal", "Review of one targeted analysis."),
    ("analysis/targeted/*/tables/*.csv", "targeted", "internal", "Tables of one targeted analysis."),
    ("analysis/tables/labs.csv", "table", "internal", "Every lab value, one row each: date, record, institution, optional lab_group and time, reference range."),
    ("analysis/tables/lab_trends.csv", "table", "internal", "Computed: trend per test per laboratory (slope, first out-of-range value, changes beyond RCV)."),
    ("analysis/tables/derived.csv", "table", "internal", "Computed: derived indices per date and laboratory (eGFR, FIB-4, MELD and others)."),
    ("analysis/tables/derived-extra.csv", "table", "internal", "Derived indices the calculator does not cover, filled in by the model."),
    ("analysis/tables/findings.csv", "table", "internal", "Findings: explained or not, next step, V numbers."),
    ("analysis/tables/patterns.csv", "table", "internal", "Pattern checklist results."),
    ("analysis/tables/med-review.csv", "table", "internal", "Medication review."),
    ("analysis/tables/meds.csv", "table", "internal", "Medication events."),
    ("analysis/tables/vitals.csv", "table", "internal", "Vital signs: blood pressure, weight, height and others."),
    ("analysis/tables/biovar.csv", "table", "internal", "Within-subject biological variation (CVi) used for RCV."),
    ("analysis/tables/background.csv", "table", "internal", "Background items (sex, date of birth and others)."),
    ("analysis/tables/*.csv", "table", "internal", "Stage 2 table."),
    ("verify/INDEX.md", "verify", "user", "Items the user is asked to check (V numbers), with status and impact; one file per item in verify/."),
    ("present/INDEX.md", "present", "internal", "Register of presentation outputs: unit, form, file or address, analysis version, checks."),
    ("present/*/report-data.js", "present", "internal", "Presentation data of one unit."),
    ("present/*/*", "present", "user", "Presentation output."),
    ("records/index.csv", "records", "internal", "One row per record (R number): date, type, specialty, institution, problems, file, source pages."),
    ("records/problems.csv", "records", "internal", "Problem codes with SNOMED CT concepts (optional note column)."),
    ("records/pages/*.csv", "records", "internal", "Page map of one source file: each page -> record, duplicate or no content, with a one-line summary."),
    ("records/merged/*", "records", "internal", "All records of a period in one file, for reading straight through."),
    ("source/SOURCES.md", "source", "internal", "Register of sealed source files and the check log. Do not open source files without the user's permission."),
]

# Files whose headings are indexed with line ranges.
SECTIONED = ["README.md", "profile.md", "analysis/*.md", "analysis/targeted/*/*.md", "verify/INDEX.md",
             "present/INDEX.md", "source/SOURCES.md"]

TASKS = [
    {"task": "Answer a question about the person", "read_first": ["profile.md", "analysis/report-pro.md (sections)", "records/index.csv"]},
    {"task": "Present a report (page, PDF, other)", "read_first": ["present/INDEX.md", "analysis/report-*.md or targeted result.md (sections)", "verify (open items are shown as unconfirmed)"]},
    {"task": "Look up a lab value or trend", "read_first": ["analysis/tables/labs.csv", "analysis/tables/lab_trends.csv"]},
    {"task": "Find the record behind a statement", "read_first": ["records/index.csv (R number -> file and source pages)"]},
    {"task": "Tell the user what still needs checking", "read_first": ["verify/INDEX.md"]},
    {"task": "New files arrived", "read_first": ["inbox/", "source/SOURCES.md", "records/pages/"]},
]

RULES = [
    "Read this file first; open only the files and line ranges you need.",
    "sections are [first_line, last_line, level, title], 1-based, valid at git_head. If an indexed file changed since, rebuild first.",
    "source/ is sealed: do not open source files without the user's permission. work/ is local-only and may hold identifiers.",
    "Anything shown to the user that depends on an open verify item is marked as unconfirmed.",
    "Presentation: the caller decides whether and in what form; say which method you will use before building it. Outputs carry no ID numbers, phone numbers, e-mails or street addresses.",
    "When you tell the user about a file, give its full path; README.md is the user's entry point.",
    "This catalog is local: never copy it into present/ or publish it.",
]

SKIP_TOP = {".git", "work", "inbox", "source", "__pycache__"}
OPEN_STATUS = "待核对"


def match(path, patterns):
    return any(fnmatch.fnmatchcase(path, p) and path.count("/") == p.count("/") for p in patterns)


def describe(path):
    for pat, kind, audience, summary in DESCRIBE:
        if fnmatch.fnmatchcase(path, pat) and path.count("/") == pat.count("/"):
            return kind, audience, summary
    return None


def headings(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    out, in_code = [], False
    for i, line in enumerate(lines, 1):
        if line.startswith("```"):
            in_code = not in_code
            continue
        m = None if in_code else re.match(r"^(#{2,3}) (.+)$", line)  # level 1 may carry the name
        if m:
            out.append([i, len(lines), len(m.group(1)), m.group(2).strip()])
    for k, h in enumerate(out):
        for h2 in out[k + 1:]:
            if h2[2] <= h[2]:
                h[1] = h2[0] - 1
                break
    return out, len(lines)


def csv_info(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))
    return {"rows": max(len(rows) - 1, 0), "columns": rows[0] if rows else []}


def verify_items(root):
    p = root / "verify" / "INDEX.md"
    items = []
    if not p.exists():
        return items
    for line in p.read_text(encoding="utf-8").split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 7 and re.fullmatch(r"V\d+", cells[0]):
            link = re.search(r"\(([^)]+)\)", cells[6])
            items.append({"id": cells[0], "found": cells[1], "category": cells[2], "summary": cells[3],
                          "status": cells[4], "impact": cells[5], "file": "verify/" + link.group(1) if link else ""})
    return items


def records_summary(root):
    idx = root / "records" / "index.csv"
    if not idx.exists():
        return {}
    with open(idx, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    dates = sorted(r["date"] for r in rows if r.get("date"))
    by_type = {}
    for r in rows:
        by_type[r.get("type", "")] = by_type.get(r.get("type", ""), 0) + 1
    return {"count": len(rows), "first_date": dates[0] if dates else None, "last_date": dates[-1] if dates else None,
            "by_type": by_type, "how_to_open": "records/index.csv: 'file' is relative to records/; source and pages point into the sealed source files."}


def git_head(root):
    try:
        return subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def dump(obj):
    """JSON with one line per list item: compact to read, easy to search line by line."""
    def one(x):
        return json.dumps(x, ensure_ascii=False, separators=(",", ":"))

    def block(v, pad):
        return "[\n" + ",\n".join(pad + one(x) for x in v) + "\n" + pad[:-1] + "]" if v else "[]"

    parts = []
    for k, v in obj.items():
        if isinstance(v, list):
            parts.append(f' "{k}":' + block(v, "  "))
        elif isinstance(v, dict) and any(isinstance(x, list) for x in v.values()):
            inner = [f'  "{k2}":' + (block(v2, "   ") if isinstance(v2, list) else one(v2)) for k2, v2 in v.items()]
            parts.append(f' "{k}":{{\n' + ",\n".join(inner) + "\n }")
        else:
            parts.append(f' "{k}":' + one(v))
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        sys.exit(f"not a folder: {root}")

    files = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        r = p.relative_to(root).as_posix()
        top = r.split("/")[0]
        if (top in SKIP_TOP and r != "source/SOURCES.md") or r in ("catalog.json", ".gitignore"):
            continue
        if re.fullmatch(r"records/\d{4}/[^/]+", r) or re.fullmatch(r"verify/V\d+_[^/]+", r):
            continue  # single records: through records/index.csv; verify items: listed under "verify"
        e = {"path": r, "bytes": p.stat().st_size}
        d = describe(r)
        if d:
            e.update({"kind": d[0], "audience": d[1], "summary": d[2]})
        if p.suffix == ".md":
            hs, n = headings(p)
            e["lines"] = n
            if match(r, SECTIONED):
                e["sections"] = hs
        elif p.suffix == ".csv":
            e.update(csv_info(p))
        files.append(e)

    items = verify_items(root)
    catalog = {
        "person": root.name,
        "generated": datetime.date.today().isoformat(),
        "git_head": git_head(root),
        "rebuild": f"python -X utf8 <workflow>/tools/build_catalog.py <folder of {root.name}>",
        "rules": RULES,
        "tasks": TASKS,
        "verify": {"open": sum(1 for v in items if v["status"] == OPEN_STATUS), "items": items},
        "records": records_summary(root),
        "files": files,
    }
    (root / "catalog.json").write_text(dump(catalog), encoding="utf-8")
    print(f"catalog.json: {len(files)} files, {len(items)} verify items "
          f"({catalog['verify']['open']} open), {catalog['records'].get('count', 0)} records")


if __name__ == "__main__":
    main()
