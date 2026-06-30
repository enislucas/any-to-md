# Skill: Convert Continuous Document / Form to Markdown (IR)

## Use for
Reports, papers, notes, manuals, policies, agreements, handouts, book chapters,
workbooks, application/assessment forms, .docx/.doc/.html/.rtf/.epub exports,
scanned documents — anything with flowing prose or fill-in structure.

## Before you start
Read transcribe_visuals.md — all figures/tables-as-images/form-fields follow it.
Use the vision split from the triage: take clean text pages from the text/native
layer, read flagged pages with vision, stitch in page order.

## Native extraction (when vision isn't ideal)
- `.docx` → python-docx; `.doc` → antiword (`antiword file.doc`) or Word COM;
  `.html/.epub` → BeautifulSoup; `.rtf` → strip control words or pandoc.
  Extract text + structure programmatically, then apply these rules; flag
  embedded images for the visual standard.

## Rules

1. STRUCTURE
   Preserve the original section hierarchy exactly:
   main title → #, sections → ##, subsections → ###, sub-subsections → ####.
   Keep original numbering inside the heading text ("## 3.2 Estimation").

2. FAITHFULNESS
   Reproduce all text exactly. No paraphrasing, no condensing, no translation.

3. VISUALS — apply the visual standard to every figure, chart, diagram,
   table-as-image, and (for forms) every field/blank per type 12.

4. FORMULAS — LaTeX, inline `$...$` and block `$$...$$`, exact notation.
   Numbered equations keep their numbers: `$$ ... \tag{3.4} $$`.

5. TABLES — Markdown tables; aligned code block if too complex.

6. LISTS — preserve nesting and numbering exactly.

7. DOCUMENT-LEVEL EDGE CASES
   - **Multi-column layout:** read in correct column order (down column 1,
     then column 2) — never interleave lines across columns.
   - **Footnotes/endnotes:** Markdown footnotes `[^n]` with the note text
     at the section end. Never drop them.
   - **Sidebars / boxed inserts / margin notes:** transcribe where they occur
     as `> **Box: <title>**` blockquotes.
   - **Headers/footers repeating per page:** transcribe once, note the
     repetition, then omit.
   - **Table of contents pages:** transcribe as a plain list (it documents
     intended structure).
   - **Bibliography / reference lists:** transcribe in full.
   - **Scanned pages / handwriting:** vision-transcribe per the visual
     standard (type 1/9); mark `[illegible]` honestly, never invent.
   - **Hyperlinks:** keep as `[text](url)`.
   - **Tracked changes / comments (.docx):** transcribe final text; meaningful
     comments as `> **Comment (author):** ...`.
   - **Forms & agreements:** keep every field label, blank, checkbox,
     signature/date line, and grading grid (visual-standard type 12). The blank
     structure IS the content — do not collapse it into prose.
   - **Policies / regulations / contracts:** clause and article numbering,
     defined terms, dates, party names, obligations — transcribe with zero loss;
     these are legally precise.

8. NO ADDITIONS OR OMISSIONS
   Footnotes, page numbers where they anchor cross-references, references,
   copyright lines — all included.

9. SELF-CHECK before saving: section count matches the original; no heading
   has lost its body; footnote markers all resolve; every form field present.
   Report section/figure counts on completion.
