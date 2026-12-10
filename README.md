# Townscape Design Assistant: from opinion hearing reports to a browser-based tool for developers

This repository contains the pipeline and the published web tool behind the
**Shutoku Townscape Design Assistant** (修徳 景観づくりアシスタントAI), a
tool that helps developers and designers prepare for a townscape consultation
meeting in the Shutoku school district (gakku), Shimogyo Ward, Kyoto. The tool
is published by the Shutoku Machizukuri Committee at

https://www.syutoku-machi.com/townscape-ai-for-precheck

and is also served from this repository's `docs/` folder:

https://harukakato-omu.github.io/townscape-design-assistant/

The tool reads a developer's drawings in the browser and returns, as reference
information for design, (1) the documents expected at the consultation,
(2) how the plan relates to the Shutoku Machizukuri Guidelines (2021),
(3) the recurring townscape items and the issues likely to be raised, based on
aggregated records of past consultations, and (4) measures realized in past
projects from the Shutoku Townscape Casebook (2023). It does not judge, approve
or reject anything; the consultation itself remains a meeting between people.

The pipeline turns **opinion hearing reports (Form 2)** — the report a
developer submits to the City of Kyoto under Article 47(2) of the Urban
Townscape Improvement Ordinance after a consultation — into an aggregate
dataset, and builds the tool from that aggregate. Every community townscape
council in Kyoto receives the same form, so another council can run the same
pipeline on its own reports. A fictitious sample is included so the whole
pipeline can be run without any real report.

## Repository structure

```
.
├── README.md
├── LICENSE                     MIT (code)
├── LICENSE-DATA.md             terms for the Shutoku texts and aggregates
├── CITATION.cff
├── parse_form2.py              Form 2 (.docx) -> records.csv, pairs.csv
├── code_rules.py               rules: request form, response type, use type
├── map_topics.py               pairs -> controlled-vocabulary topic + clauses
├── build_public_data.py        aggregate -> public_data.json (PUB/GL/CB)
├── leak_check.py               verifies the aggregate holds no record-level text
├── run_all.py                  runs the five steps on a folder of reports
├── data/
│   ├── schema.csv              every variable of every file, and whether it is published
│   └── public/                 what the published tool contains (see "What data is inside")
│       ├── shutoku_public_data.json   the aggregate served by the tool (PUB + GL + CB)
│       ├── topics.csv, clauses.csv, casebook.csv, evidence_chips.csv, meta.json
│       ├── guideline.json      GL: structured Shutoku Machizukuri Guidelines (2021)
│       └── casebook.json       CB: Shutoku Townscape Casebook (2023), 14 measures
├── sample/
│   ├── make_sample.py          writes six fictitious Form 2 reports (invented blocks, projects and texts)
│   ├── reports/                the fictitious .docx reports
│   └── expected_*.{csv,json}   outputs the pipeline produces from them
├── web/
│   ├── template.html           the complete tool with a data placeholder
│   ├── build_site.py           template + public_data.json -> docs/index.html (and an Apps Script variant)
│   ├── tests/test_pipeline.py
│   └── requirements.txt
└── docs/
    ├── index.html              the published tool (GitHub Pages)
    ├── pipeline.md             step-by-step description, Form 2 mapping, how to adapt
    ├── governance.md           what the council decided to publish, and why
    └── glossary.md             Japanese–English terms
```

Running the pipeline creates a working folder (default `output/`) with
`records.csv`, `pairs.csv`, `pairs_coded.csv`, `public_data.json` and
`index.html`. The three CSV files contain the opinion and response texts and
are not tracked (`.gitignore`).

## What data is inside

The repository publishes **aggregates and published documents only**. No
meeting minutes, no opinion hearing report, no opinion or response text, no
project name, no developer name, no date and no record identifier is included,
in the current files or in the history.

