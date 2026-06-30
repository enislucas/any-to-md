# Workflow Examples

Real cases showing classification, the vision triage, conversion, organising by
category, and the optional render. The workflow is fully autonomous — no question
is ever put to the user.

---

## Example 1 — Mixed bundle → Markdown (the normal run)

**Input folder:**

    input/
    ├── Rules and Regulations.pdf            (digital text, 1 figure)
    ├── Guidelines_2019.pdf                  (digital text, no figures)
    ├── Application.pdf                      (a form with fields)
    ├── Assessment form.xlsx                 (a grading-rubric sheet)
    ├── dates 25-30.xls                      (legacy spreadsheet)
    └── InformationSheet.doc                 (legacy Word)

**Step 0 plan (printed, then executed immediately):**

    - Rules and Regulations.pdf  → Document | 14 pages | vision 7% (p.4 chart) | hybrid
    - Guidelines_2019.pdf        → Document | 22 pages | vision 0%             | text
    - Application.pdf            → Form     | 3 pages  | vision 100% (scanned) | vision
    - Assessment form.xlsx       → Form/data| 1 sheet  | vision 0%             | text
    - dates 25-30.xls            → Data     | 1 sheet  | vision 0%             | text
    - InformationSheet.doc       → Document | antiword | vision 0%             | text

Every file was *looked at* to earn its vision fraction — that is the always-on
triage, not an assumption from the extension.

**Output — two folders:**
- `output/converted/` — one `.md` per file, original name without the ordering
  number (`Rules and Regulations.md`, `Application.md`, …).
- `output/organized/` — the same content grouped by category + `_manifest.md`,
  e.g. `01_rules_and_regulations.md`, `03_forms_and_templates.md`,
  `04_assessment.md`, `06_schedule_and_dates.md`.

---

## Example 2 — The optional plus: also render to docx/pdf

User says "also give me docx" (`render_to: docx`). The same Markdown
(converted/ + organized/) is produced first; then a bonus render pass runs on
each `.md`, adding a third folder `output/rendered/`:

    python scripts/render.py --in output/converted/Rules…md --to docx
    → output/rendered/Rules….docx   (pandoc; headings, tables, the p.4 figure)

`render_to: pdf` instead uses pandoc + xelatex. A form-heavy file renders with its
field grid intact because the Markdown kept every field (visual standard type 12).
The Markdown in `output/converted/` is still the product; `output/rendered/` is
the extra.

---

## Example 3 — Per-file render overrides

    input/
    ├── dataset_2400rows.xlsx     ← big dataset
    ├── slide_deck.pptx           ← slides
    ├── scan_notes.pdf            ← phone photos of handwriting
    └── reference.docx            ← a report

    defaults.md:
      render_to: none                              # default: stop at Markdown
      overrides:
        "dataset_2400rows.xlsx": { render_to: csv }  # also emit full data as csv
        "slide_deck.pptx":       { render_to: pdf }  # also emit a shareable pdf

Plan decisions (made silently, logged in the manifest):
- every file → Markdown in `output/converted/` (the product).
- dataset_2400rows.xlsx → Markdown schema + sample; PLUS the bonus data-faithful
  render to `output/rendered/dataset_2400rows.csv` (full data, exact types).
- slide_deck.pptx → Markdown via convert_slides (vision on every chart); PLUS a
  bonus render to `output/rendered/slide_deck.pdf`.
- scan_notes.pdf → 100% vision; handwriting rules (type 9); `[unclear: …?]`.
- reference.docx → native text (python-docx) + vision for embedded figures.

---

## Example 4 — Vision transcription (what "good" looks like)

A page shows a scatterplot with a fitted line. The IR block:

    > **[VISUAL 7 — scatterplot]** Job satisfaction vs. salary, fitted line
    > **Axes:** x = Salary (€1000s, 20–80), y = Job satisfaction (1–10)
    > **Series:** 1 point cloud (n ≈ 40), 1 fitted OLS line
    > **Data:** positive linear trend; line ŷ = 2.1 + 0.08x printed top-left;
    > R² = .36; one outlier at (~75, ~3) circled in red
    > **Annotations:** red circle labelled "CEO paradox?"
    > **Takeaway:** salary predicts satisfaction moderately; the circled outlier
    > distorts the fit and is discussed next.

A page-corner logo: `*[Decorative: university logo — skipped]*` — the only kind
of visual ever skipped.

---

## Key prompt patterns (for conversion agents)

- Faithfulness: exact wording, exact notation, no summarising, no additions.
- Every visual: the standard block from skills/transcribe_visuals.md, Takeaway
  line mandatory.
- Vision split: read exactly the flagged pages with vision; take the rest from
  the supplied textlayer `.md`.
- Formulas: LaTeX always — inline $\mu = \frac{1}{n}\sum x_i$,
  block $$\sigma^2 = \frac{1}{n}\sum(x_i - \mu)^2$$
- Self-check: report slide/question/section/sheet counts vs the source.
