"""Backup check for a patient's records/ (optional; the model does the real check in stage 1 step 8).

Read-only: it never writes or changes a file. It only reads the uniform formatted data
(records/, records/pages/, source/SOURCES.md), never the source documents, so it works the
same whatever the original file formats were.

Usage:  python -X utf8 check_records.py <patient folder> [--sample N]
Exit code 0 = no problems found, 1 = problems listed.

Checks
  1. Record files: required metadata, rid format and uniqueness, file name and year folder
     match the metadata, known type / spec / flag codes, problem codes in problems.csv.
  2. index.csv: one row per record file, fields equal to the record metadata, sorted by date.
  3. Sources: every record's source is in SOURCES.md and its pages are within the page count.
  4. Page map (records/pages/S<NN>.csv): every page of every source has a destination, and
     page map and record metadata agree.
It also prints problem codes whose SNOMED CT concept is still '?' and a random sample of
records for manual comparison.
"""
import csv, random, re, sys, pathlib

TYPES = set("ENC CON REF LAB IMG PATH PROC OP ED DIS RX MED IMM ADM EXP OTH".split())
SPECS = set("FAM IM CARD NEPH GI HEP END HEM ONC PULM NEUR PSY RHEU ID ALLG DERM GYN URO ORTH SURG "
            "ENT OPH DENT PED GER REHAB ANES EM RAD LAB PATH PHARM TCM UNK".split())
FLAGS = set("ABN CRIT NEW-DX MED-CHG ALLERGY HOSP ILLEG TRANS DUP".split())
REQUIRED = "rid date type spec institution clinician title problems flags source pages also_in language intake".split()
INDEX_COLS = "rid,date,type,spec,institution,clinician,title,problems,flags,file,source,pages,intake".split(",")
DATE = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")


def parse_front(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        line = re.sub(r"\s+#.*$", "", line)  # trailing comment
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip().strip('"\'') for x in v[1:-1].split(",") if x.strip()]
        else:
            v = v.strip('"\'')
        meta[k.strip()] = v
    return meta


def as_list(v):
    return v if isinstance(v, list) else [x for x in re.split(r"[;,]\s*", v or "") if x]


def pages_of(v):
    out = []
    for part in as_list(v) if isinstance(v, list) else re.split(r"[;,]\s*", v or ""):
        m = re.match(r"^(\d+)(?:-(\d+))?$", str(part).strip())
        if m:
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            out.extend(range(a, b + 1))
    return out


