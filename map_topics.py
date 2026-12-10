"""Assign each pair to a controlled-vocabulary topic and to guideline clauses.

Input
    pairs.csv            from parse_form2.py (or any source with the same columns)
    data/public/topics.csv   topic, category, keywords (|-separated), clauses (|-separated)

Output
    pairs_coded.csv      pairs.csv + columns topic, category, clauses

Rule
    The opinion text is matched against every topic's keyword list. The topic
    with the most keyword hits wins; ties go to the topic listed first. Pairs
    with no hit get topic "" (they still count in the record totals). Clauses
    are inherited from the topic. The developer's response is not used, so the
    mapping cannot be influenced by how the developer answered.

Another community replaces topics.csv with its own vocabulary. The web tool
needs nothing else: topic names and clause ids are what it displays.
"""

from __future__ import annotations

import argparse
import csv


def load_topics(path):
    topics = []
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            topics.append({
                "name": row["topic"], "cat": row["category"],
                "kw": [k for k in row["keywords"].split("|") if k],
                "cl": [c for c in row["clauses"].split("|") if c],
            })
    return topics


def assign(opinion: str, topics):
    best, best_hits = None, 0
    for t in topics:
        hits = sum(1 for k in t["kw"] if k and k in opinion)
        if hits > best_hits:
            best, best_hits = t, hits
    return best


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pairs", default="data/pairs.csv")
    ap.add_argument("--topics", default="data/public/topics.csv")
    ap.add_argument("--out", default="data/pairs_coded.csv")
    args = ap.parse_args(argv)

    topics = load_topics(args.topics)
    with open(args.pairs, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    n_hit = 0
    for r in rows:
        t = assign(r["opinion"], topics)
        r["topic"] = t["name"] if t else ""
        r["category"] = t["cat"] if t else ""
        r["clauses"] = "|".join(t["cl"]) if t else ""
        n_hit += bool(t)
    fields = list(rows[0].keys()) if rows else []
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader(); w.writerows(rows)
    print(f"{n_hit}/{len(rows)} pairs assigned to a topic -> {args.out}")


if __name__ == "__main__":
    main()
