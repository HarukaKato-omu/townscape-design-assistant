"""Smoke test: run the sample through the pipeline and check the result.

    python web/tests/test_pipeline.py
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def main():
    work = tempfile.mkdtemp(prefix="townscape_")
    py = sys.executable
    subprocess.run([py, os.path.join(ROOT, "sample", "make_sample.py")], check=True, cwd=ROOT)
    subprocess.run([py, os.path.join(ROOT, "run_all.py"), "--reports", os.path.join(ROOT, "sample", "reports"), "--work", work], check=True, cwd=ROOT)
    data = json.load(open(os.path.join(work, "public_data.json"), encoding="utf-8"))
    pub = data["PUB"]
    assert set(pub) == {"meta", "topics", "clauses", "byft"}, pub.keys()
    assert pub["meta"]["meetings"] == 6 and pub["meta"]["pairs"] == 29, pub["meta"]
    assert len(pub["topics"]) == 59 and len(pub["clauses"]) == 39
    assert all(set(c) == {"machi", "ft", "n"} for t in pub["topics"] for c in t["cases"])
    assert "簡易宿所" in pub["byft"] and pub["byft"]["簡易宿所"]["top"]
    html = open(os.path.join(work, "index.html"), encoding="utf-8").read()
    assert "const PUB=" in html and "/*__PUBLIC_DATA__*/" not in html
    # the Shutoku aggregate must also pass the leak check
    subprocess.run([py, os.path.join(ROOT, "leak_check.py"), os.path.join(ROOT, "data", "public", "shutoku_public_data.json")], check=True)
    print("ok")


if __name__ == "__main__":
    main()