| Included | File | Content |
|---|---|---|
| Aggregate used by the tool | `data/public/shutoku_public_data.json` | 71 records, 66 projects, 1,184 issues (2009–2026), counted by topic × guideline clause × use type. For each topic and each clause: number of issues and records, number of requests and how they were answered (accepted / deferred / declined), and *evidence chips*: (block, use type, count) triples such as 「玉屋町・簡易宿所 ×3」. Per use type: category counts and the 12 most frequent topics. 21 block names. |
| Controlled vocabulary | `data/public/topics.csv` | 59 topics in 6 categories, with the keywords used to assign them and the guideline clauses they map to. |
| Guideline | `data/public/guideline.json`, `clauses.csv` | The 39 clauses of the Shutoku Machizukuri Guidelines (2021), which use types each applies to, which drawing shows compliance, the ten documents expected at a consultation, the procedure and the vision statements. |
| Casebook | `data/public/casebook.json`, `casebook.csv` | 14 realized measures in 5 categories from the Shutoku Townscape Casebook (2023), each with block · use and clause ids. |
| Evidence chips (flat) | `data/public/evidence_chips.csv` | 804 topic chips and 653 clause chips, each a block, a use type and a count. |
| Web tool | `docs/index.html`, `web/template.html` | The full tool: UI text, prompts sent to the AI provider, the fixed list of recurring townscape items, and the logic that attaches counts locally (the AI never produces numbers). |

The counts of requests and response types (`req`, `yes`, `hold`, `no`) are in
the aggregate but are **not displayed** by the tool, by decision of the
committee. `build_public_data.py --no-outcomes` omits them for councils that
prefer not to publish them at all.

`data/schema.csv` lists every variable of every file and says whether it is
published.

## Data availability

The opinion hearing reports and the verbatim minutes of the Shutoku
consultations are held by the Shutoku Machizukuri Committee and are not
redistributed. The published aggregate (`data/public/shutoku_public_data.json`)
was built in September 2026 from the committee's verbatim minutes with an
earlier internal version of this pipeline; the minutes have the same
opinion/response structure as Form 2 but also record the exchange within each
issue. The scripts in this repository reproduce the same output format from
Form 2 reports, as the sample demonstrates. The step from the Shutoku minutes
to `records.csv` / `pairs.csv` is not in the repository.

A council that holds Form 2 reports can run the pipeline unchanged. A council
that holds verbatim minutes needs a parser for its own minute format that
writes the same `records.csv` and `pairs.csv` (see `data/schema.csv`).

## Requirements

- Python ≥ 3.10 and `python-docx` (only for `parse_form2.py` and the sample generator). Everything else is standard library.
- The web tool needs only a browser. It loads `pdf.js` from a CDN to rasterize PDFs in the browser, and calls the OpenAI or Google Gemini API with the visitor's own key.

```
pip install -r web/requirements.txt
```

## How to run

1. Try the fictitious sample end to end:

   ```
   python sample/make_sample.py
   python run_all.py --reports sample/reports --work output/sample
   ```

   This parses six reports, codes 29 pairs, assigns topics, builds
   `output/sample/public_data.json`, runs the leak check and writes
   `output/sample/index.html`, a working copy of the tool fed with the sample.
   Compare with `sample/expected_*.*`.

2. Run on your own reports:

   ```
   python run_all.py --reports path/to/form2/*.docx --work output/mine --ledger ledger.csv
   ```

   The optional ledger (columns `file, record_id, project_id, meeting_type,
   year, block, use_type, unmanned, recorder`) corrects what the parser reads
   from the reports and groups several reports into one project. Keep the
   ledger and the working folder outside the repository.

3. Rebuild the published Shutoku tool from the committed aggregate:

   ```
   python web/build_site.py --data data/public/shutoku_public_data.json --out docs/index.html
   ```

   Add `--gas path/` to also write the Google Apps Script variant
   (`index.html`, `data_b64.html`, `app_b64.html`, `Code.gs`) used for
   embedding in Google Sites.

Each step can also be run on its own; every script prints its usage with `-h`.

## Pipeline ↔ tool mapping

