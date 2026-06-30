# Skill: Classify Input Files

## Your job
Determine what each file in input/ is, using filename, extension, AND content
together (open every file — filenames lie). The classification decides which
convert skill builds the intermediate. Misclassification is the #1 cause of bad
conversions.

The deterministic prober does the first pass for you:
`python scripts/probe.py input/` prints, per file, the kind, quick metrics,
and a recommended vision fraction + mode. Use it to seed the plan, then confirm
by opening anything ambiguous.

## Classification types

| Type | Signals | Skill |
|---|---|---|
| Slide deck | .pptx/.key, or PDF with one idea per page, sparse text, big fonts, repeated footer/template, 16:9 or 4:3 pages | convert_slides |
| Continuous document | Dense flowing paragraphs, numbered sections, A4 portrait; report, notes, paper, manual, policy, agreement, book chapter | convert_document |
| Form / structured layout | Application forms, agreements with fill-in fields, assessment/grading sheets, templates with blanks | convert_document (+ visual standard type 12) |
| Exam / problem set | Numbered questions, point values, "answer the following", answer spaces, "mock"/"exam"/"resit"/"tentamen" in name or cover | convert_exam |
| Answer key / solutions | Worked answers keyed to question numbers; "solutions"/"antwoorden"/"answer key" | convert_exam (answer-key section) |
| Formula sheet | Dominated by equations, minimal prose, often 1–3 pages | convert_formula |
| Spreadsheet / dataset | .xlsx, .xls, .csv, .tsv, .ods, .sav, .dta — tabular data | convert_data |
| Code | .py, .r, .R, .sql, .ipynb, .do, .sps, .js, .ts, .sh, .json, .yaml, etc. | convert_code |
| Plain text / Markdown | .txt, .md — already readable | copy through, normalise headings only |
| Standalone image(s) | .png/.jpg/.heic/.webp of slides, notes, whiteboards, scans | route by content: slide → convert_slides; document/handwriting → convert_document |
| Audio / video | .mp3/.m4a/.wav/.aac/.ogg/.mp4/.mov/.mkv/.webm — recordings | convert_media |
| Web/rich text | .html, .docx, .doc, .rtf, .epub, .odt | convert_document (native text extraction first — see below) |
| URL / link file | .url/.webloc, a bare URL in a .txt, a YouTube/Panopto link | fetch and route: web page → WebFetch then convert_document; media link → download then convert_media |
| Cloud link | Google Drive/Docs/Slides URL | pull via the Google Drive MCP, then route by the retrieved type |
| Archive | .zip/.rar/.7z/.tar.gz | expand to a temp dir, then classify each contained file normally |

## Hybrids and hard cases — decide like this

- **Workbook / tutorial bundle** (theory pages + exercise sets interleaved):
  treat as continuous document, but apply convert_exam rules to each exercise
  block (numbering, answer spaces, marks). One output file, both rule sets.
- **Slides printed 2-up/4-up/6-up or with note lines** ("handout mode"):
  it is a slide deck. Recover the per-slide structure; number by slide, not
  by PDF page. Transcribe any handwritten notes in the note lines.
- **Scanned PDF (no text layer)** — selectable text absent or garbled:
  do NOT trust any extracted text; read every page visually and transcribe.
  Flag in the plan: `scanned — vision transcription, slower`. (probe.py /
  extract_text.py flag these automatically as vision pages.)
- **Form vs document**: if the fill-in structure is the content (assessment
  sheet, application, agreement with signature blocks), keep every field and
  blank per visual-standard type 12 — do not prose-summarise the form.
- **Mixed-language files**: transcribe in the original language; do NOT
  translate; note the language in the plan. (Dutch documents are common.)
- **Duplicate content** (same item as .pptx and exported .pdf): convert the
  richer one (usually the .pptx with speaker notes; otherwise the PDF), skip
  the other, log the skip.
- **Corrupt / password-protected / unreadable**: try once via the native
  library (pypdf/python-docx/openpyxl, antiword for legacy .doc, xlrd for
  legacy .xls); if still unreadable, log to the final report and move on.
  Never stall the batch.
- **Native text extraction** (when vision isn't ideal): `.docx` → python-docx,
  `.doc` → antiword (or Word COM on Windows), `.pptx` → python-pptx,
  `.html/.epub` → BeautifulSoup, `.xls` → pandas+xlrd. Extract text + structure
  programmatically, then apply the matching convert skill; flag embedded images
  for the visual standard. A PDF export read with vision still beats python-pptx
  for slide layout when available.
- **The universal-input rule**: there is no "unsupported" category. Audio/video
  → convert_media. Links → fetch then route. Archives → expand then route. If a
  format truly has no path on the current machine (a missing tool), log exactly
  what is missing and what would unlock it — never silently drop a file.

## Also note per file (drives planning)
- visuals? (count roughly: none / few / dense) → vision effort needed
- formulas? → LaTeX care needed
- tables? → table preservation needed
- scanned? → page-by-page vision pass
- **vision fraction** (from probe.py / extract_text.py) → the share of the
  file that needs eyes vs. the share pulled losslessly from a text/native layer
- page/slide/sheet count → batch sizing (split files > ~80 pages across agents
  by page range, with an overlap page to avoid seam loss)

## Output format (the conversion plan)
    - rules_regs.pdf      → Continuous document | 14 pages | vision 14% (1 figure) | hybrid
    - assessment_form.xlsx→ Form/data | 1 sheet 30x6 | vision 0% | text
    - guidelines_2019.pdf → Continuous document | 22 pages | vision 0% | text
    - notes_scan.pdf      → Continuous document | SCANNED, handwriting | vision 100% | vision

Ambiguous files: pick the most likely type, note the assumption in the plan,
and proceed — do not wait for the user.
