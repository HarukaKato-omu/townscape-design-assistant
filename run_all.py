"""Run the whole pipeline on a folder of Form 2 reports.

    python run_all.py --reports sample/reports --work output/sample --site output/sample/index.html

Steps: parse_form2 -> map_topics -> build_public_data -> leak_check -> build_site.
The work folder receives records.csv, pairs.csv and pairs_coded.csv, which
contain opinion/response text and must stay private. Only public_data.json and
the built index.html are meant to leave the machine.
"""

from __future__ import annotations

import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    print("$", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--reports", required=True, help="folder with Form 2 .docx files")
    ap.add_argument("--work", default="output", help="working folder (private)")
    ap.add_argument("--ledger", help="optional ledger CSV")
    ap.add_argument("--topics", default=os.path.join(HERE, "data", "public", "topics.csv"))
    ap.add_argument("--guideline", default=os.path.join(HERE, "data", "public", "guideline.json"))
    ap.add_argument("--casebook", default=os.path.join(HERE, "data", "public", "casebook.json"))
    ap.add_argument("--site", help="where to write the built index.html (default: <work>/index.html)")
    ap.add_argument("--min-chip", type=int, default=1)
    ap.add_argument("--no-outcomes", action="store_true")
    args = ap.parse_args(argv)

    files = sorted(glob.glob(os.path.join(args.reports, "*.docx")))
    if not files:
        sys.exit(f"no .docx files in {args.reports}")
    os.makedirs(args.work, exist_ok=True)
    py = sys.executable
    cmd = [py, os.path.join(HERE, "parse_form2.py"), "--out", args.work] + (["--ledger", args.ledger] if args.ledger else []) + files
    run(cmd)
    run([py, os.path.join(HERE, "map_topics.py"), "--pairs", os.path.join(args.work, "pairs.csv"), "--topics", args.topics,
         "--out", os.path.join(args.work, "pairs_coded.csv")])
    public = os.path.join(args.work, "public_data.json")
    cmd = [py, os.path.join(HERE, "build_public_data.py"), "--records", os.path.join(args.work, "records.csv"),
           "--pairs", os.path.join(args.work, "pairs_coded.csv"), "--topics", args.topics, "--guideline", args.guideline,
           "--casebook", args.casebook, "--out", public, "--min-chip", str(args.min_chip)]
    if args.no_outcomes:
        cmd.append("--no-outcomes")
    run(cmd)
    run([py, os.path.join(HERE, "leak_check.py"), public, "--pairs", os.path.join(args.work, "pairs.csv")])
    run([py, os.path.join(HERE, "web", "build_site.py"), "--data", public, "--out", args.site or os.path.join(args.work, "index.html")])
    print("done")


if __name__ == "__main__":
    main()
