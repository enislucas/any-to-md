# Skill: Render the Markdown to Another Format (the optional "plus")

The workflow's product is **Markdown**. This skill is the OPTIONAL extra step:
when the user also wants the result in another format ("also give me a PDF",
"export as docx" → `render_to` in defaults.md), render the Markdown into it
faithfully. It is a bonus on top of the Markdown, never a replacement.

    any input --convert--> Markdown (the deliverable) --[optional]--> docx/pdf/…

Render mechanically with `scripts/render.py` (wraps pandoc + a LaTeX engine for
PDF, and openpyxl/pandas for data formats). Do not retype content through the
model — rendering is a tool job.

## Pick the route per (source → target) pair

**1. Hub route (default, most pairs).** Render the IR with pandoc:
    python scripts/render.py --in output/converted/<name>.md --to <target>
Use for every document-like target: `docx, pdf, html, odt, epub, rst, latex/
tex, rtf, org, pptx, txt, gfm/md`. Images referenced as `![](../assets/..)` are
embedded automatically (render.py passes `--resource-path`). PDF auto-selects an
installed engine (xelatex › pdflatex › lualatex).
- `target: md` → the IR *is* the deliverable; just finalize/copy it (no render).
- `target: pdf/docx/html/epub` and the IR has VISUAL blocks you want to *show*
  rather than describe → run extraction in `extract_assets: true` mode so real
  images land in `output/assets/` and embed in the rendered file.

**2. Data-faithful route (datasets → data targets).** When BOTH the source is a
dataset/spreadsheet AND the target is `csv / xlsx / json`, bypass the document
IR — round-tripping a table through Markdown loses types and precision. Convert
natively:
    pandas/openpyxl read  →  write .csv / .xlsx / .json directly
`render.py --to csv|xlsx` will also build data targets from the Markdown tables
in an IR (fine for small tables lifted out of a document), but for a real
dataset use the native read/write and keep the IR `.md` only as documentation.

**3. Layout-faithful / passthrough route.** Some pairs should not go through a
text IR at all:
- **same-family office convert** (docx↔odt↔pdf, pptx→pdf): a single pandoc call
  (or Word/LibreOffice COM where present) preserves layout better than IR round-
  trip. `render.py --in input/file.docx --to pdf` does this directly.
- **image format change** (png→jpg, heic→png, many images→one pdf): an image
  tool (Pillow / ImageMagick / img2pdf), not the IR.
- **code → same code**: copy the file; never "convert".
- **media → subtitles/transcript**: convert_media already produced the text;
  for `.srt/.vtt` emit from the timestamped transcript directly.

**Rule of thumb:** documents and anything with figures/prose → hub route (IR).
Data → data, images → images, layout-exact office files → direct route. When a
pair could go either way, the IR route is the safe, faithful default.

## Where outputs go
- The Markdown deliverable is always in `output/converted/` (and grouped in
  `output/organized/`).
- Rendering to another format is the optional plus: rendered file(s) go in
  `output/rendered/<name>.<ext>` — a third folder created only on request. You
  can also render a grouped file from `output/organized/`.

## Fidelity checklist (verify after rendering)
- Open/inspect the rendered file (page count, that it isn't empty/garbled).
- PDF/docx: headings became real headings; tables are tables; formulas rendered
  (math survives via pandoc; if a target can't show LaTeX, note it).
- Images present and not broken links (resource-path resolved).
- Encoding: non-ASCII (accents, €, Greek, Dutch ij) intact — render.py uses
  UTF-8 throughout.
- Nothing was dropped relative to the IR (the IR already passed the
  reconstruction test; rendering must not lose any of it).

## Graceful degradation (never crash the batch)
`render.py` prints `SKIP: …` and exits 3 when a backend is missing (no pandoc;
no PDF engine; no openpyxl), naming the one install that unlocks it. Log that in
the report and, if possible, fall back: e.g. target pdf with no LaTeX engine →
render html instead and note it; target docx with no pandoc → leave the IR `.md`
and note that pandoc unlocks docx. Never silently produce nothing.

## Tooling present on this machine (probe again if it changes)
pandoc 3.10 · LaTeX engines: pdflatex / xelatex / lualatex (MiKTeX) ·
ffmpeg · python: openpyxl, pandas+xlrd, python-docx, python-pptx, bs4 ·
antiword (legacy .doc) · Word COM (Windows). Missing: weasyprint, libreoffice
(office→pdf still works via pandoc+LaTeX or Word COM).
