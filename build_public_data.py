"""Aggregate coded pairs into the public data file used by the web tool.

Input
    records.csv, pairs_coded.csv        (never published)
    data/public/topics.csv              controlled vocabulary
    data/public/guideline.json          guideline clauses, documents, process (GL)
    data/public/casebook.json           realized measures (CB)

Output
    public_data.json   {"PUB": ..., "GL": ..., "CB": ...}

PUB is an aggregate only. For every topic and every guideline clause it holds
counts of issues, records, requests and response types, broken down by use
type, plus "evidence chips": (block, use type, count) triples. No record id,
pair number, date, opinion or response text is written. ``leak_check.py``
verifies this after the build.

Options
    --min-chip N     drop evidence chips with fewer than N issues (default 1,
                     i.e. keep all, as in the Shutoku deployment)
    --no-outcomes    omit request/accepted/deferred/declined counts (the web
                     tool does not display them; include them only if your
                     council has decided they may be public)
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict

from code_rules import LODGING_TYPES

TOP_N = 12


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _bucket():
    return {"n": 0, "recs": set(), "req": 0, "yes": 0, "hold": 0, "no": 0, "cases": Counter()}


def _add(b, rec, pair):
    b["n"] += 1
    b["recs"].add(rec["record_id"])
    if pair["is_request"] == "1":
        b["req"] += 1
        rt = pair["response_type"]
        if rt == "accepted":
            b["yes"] += 1
        elif rt == "deferred":
            b["hold"] += 1
        elif rt == "declined":
            b["no"] += 1
    b["cases"][(rec["block"], rec["use_type"])] += 1


def _close(b, min_chip, outcomes):
    out = {"n": b["n"], "meetings": len(b["recs"])}
    if outcomes:
        out.update({"req": b["req"], "yes": b["yes"], "hold": b["hold"], "no": b["no"]})
    chips = [{"machi": m, "ft": ft, "n": n} for (m, ft), n in b["cases"].most_common() if n >= min_chip and m and ft]
    out["cases"] = chips
    return out


def build(records, pairs, topics, gl, cb, min_chip=1, outcomes=True):
    recs = {r["record_id"]: r for r in records}
    topic_meta = {t["topic"]: t for t in topics}

    t_all, t_ft = defaultdict(_bucket), defaultdict(lambda: defaultdict(_bucket))
    c_all, c_ft = defaultdict(_bucket), defaultdict(lambda: defaultdict(_bucket))
    ft_recs, ft_n, ft_tc, ft_top = defaultdict(set), Counter(), defaultdict(Counter), defaultdict(Counter)
    unmanned = Counter()

    for p in pairs:
        rec = recs.get(p["record_id"])
        if rec is None:
            continue
        ft = rec["use_type"]
        ft_recs[ft].add(rec["record_id"]); ft_n[ft] += 1
        t = p.get("topic", "")
        if t:
            _add(t_all[t], rec, p); _add(t_ft[t][ft], rec, p)
            ft_tc[ft][p.get("category", "")] += 1
            ft_top[ft][t] += 1
            if rec.get("unmanned") == "1" and ft in LODGING_TYPES:
                unmanned[t] += 1
        for cid in [c for c in p.get("clauses", "").split("|") if c]:
            _add(c_all[cid], rec, p); _add(c_ft[cid][ft], rec, p)

    pub_topics = []
    for row in topics:
        name = row["topic"]
        b = _close(t_all[name], min_chip, outcomes) if name in t_all else {"n": 0, "meetings": 0, "cases": []}
        entry = {"name": name, "cat": row["category"], "kw": [k for k in row["keywords"].split("|") if k],
                 "cl": [c for c in row["clauses"].split("|") if c]}
        entry.update(b)
        entry["byft"] = {ft: _close(bb, min_chip, outcomes) for ft, bb in t_ft[name].items()} if name in t_ft else {}
        entry["unmanned"] = unmanned.get(name, 0)
        pub_topics.append(entry)

    pub_clauses = []
    for c in gl["clauses"]:
        entry = {k: c[k] for k in ("id", "group", "sub", "text", "applies", "verify") if k in c}
        b = _close(c_all[c["id"]], min_chip, outcomes) if c["id"] in c_all else {"n": 0, "meetings": 0, "cases": []}
        entry.update(b)
        entry["byft"] = {ft: _close(bb, min_chip, outcomes) for ft, bb in c_ft[c["id"]].items()} if c["id"] in c_ft else {}
        pub_clauses.append(entry)

    byft = {}
    for ft in sorted(ft_n):
        if not ft:
            continue
        byft[ft] = {"n": ft_n[ft], "meetings": len(ft_recs[ft]), "tc": dict(ft_tc[ft]),
                    "top": [[n, k] for n, k in ft_top[ft].most_common(TOP_N)]}

    years = sorted({r["year"] for r in records if r.get("year")})
    meta = {"pairs": len(pairs), "meetings": len(records), "projects": len({r["project_id"] for r in records}),
            "years": [years[0], years[-1]] if years else ["", ""],
            "towns": sorted({r["block"] for r in records if r.get("block")})}
    return {"PUB": {"meta": meta, "topics": pub_topics, "clauses": pub_clauses, "byft": byft}, "GL": gl, "CB": cb}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--records", default="data/records.csv")
    ap.add_argument("--pairs", default="data/pairs_coded.csv")
    ap.add_argument("--topics", default="data/public/topics.csv")
    ap.add_argument("--guideline", default="data/public/guideline.json")
    ap.add_argument("--casebook", default="data/public/casebook.json")
    ap.add_argument("--out", default="data/public_data.json")
    ap.add_argument("--min-chip", type=int, default=1)
    ap.add_argument("--no-outcomes", action="store_true")
    args = ap.parse_args(argv)

    data = build(read_csv(args.records), read_csv(args.pairs), read_csv(args.topics),
                 json.load(open(args.guideline, encoding="utf-8")), json.load(open(args.casebook, encoding="utf-8")),
                 min_chip=args.min_chip, outcomes=not args.no_outcomes)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    m = data["PUB"]["meta"]
    print(f"{m['meetings']} records, {m['projects']} projects, {m['pairs']} issues, {len(m['towns'])} blocks -> {args.out}")


if __name__ == "__main__":
    main()
