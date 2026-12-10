"""Build docs/index.html from web/template.html and a public data file.

    python web/build_site.py --data data/public/shutoku_public_data.json --out docs/index.html

The template is the complete single-file web tool with one placeholder,
``/*__PUBLIC_DATA__*/``, inside a <script> element. The placeholder is replaced
by three constant declarations (PUB, GL, CB). Nothing else is generated: all
UI text, prompts and logic live in the template and are published verbatim.

Options
    --title "..."   replace the <title> and the header name (default: keep)
    --gas DIR       also write the Google Apps Script variant (index.html,
                    data_b64.html, app_b64.html, Code.gs) into DIR
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PLACEHOLDER = "/*__PUBLIC_DATA__*/"


def data_block(data: dict) -> str:
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    return f"const PUB={j(data['PUB'])};\nconst GL={j(data['GL'])};\nconst CB={j(data['CB'])};"


def build_html(template: str, data: dict, title: str | None = None) -> str:
    if PLACEHOLDER not in template:
        raise SystemExit("placeholder not found in template")
    html = template.replace(PLACEHOLDER, data_block(data))
    if title:
        html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    return html


def b64_file(text: str, elem_id: str) -> str:
    b = base64.b64encode(text.encode("utf-8")).decode()
    lines = "\n".join(b[i:i + 100] for i in range(0, len(b), 100))
    return f'<script type="text/plain" id="{elem_id}">\n{lines}\n</script>\n'


def write_gas(html: str, data: dict, out_dir: str):
    """Split the single file into the Apps Script layout (see docs/pipeline.md)."""
    os.makedirs(out_dir, exist_ok=True)
    m = re.search(r"<script>\s*const PUB=.*?</script>\s*<script>(.*?)</script>", html, re.S)
    if not m:
        raise SystemExit("could not locate data/app scripts in built html")
    app_js = m.group(1)
    head = html[:html.find("<script>\nconst PUB=")]
    tail = html[m.end():]
    loader = (
        "<?!= include('data_b64') ?>\n<?!= include('app_b64') ?>\n<script>\n(function(){\n"
        "  function decode(id){var el=document.getElementById(id);var b64=el.textContent.replace(/\\s+/g,'');"
        "var bin=atob(b64),bytes=new Uint8Array(bin.length);for(var i=0;i<bin.length;i++)bytes[i]=bin.charCodeAt(i);"
        "return new TextDecoder('utf-8').decode(bytes);}\n"
        "  function run(id){var s=document.createElement('script');s.textContent=decode(id);document.body.appendChild(s);}\n"
        "  run('data_b64'); run('app_b64');\n})();\n</script>\n"
    )
    index = head.replace("<html lang=\"ja\">\n<head>\n", "<html lang=\"ja\">\n<head>\n<base target=\"_top\">\n", 1) + loader + tail
    title = re.search(r"<title>(.*?)</title>", html).group(1)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    with open(os.path.join(out_dir, "data_b64.html"), "w", encoding="utf-8") as f:
        f.write(b64_file(data_block(data), "data_b64"))
    with open(os.path.join(out_dir, "app_b64.html"), "w", encoding="utf-8") as f:
        f.write(b64_file(app_js, "app_b64"))
    with open(os.path.join(out_dir, "Code.gs"), "w", encoding="utf-8") as f:
        f.write(
            "/** %s - Google Apps Script web app */\n"
            "function doGet() {\n  return HtmlService.createTemplateFromFile('index').evaluate()\n"
            "    .setTitle('%s')\n    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL)\n"
            "    .addMetaTag('viewport', 'width=device-width, initial-scale=1');\n}\n"
            "function include(name) { return HtmlService.createHtmlOutputFromFile(name).getContent(); }\n" % (title, title)
        )


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--template", default=os.path.join(HERE, "template.html"))
    ap.add_argument("--data", default=os.path.join(HERE, "..", "data", "public", "shutoku_public_data.json"))
    ap.add_argument("--out", default=os.path.join(HERE, "..", "docs", "index.html"))
    ap.add_argument("--title")
    ap.add_argument("--gas")
    args = ap.parse_args(argv)

    template = open(args.template, encoding="utf-8").read()
    data = json.load(open(args.data, encoding="utf-8"))
    html = build_html(template, data, args.title)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"wrote {args.out} ({len(html):,} chars)")
    if args.gas:
        write_gas(html, data, args.gas)
        print(f"wrote Apps Script files -> {args.gas}/")


if __name__ == "__main__":
    main()
