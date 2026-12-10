"""Read opinion hearing reports (Form 2, .docx) into records.csv and pairs.csv.

Form 2 (意見聴取報告書 様式2) is the report a developer submits to the City of
Kyoto under Article 47(2) of the Urban Townscape Improvement Ordinance after a
townscape consultation meeting held with a community townscape council. Every
council in the city receives the same form, which makes it a common input unit.

What is read
    (1) Outline table  : block name from the site address, year from the
                         meeting date, use type from the project outline.
    (2) Opinion/response table : numbered rows "意見" / "回答" -> one pair each.
    (3) Remarks        : "意見N ... 検討中/相談中" marks pair N as deferred.

What is NOT read (and never written to any file)
    addressee, applicant name and address, lot number, site area, the day and
    month of the meeting, participant names.

Usage
    python parse_form2.py --out data/ report1.docx report2.docx ...
    python parse_form2.py --out data/ --ledger ledger.csv reports/*.docx

The optional ledger (CSV with columns file,record_id,project_id,meeting_type,
year,block,use_type,unmanned,recorder) overrides anything read from the file.
Keep the ledger outside the repository: it links files to projects.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import sys

try:
    from docx import Document  # python-docx
except ImportError:  # pragma: no cover
    sys.exit("python-docx is required: pip install python-docx")

from code_rules import guess_use_type, is_request, mentions_unmanned, response_type

RECORD_FIELDS = ["record_id", "project_id", "meeting_type", "year", "block", "use_type", "unmanned", "recorder", "n_pairs"]
PAIR_FIELDS = ["record_id", "pair_no", "opinion", "response", "opinion_side", "is_request", "response_type", "deferred_by_remarks"]

_BLOCK_RE = re.compile(r"([^\s　，,、／/（）()]+?町)")
_YEAR_RE = re.compile(r"(20\d{2}|19\d{2})\s*年")
_REMARK_NO_RE = re.compile(r"意見\s*[（(]?\s*(\d+)")
_PAIR_NO_RE = re.compile(r"^\s*(\d+)\s*$")


def _cells(row):
    """Return the row's cell texts with merged duplicates collapsed."""
    out = []
    for c in row.cells:
        t = c.text.strip()
        if not out or t != out[-1]:
            out.append(t)
    return out


def _find_tables(doc):
    outline = pairs = remarks = None
    for t in doc.tables:
        texts = [c.text for r in t.rows for c in r.cells]
        joined = "".join(texts)
        if outline is None and "地名及び地番" in joined:
            outline = t
        elif pairs is None and any(x.strip() == "意見" for x in texts) and any(x.strip() == "回答" for x in texts):
            pairs = t
        elif remarks is None and ("検討中" in joined or "相談中" in joined) and "意見" in joined and pairs is not None:
            remarks = t
    return outline, pairs, remarks


def parse_outline(table):
    info = {"block": "", "year": "", "outline": "", "meeting_type": "consultation"}
    if table is None:
        return info
    for r in table.rows:
        cells = _cells(r)
        label = " ".join(cells[:-1])
        value = cells[-1] if cells else ""
        if "地名及び地番" in label:
            m = _BLOCK_RE.search(value.replace("京都市下京区", ""))
            info["block"] = m.group(1) if m else ""
        elif "計画の概要" in label or (cells and "計画の概要" in cells[0]):
            info["outline"] = value
        elif "日　時" in label or "日時" in label:
            m = _YEAR_RE.search(value)
            info["year"] = m.group(1) if m else ""
    return info


def parse_pairs(table):
    """Yield (no, opinion, response) for numbered rows; the (例) row is skipped."""
    if table is None:
        return []
    current = {}
    out = []
    for r in table.rows:
        cells = _cells(r)
        if len(cells) < 2:
            continue
        no, kind = cells[0], cells[1] if len(cells) > 2 else ""
        text = cells[-1] if len(cells) > 2 else ""
        if not _PAIR_NO_RE.match(no):
            continue  # skips "(例)" and header rows
        no = int(no)
        current.setdefault(no, {"opinion": "", "response": ""})
        if kind.startswith("意見"):
            current[no]["opinion"] = text
        elif kind.startswith("回答"):
            current[no]["response"] = text
    for no in sorted(current):
        o, a = current[no]["opinion"].strip(), current[no]["response"].strip()
        if o or a:
            out.append((no, o, a))
    return out


def parse_remarks(table):
    """Return the set of pair numbers the remarks mark as still under consideration."""
    if table is None:
        return set()
    nos = set()
    for r in table.rows:
        for c in r.cells:
            for line in c.text.splitlines():
                if line.startswith("(例") or line.startswith("（例"):
                    continue
                if "検討中" in line or "相談中" in line:
                    nos.update(int(n) for n in _REMARK_NO_RE.findall(line))
    return nos


def record_id_for(path: str) -> str:
    h = hashlib.sha1(os.path.basename(path).encode("utf-8")).hexdigest()[:6]
    return f"R{h}"


def parse_file(path: str, ledger_row: dict | None = None):
    doc = Document(path)
    outline_t, pairs_t, remarks_t = _find_tables(doc)
    info = parse_outline(outline_t)
    pairs = parse_pairs(pairs_t)
    deferred = parse_remarks(remarks_t)

    rec = {
        "record_id": record_id_for(path),
        "project_id": "",
        "meeting_type": info["meeting_type"],
        "year": info["year"],
        "block": info["block"],
        "use_type": guess_use_type(info["outline"]),
        "unmanned": int(mentions_unmanned(info["outline"])),
        "recorder": "developer",
        "n_pairs": len(pairs),
    }
    if ledger_row:
        for k in RECORD_FIELDS:
            if ledger_row.get(k):
                rec[k] = ledger_row[k]
    if not rec["project_id"]:
        rec["project_id"] = "P" + rec["record_id"][1:]

    rows = []
    for no, o, a in pairs:
        rt = response_type(a)
        by_remarks = no in deferred
        if by_remarks:
            rt = "deferred"
        rows.append({
            "record_id": rec["record_id"], "pair_no": no, "opinion": o, "response": a,
            "opinion_side": "unknown", "is_request": int(is_request(o)),
            "response_type": rt, "deferred_by_remarks": int(by_remarks),
        })
    return rec, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="Form 2 .docx files")
    ap.add_argument("--out", default="data", help="output directory (records.csv, pairs.csv)")
    ap.add_argument("--ledger", help="optional CSV overriding record metadata by file name")
    args = ap.parse_args(argv)

    ledger = {}
    if args.ledger:
        with open(args.ledger, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                ledger[os.path.basename(row["file"])] = row

    os.makedirs(args.out, exist_ok=True)
    recs, pairs = [], []
    for p in args.files:
        rec, rows = parse_file(p, ledger.get(os.path.basename(p)))
        recs.append(rec)
        pairs.extend(rows)
        print(f"{os.path.basename(p)}: {rec['block'] or '?'} / {rec['use_type'] or '?'} / {rec['year'] or '?'} / {len(rows)} pairs")

    with open(os.path.join(args.out, "records.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=RECORD_FIELDS)
        w.writeheader(); w.writerows(recs)
    with open(os.path.join(args.out, "pairs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=PAIR_FIELDS)
        w.writeheader(); w.writerows(pairs)
    print(f"wrote {len(recs)} records, {len(pairs)} pairs -> {args.out}/")


if __name__ == "__main__":
    main()
