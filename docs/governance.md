# Governance: what the Shutoku committee publishes, and why

This file records the decisions behind the published tool so that another
council can make its own decisions consciously.

## What is published

- Aggregates by topic × guideline clause × use type, with evidence chips at the
  level of **block name × use type** (e.g. 「玉屋町・簡易宿所 ×3」).
- The Shutoku Machizukuri Guidelines (2021) in structured form, the ten
  documents expected at a consultation, the procedure, the vision statements.
- The Shutoku Townscape Casebook (2023): fourteen realized measures, each
  with block · use and clause ids.
- The complete tool, including the prompts sent to the AI provider and the
  fixed list of recurring townscape items. The prompts are in effect the
  council's message to developers; publishing them is what allows anyone to
  check that the tool does not favor or disfavor a type of project.

## What is not published

- Minutes, opinion hearing reports, opinion and response texts, quotations.
- Project names, developer names, dates, record identifiers, lot numbers.
- The internal versions of the tool that were used by the council with
  verbatim minutes. The public repository was initialized from the public
  version only; no earlier commit contains record-level text.

## Decisions taken by the committee (2026)

1. Minutes cannot be published; **block name and use type can** (committee
   decision, September 2026). This sets the resolution of the evidence chips.
2. Acceptance rates and request counts per topic are **not displayed** in the
   tool (October 2026), because a percentage reads as a norm. They remain in
   the aggregate for transparency; a council may omit them (`--no-outcomes`).
3. The tool is **reference for design, not a check**: its name, headings and
   labels avoid 合格 / 適合 / 判定. The verdict labels are *shown in the
   drawings / needs consideration / may differ from the Guidelines / not
   readable from the drawings*, and the tool states that none of them means
   approval (November 2026).
4. Uploaded drawings are **never sent to the committee**: the tool has no
   server and calls the AI provider from the visitor's browser with the
   visitor's own key. The notice says so in red.
5. The tool was reviewed at the committee's regular meeting before being
   linked from the committee's website.

## Position of the author

The author of the pipeline is a researcher at Osaka Metropolitan University,
has lived in the district as a tenant since 2014 and serves, unpaid, as the
secretariat of the Shutoku Machizukuri Committee. The author therefore wrote
most of the minutes on which the aggregate is based. This is stated here
because it bears on how the vocabulary and the recurring-items list were
chosen; both were confirmed by the committee.

## For other councils and for the city

- A council owns its records and decides what to aggregate and at what
  resolution. The pipeline's `--min-chip` and `--no-outcomes` options exist
  for that decision.
- The city administration can usefully provide the structured guideline
  (`guideline.json`), a common ledger format, hosting, and the standard text
  explaining API keys to developers. The recurring-items list and the
  vocabulary should stay with the council: they are the council's judgment,
  not the city's.
- Merging aggregates from several councils is not recommended: record
  practices differ, and a count that mixes them has no clear meaning.
