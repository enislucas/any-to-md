# Skill: Organize Converted Files by Category

After every file is converted to Markdown in `output/converted/`, the standard
final step groups them by category into `output/organized/` — so the output is
exactly two folders:

    output/
    ├── converted/   every file converted, one .md each, original name (no ordering number)
    └── organized/   the same content grouped by category (+ _manifest.md)

This mirrors how the original pipeline worked: individual conversions, then a
grouped-by-topic view on top.

## Rules that always apply
- NO CONTENT LOSS. Every source reproduced in full. No summarising.
- HEADING SHIFT. When nesting, source headings shift down one level (## becomes
  ### under the group's ## section). `scripts/organize.py` does this mechanically.
- CLEAR BOUNDARIES. Between sources insert `---` and `<!-- Source: filename.md -->`.
- NO EDITORIALISING. No added commentary, transitions, or summaries.
- PRESERVE EVERYTHING. Visual blocks, tables, formulas, metadata headers —
  pass through unchanged.
- Use `scripts/organize.py` for the mechanical join — do not retype content
  through the model. Only the categorisation decision needs model attention.

## How to categorise
Group the converted files by topic/theme/function overlap; name each group file
with a numeric prefix in a sensible order: `01_<category>.md`, `02_<category>.md`,
… Pick categories from what the documents actually are (e.g. rules & regulations,
guidelines & information, forms & templates, assessment, internship, schedule).
Keep related items together; a natural standalone set (e.g. exams + answer keys,
or all the forms) becomes its own group.

Write the grouping as JSON and run it:

    {"groups":[
      {"file":"01_rules.md","title":"Rules & Regulations",
       "sources":[{"src":"policy.md","title":"AI Policy"},
                  {"src":"regulations.md","title":"Regulations"}]},
      ...]}

    python scripts/organize.py --groups groups.json \
        --in-dir output/converted --out-dir output/organized

(No `--groups` → one combined `output/organized/all.md` in name order — use when
there is no useful split.)

## Structure of each organized file
    # [Category name]

    ## [Source file 1 title]
    [full content, headings shifted down one level]

    ---
    <!-- Source: source1.md -->

    ## [Source file 2 title]
    [full content]

## The manifest (always written by organize.py, last step)
`output/organized/_manifest.md` — the index of what grouped into what:

    # Manifest
    | file | sources |
    |---|---|
    | 01_rules_and_regulations.md | policy.md, regulations.md |
    | 04_assessment.md | supervisor.md, co-reader.md |