def source_pages(sources_md):
    """{S01: page count} from the first table of SOURCES.md.

    The table may be written in any language: the source number is the first column that holds
    S<NN>, and the page count column is found by its header (页数, Pages, Page count ...)."""
    out = {}
    if not sources_md.exists():
        return out
    pages_names = {"页数", "頁數", "pages", "page count", "pages count", "no. of pages", "number of pages"}
    header = None
    for line in sources_md.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        lowered = [c.lower() for c in cells]
        if any(c in pages_names for c in lowered):
            header = lowered
            col = next(i for i, c in enumerate(lowered) if c in pages_names)
            continue
        if header and len(cells) == len(header) and re.match(r"^S\d+$", cells[0]):
            n = re.match(r"^\d+", cells[col])
            if n:
                out[cells[0]] = int(n.group(0))
    return out


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    root = pathlib.Path(sys.argv[1])
    sample = int(sys.argv[sys.argv.index("--sample") + 1]) if "--sample" in sys.argv else 8
    R = root / "records"
    errors, notes = [], []

    # 1. record files
    recs = {}
    for f in sorted(R.glob("[0-9][0-9][0-9][0-9]/*.md")):
        rel = f.relative_to(R).as_posix()
        meta = parse_front(f.read_text(encoding="utf-8"))
        if meta is None:
            errors.append(f"{rel}: no metadata block")
            continue
        missing = [k for k in REQUIRED if k not in meta]
        if missing:
            errors.append(f"{rel}: missing metadata {', '.join(missing)}")
            continue
        rid = meta["rid"]
        if not re.match(r"^R\d{4,}$", rid):
            errors.append(f"{rel}: bad rid {rid}")
        if rid in recs:
            errors.append(f"{rel}: rid {rid} also used by {recs[rid][0]}")
        if not DATE.match(meta["date"]):
            errors.append(f"{rel}: bad date {meta['date']}")
        full = meta["date"] + {4: "-01-01", 7: "-01"}.get(len(meta["date"]), "")
        expect = f"{full[:4]}/{full}_{meta['type']}_{meta['spec']}_{rid}.md"
        if rel != expect:
            errors.append(f"{rel}: file name or folder does not match metadata (expected {expect})")
        if meta["type"] not in TYPES:
            errors.append(f"{rel}: unknown type {meta['type']}")
        if meta["spec"] not in SPECS:
            errors.append(f"{rel}: unknown spec {meta['spec']}")
        for fl in as_list(meta["flags"]):
            if fl not in FLAGS:
                errors.append(f"{rel}: unknown flag {fl}")
        recs[rid] = (rel, meta)
    nums = sorted(int(r[1:]) for r in recs if re.match(r"^R\d+$", r))
    gaps = sorted(set(range(1, nums[-1] + 1)) - set(nums)) if nums else []
    if gaps:
        notes.append(f"record ids not used: {', '.join(f'R{n:04d}' for n in gaps[:20])}{' …' if len(gaps) > 20 else ''}")

    # problem codes
    probs, unconfirmed = set(), []
    pf = R / "problems.csv"
    if pf.exists():
        for row in csv.DictReader(open(pf, encoding="utf-8")):
            probs.add(row.get("code", ""))
            if (row.get("snomed_ct_id") or "?").strip() in ("", "?"):
                unconfirmed.append(row.get("code", ""))
    else:
        errors.append("records/problems.csv missing")
    for rid, (rel, meta) in recs.items():
        for c in as_list(meta["problems"]):
            if probs and c not in probs:
                errors.append(f"{rel}: problem code {c} not in problems.csv")

    # 2. index.csv
    idx_f = R / "index.csv"
    if not idx_f.exists():
        errors.append("records/index.csv missing")
        idx = []
    else:
        idx = list(csv.DictReader(open(idx_f, encoding="utf-8")))
        if idx and list(idx[0].keys()) != INDEX_COLS:
            errors.append(f"index.csv columns are {','.join(idx[0].keys())}, expected {','.join(INDEX_COLS)}")
    seen = set()
    for i, row in enumerate(idx):
        rid = row.get("rid")
        if rid in seen:
            errors.append(f"index.csv: {rid} listed twice")
        seen.add(rid)
        if rid not in recs:
            errors.append(f"index.csv: {rid} has no record file")
            continue
        rel, meta = recs[rid]
        if row.get("file") != rel:
            errors.append(f"index.csv {rid}: file {row.get('file')} but record is {rel}")
        for k in ("date", "type", "spec", "source", "intake"):
            if row.get(k) != meta[k]:
                errors.append(f"index.csv {rid}: {k}={row.get(k)} but record has {meta[k]}")
        for k in ("problems", "flags"):
            if set(as_list(row.get(k))) != set(as_list(meta[k])):
                errors.append(f"index.csv {rid}: {k} differ from record")
        if sorted(pages_of(row.get("pages"))) != sorted(pages_of(meta["pages"])):
            errors.append(f"index.csv {rid}: pages differ from record")
        if i and row.get("date", "") < idx[i - 1].get("date", ""):
            errors.append(f"index.csv: {rid} out of date order")
    for rid in sorted(set(recs) - seen):
        errors.append(f"index.csv: record {rid} ({recs[rid][0]}) not listed")

    # 3. sources
    counts = source_pages(root / "source" / "SOURCES.md")
    if not counts:
        errors.append("source/SOURCES.md: no sources with a page count found")
    for rid, (rel, meta) in recs.items():
        sid = meta["source"]
        if sid not in counts:
            errors.append(f"{rel}: source {sid} not in SOURCES.md")
            continue
        for p in pages_of(meta["pages"]):
            if not 1 <= p <= counts[sid]:
                errors.append(f"{rel}: page {p} outside {sid} 1-{counts[sid]}")

    # 4. page map
    stats = {}
    for sid, n in sorted(counts.items()):
        pm = R / "pages" / f"{sid}.csv"
        if not pm.exists():
            errors.append(f"records/pages/{sid}.csv missing (page map)")
            continue
        rows = {}
        for row in csv.DictReader(open(pm, encoding="utf-8")):
            try:
                rows[int(row["page"])] = row
            except (KeyError, ValueError):
                errors.append(f"records/pages/{sid}.csv: bad row {row}")
        for p in range(1, n + 1):
            row = rows.get(p)
            if not row:
                errors.append(f"{sid} p.{p}: no row in page map")
                continue
            dest = row.get("destination", "")
            stats[dest] = stats.get(dest, 0) + 1
            listed = as_list(row.get("records"))
            if dest == "record":
                for rid in listed:
                    if rid not in recs:
                        errors.append(f"{sid} p.{p}: page map names {rid}, which has no record file")
                    elif not (recs[rid][1]["source"] == sid and p in pages_of(recs[rid][1]["pages"])):
                        errors.append(f"{sid} p.{p}: page map names {rid}, but {rid} does not cite {sid} p.{p}")
                if not listed:
                    errors.append(f"{sid} p.{p}: destination record but no record id")
            elif dest == "duplicate":
                if not row.get("same_as"):
                    errors.append(f"{sid} p.{p}: duplicate without same_as")
            elif dest != "no-content":
                errors.append(f"{sid} p.{p}: unknown destination '{dest}' (record / duplicate / no-content)")
        extra = sorted(p for p in rows if not 1 <= p <= n)
        if extra:
            errors.append(f"records/pages/{sid}.csv: pages outside 1-{n}: {extra[:10]}")
        for rid, (rel, meta) in recs.items():
            if meta["source"] == sid:
                for p in pages_of(meta["pages"]):
                    row = rows.get(p)
                    if row and rid not in as_list(row.get("records")):
                        errors.append(f"{sid} p.{p}: {rid} cites this page but the page map does not list it")

    # report
    dates = sorted(m["date"] for _, m in recs.values())
    print(f"records: {len(recs)}" + (f"; dates {dates[0]} to {dates[-1]}" if dates else ""))
    print(f"sources: {', '.join(f'{s} ({n} pages)' for s, n in sorted(counts.items())) or 'none'}")
    print(f"page destinations: {stats or 'none'}")
    print(f"problem codes without a confirmed SNOMED CT concept: {', '.join(unconfirmed) or 'none'}")
    for n in notes:
        print(f"note: {n}")
    if recs:
        pick = sorted(random.sample(sorted(recs), min(sample, len(recs))))
        print(f"random sample for manual comparison with the source: {', '.join(pick)}")
    if errors:
        print(f"\n{len(errors)} problems:")
        print("\n".join(errors[:200]))
        if len(errors) > 200:
            print(f"... and {len(errors) - 200} more")
        sys.exit(1)
    print("NO PROBLEMS FOUND")


if __name__ == "__main__":
    main()