| Step | Script | Input | Output | Decided by |
|---|---|---|---|---|
| 1 | `parse_form2.py` | Form 2 `.docx` | `records.csv`, `pairs.csv` | rules (table layout of Form 2) |
| 2 | `code_rules.py` | opinion, response text | `is_request`, `response_type`, `use_type` | dictionary rules, fully listed in the file |
| 3 | `map_topics.py` | opinion text, `topics.csv` | `topic`, `category`, `clauses` | keyword rules; the vocabulary is the council's |
| 4 | `build_public_data.py` | coded pairs, `guideline.json`, `casebook.json` | `public_data.json` | counting only |
| 5 | `leak_check.py` | `public_data.json`, `pairs.csv` | pass / fail | fixed checks |
| 6 | `web/build_site.py` | `template.html`, `public_data.json` | `docs/index.html` | none |

What the tool shows and where it comes from:

| Section of the tool | Source |
|---|---|
| Project outline read from the drawings | the visitor's AI provider (vision call 1) |
| 1. Documents expected at the consultation | `GL.docs` |
| 2. Relation to the Guidelines (shown in the drawings / needs consideration / may differ from the Guidelines / not readable) | the visitor's AI provider (call 2), restricted to `GL.clauses` applicable to the use type |
| 3. Recurring townscape items | a fixed list in `template.html` (`FOCUS`) |
| 4. Issues likely to arise, with evidence chips | `PUB.topics`, `PUB.byft` for the use type |
| 5. Measures realized in past projects | `CB.examples` |
| Search without an API key | BM25 over `PUB.topics` keywords and clause texts, in the browser |

## Web tool

- The tool is a single HTML file. It keeps no server: the drawings a visitor
  uploads go from the visitor's browser to the AI provider the visitor chose
  (OpenAI or Google), with the visitor's own API key, and nowhere else. The
  committee receives nothing.
- Numbers shown next to issues and clauses are attached locally from
  `PUB`; the AI provider is instructed not to produce numbers and the prompts
  are published in `template.html`.
- The displayed verdict labels are deliberately descriptive — *shown in the
  drawings*, *needs consideration*, *may differ from the Guidelines*, *not
  readable from the drawings* — and the tool states that none of them means
  approval by the council.
- The UI and the data are in Japanese. An English UI is a planned extension
  (`web/i18n/`); the glossary in `docs/glossary.md` fixes the terms.
- Transient provider errors (503/429) are retried automatically; truncated
  JSON from the provider is repaired where possible and flagged.

## Adapting the pipeline to another council

1. Collect the Form 2 reports (or write a parser for your minutes that outputs the same two CSV files).
2. Replace `data/public/topics.csv` with your vocabulary, or start from Shutoku's and add terms.
3. Replace `data/public/guideline.json` with your guideline, keeping the clause fields (`id, group, sub, text, applies, verify`), and `casebook.json` with your realized measures (or an empty `examples` list).
4. Edit the region-specific text in `web/template.html` (council name, notice, form link, the `FOCUS` list of recurring items).
5. Run `run_all.py`, read the leak-check result, and publish `index.html` (GitHub Pages, or Google Sites via the Apps Script variant).

`docs/pipeline.md` describes each step in more detail and `docs/governance.md`
records what the Shutoku committee decided to publish and why.

## Reproducibility notes

- The pipeline is deterministic: no random numbers, no language model. The
  language model is used only inside the web tool, by the visitor, on the
  visitor's own drawings.
- `code_rules.py` holds every regular expression. Rules are for Japanese
  text; a rule set for English reports is a planned extension.
- The Shutoku aggregate was produced from verbatim minutes with an earlier
  internal pipeline (v1, 2026-09); its topics, clauses and chip format are the
  same as what `build_public_data.py` produces, and `leak_check.py` passes on
  it. If the committee rebuilds the aggregate from Form 2 reports or from its
  revised minute corpus, the counts in the header of the tool will change.

## Citation

If you use this code or the approach, please cite this repository (metadata
in `CITATION.cff`). A paper on the consultation records is in preparation.

## License

Code: MIT — see `LICENSE`. The Shutoku Machizukuri Guidelines, the Shutoku
Townscape Casebook, their structured forms in `data/public/` and the Shutoku
aggregate are © Shutoku Machizukuri Committee and are published here for
transparency; reuse of those texts and data requires the committee's
permission — see `LICENSE-DATA.md`.

## Contact

Haruka Kato, Associate Professor, Osaka Metropolitan University (secretariat of the Shutoku Machizukuri Committee).
