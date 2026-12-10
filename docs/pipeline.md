# Pipeline: from opinion hearing reports to the tool

## 0. Input unit

Kyoto's Urban Townscape Improvement Ordinance (Article 47(2)) requires a
developer who has held a consultation with a community townscape council to
submit an **opinion hearing report** ("Form 2", 意見聴取報告書 様式2) to the
city. The form has four parts; the table shows what the pipeline takes from
each.

| Part of Form 2 | Content | Used as |
|---|---|---|
| Addressee, applicant | mayor; applicant's name and address | not read |
| (1) Outline | site address and lot number, site area, project outline, meeting date/place/participants | `block` from the address (the block name only), `year` from the date, `use_type` and `unmanned` from the outline text |
| (2) Opinions and responses | numbered rows "意見" / "回答" | one **pair** per number = one issue |
| (3) Remarks | "意見 N … under consideration / being discussed" | pair N is coded `deferred` whatever its response text says |
| (4) Submission to the council chair | check box | not read |

A pair is the smallest unit. Form 2 records one opinion and one response per
issue, so the pipeline cannot see how an exchange developed (whether residents
pushed back, whether a deferred item was settled later). Councils that keep
verbatim minutes can observe those; they need a parser for their own minute
format that writes the same `records.csv` and `pairs.csv`.

## 1. Parse (`parse_form2.py`)

Tables are found by their labels, not by position: the outline table contains
「地名及び地番」, the pair table has cells equal to 「意見」 and 「回答」, the
remarks table mentions 「検討中」 or 「相談中」. Rows whose first cell is not an
integer are skipped, which removes the (例) example rows of the form. The
block name is the token ending in 町 in the address after removing the ward.

A **ledger** CSV (kept outside the repository) overrides anything read from
the file and groups records into projects. Its columns are listed in
`data/schema.csv`.

## 2. Code (`code_rules.py`)

Three variables are coded with regular expressions, all listed in the file.

- `is_request`: the opinion is phrased as a request (て欲しい, 下さい, お願い,
  できないか, …). Questions and comments are not requests.
- `response_type`, first match wins in this order: `counter_request`
  (the developer asks residents for their view), `deferred` (検討, 持ち帰り,
  後日, 改めて, …), `declined` (できません, 困難, ご理解をお願い, 計画どおり, …),
  `accepted` (a commitment: a sentence ending in a polite verb form such as
  …します, …設けます, …しません, or an explicit agreement), otherwise
  `answer_only` (a factual answer, typically ending in です); empty = `none`.
- `use_type` of the project, from keywords in the outline (guesthouse, hotel /
  ryokan, short-term rental, apartment, detached house, office / retail,
  welfare facility, parking / other), and `unmanned` for lodging without
  on-site staff.

On the fictitious sample the rules give 17 requests among 29 pairs and
24 accepted / 3 deferred / 1 declined / 1 answer-only responses. On real
reports, check a sample by hand: draw 100–200 pairs, have two people code
`is_request` and `response_type`, and report agreement with the rules before
publishing counts. The response counts are only published if the council
decides so (`--no-outcomes` omits them).

## 3. Map to the vocabulary (`map_topics.py`)

Each opinion is matched against the keyword list of every topic in
`data/public/topics.csv`; the topic with most hits wins. The response text is
not used, so a developer's wording cannot move an issue between topics. The
topic carries its guideline clause ids. Pairs without a keyword hit keep an
empty topic and still count in the record totals.

Shutoku's vocabulary has 59 topics in six categories (operations and
management; building; townscape; construction; neighborhood association and
community; other). 35 topics map to at least one of the 39 guideline clauses;
the others are local customs with no clause (the tool says so).

## 4. Aggregate (`build_public_data.py`)

For every topic and every clause, overall and per use type:
`n` issues, `meetings` (distinct records), `req` requests, `yes` / `hold` /
`no` (accepted / deferred / declined), and `cases`: evidence chips
`{machi: block, ft: use type, n: count}` sorted by count. Per use type:
issue and record counts, category counts and the twelve most frequent topics.
`meta` holds totals, the year range and the list of block names.

`--min-chip N` drops chips with fewer than N issues. Shutoku publishes all
chips (N = 1); a council with few records may prefer N = 2 or 3.

## 5. Leak check (`leak_check.py`)

Fails if the aggregate contains a forbidden key (record or pair identifiers,
opinion or response fields, dates, applicant, address), a date-like string
outside the guideline and casebook sections, a free-text string longer than
200 characters outside those sections, a malformed evidence chip, or — when
`pairs.csv` is given — any run of 12 characters copied from an opinion or a
response. The published Shutoku aggregate passes.

## 6. Build (`web/build_site.py`)

`web/template.html` is the full tool. The build replaces one placeholder with
the aggregate and writes `docs/index.html`. With `--gas` it also writes the
Google Apps Script layout used to embed the tool in Google Sites (the script
text is Base64-encoded because the Apps Script HTML parser rewrites inline
scripts).

## 7. What the tool does with the aggregate

- Without an API key the tool searches the aggregate (BM25 over topic names,
  keywords and clause texts) and shows the matching topics with their chips.
- With the visitor's own OpenAI or Gemini key, the tool rasterizes the
  uploaded drawings in the browser, asks the provider to read the project
  outline and to compare the drawings with the applicable clauses, and then
  renders the result. Counts and chips are attached by the browser from the
  aggregate; the provider is told not to produce numbers.
- The displayed labels are descriptive, not evaluative: *shown in the
  drawings*, *needs consideration*, *may differ from the Guidelines*, *not
  readable from the drawings*.

## 8. Adapting to another council

1. Reports: collect Form 2 files, or write a parser for your minutes.
2. Vocabulary: edit `topics.csv` (topic, category, keywords, clauses).
3. Guideline: write `guideline.json` with your clauses (`id, group, sub, text,
   applies, verify`), your document list and procedure; `casebook.json` may
   have an empty `examples` list.
4. Tool text: in `web/template.html`, replace the council name, the notice
   text, the form link and the `FOCUS` list of recurring items.
5. Run, read the leak-check output, decide on `--min-chip` and
   `--no-outcomes`, publish `index.html`.
