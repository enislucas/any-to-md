# Skill: Convert Spreadsheet / Dataset to Markdown (IR)

## Use for
.xlsx, .xls, .csv, .tsv, .ods, and statistics-package data files (.sav, .dta).

## How to read
Use Python — binary formats are not reliably readable by eye:
- `.xlsx` → openpyxl (`data_only=True` to get computed values, plus a second
  pass without it to capture formulas); `.xls` → pandas + xlrd;
- `.csv/.tsv` → pandas; `.sav` → pyreadstat if available; `.ods` → pandas.
Read ALL sheets.

## When the user also wants the data in a data format (optional plus)
Markdown is always produced. If the user also asked for csv / xlsx / json
(`render_to`) and the source is a dataset, prefer a **direct native route**
(openpyxl/pandas read → write the file) over rendering from the Markdown —
round-tripping a big table through Markdown loses types and precision. The
Markdown `.md` (schema + descriptives + sample) is still the documented
deliverable. See render_target.md → "data-faithful route".

## Rules

1. ONE SECTION PER SHEET — `## Sheet: <name>` for each tab, in workbook order.

2. SIZE-AWARE REPRODUCTION
   - ≤ 100 data rows: reproduce the full table as Markdown.
   - 101–1000 rows: write the schema block (below), descriptive statistics,
     and the first 20 rows as a sample, then link the original (preserved in
     `input/`) for the full data, so nothing is lost.
   - > 1000 rows: schema block + descriptive statistics + 10 sample rows +
     a link to the original in `input/`.
   The original file in `input/` is the full-data backup — link to it rather
   than copying the file into output/ (output stays as just converted/ +
   organized/). If the user asked to also export the data (`render_to: csv/
   xlsx`), produce that full export in `output/rendered/` (data-faithful route).
   Exception: if the dataset is referenced by an exam or exercise
   ("use the data in column B"), reproduce every referenced value in full
   regardless of size.

3. SCHEMA BLOCK (for any sheet not reproduced in full)
       **Variables:** name | type (numeric/string/date) | apparent role
       (ID, predictor, outcome, grouping) | range or levels | missing count
       **N rows:** …
       **Descriptives (numeric):** mean, SD, min, max per column
       **Levels (categorical):** value labels and counts

4. EMPTY CELLS — keep empty; never fill or infer.

5. FORMULA CELLS — show computed values; add `*(formula-driven column:
   =B2*C2)*` with the formula when it reveals how a worked example computes.

6. NON-DATA SHEET CONTENT — charts embedded in sheets follow
   transcribe_visuals.md; text boxes and notes are transcribed; pivot tables
   reproduced as tables with a note of their source range. Assessment/grading
   sheets that are really forms: keep the full rubric grid and every field
   (visual-standard type 12), not just the numeric cells.

7. SPSS .sav SPECIFICS — variable labels and value labels are content (they
   appear in analysis output): list them all in the schema block.

8. SELF-CHECK — sheet count and, for fully-reproduced sheets, row×col counts
   match the source; report them on completion.
