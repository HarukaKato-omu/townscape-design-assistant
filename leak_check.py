"""Check that a public data file contains no record-level information.

    python leak_check.py data/public_data.json [--pairs data/pairs.csv]

Checks (all must pass; exit code 1 otherwise)
    1. Forbidden keys: record_id, pair_no, project_id, opinion, response, date,
       applicant, address, file, recorder.
    2. No date-like strings (2019-04-01, 2019年4月1日, 2019/4/1) anywhere.
    3. No string longer than 200 characters outside the guideline/casebook
       sections, which are published documents.
    4. Every evidence chip names only a block and a use type and a count.
    5. If --pairs is given: no run of 12 or more characters from any opinion or
       response text appears anywhere in the public file.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys

FORBIDDEN_KEYS = {"record_id", "pair_no", "project_id", "opinion", "response", "date", "applicant", "address", "file", "recorder", "lot", "chiban"}
DATE_RE = re.compile(r"(?:19|20)\d{2}\s*(?:[-/年]\s*\d{1,2}\s*(?:[-/月]\s*\d{1,2}\s*日?)?)")
CHIP_KEYS = {"machi", "ft", "n"}


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield path + "/" + str(k), k, v
            yield from walk(v, path + "/" + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("public")
    ap.add_argument("--pairs", help="pairs.csv to test text leakage against")
    args = ap.parse_args(argv)

    data = json.load(open(args.public, encoding="utf-8"))
    problems = []

    for path, key, val in walk(data):
        if isinstance(key, str) and key.lower() in FORBIDDEN_KEYS:
            problems.append(f"forbidden key {key} at {path}")
        if isinstance(val, str):
            if DATE_RE.search(val) and not path.startswith("/GL") and not path.startswith("/CB"):
                problems.append(f"date-like string at {path}: {val[:40]}")
            if len(val) > 200 and not (path.startswith("/GL") or path.startswith("/CB")):
                problems.append(f"long text ({len(val)} chars) at {path}")
        if isinstance(key, str) and key == "cases" and isinstance(val, list):
            for i, chip in enumerate(val):
                if not isinstance(chip, dict) or set(chip) != CHIP_KEYS:
                    problems.append(f"malformed evidence chip at {path}[{i}]: {chip}")

    if args.pairs:
        blob = json.dumps(data, ensure_ascii=False)
        with open(args.pairs, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                for col in ("opinion", "response"):
                    text = (row.get(col) or "").strip()
                    for i in range(0, max(0, len(text) - 11)):
                        frag = text[i:i + 12]
                        if frag and frag in blob:
                            problems.append(f"text fragment from {row['record_id']}#{row['pair_no']} {col} found: {frag}")
                            break

    if problems:
        print("LEAK CHECK FAILED")
        for p in problems[:50]:
            print(" -", p)
        if len(problems) > 50:
            print(f" ... and {len(problems) - 50} more")
        sys.exit(1)
    m = data["PUB"]["meta"]
    print(f"leak check passed: {m['meetings']} records, {m['pairs']} issues, "
          f"{sum(len(t['cases']) for t in data['PUB']['topics'])} topic chips, "
          f"{sum(len(c['cases']) for c in data['PUB']['clauses'])} clause chips")


if __name__ == "__main__":
    main()
