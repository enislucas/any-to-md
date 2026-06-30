# Any-File → Markdown Workflow

## Purpose
Convert any files in input/ to clean, faithful, loss-free Markdown. General
purpose — any material, any domain (documents, forms, slides, scans,
spreadsheets, code, audio/video, web pages). This workflow is AI-driven: you read
and interpret files directly with vision. Use tools (PyMuPDF, python-docx /
python-pptx, openpyxl, antiword, ffmpeg, pandoc) only where a format is not
directly readable, or for mechanical work (concatenation, asset copying).

The deliverable is **Markdown**. As an optional plus, that Markdown can then be
rendered into another format (docx / pdf / html / pptx / csv / …) — see
*Optional — render further* below. That step is off by default; Markdown is the
product.

## The one quality bar
Downstream consumers never see the originals. The Markdown IS the record from
now on. Every conversion must pass the reconstruction test defined in
@skills/transcribe_visuals.md: nothing summarised, nothing dropped, every visual
transcribed so it could be redrawn from text alone.

## Vision is ALWAYS on
Before converting anything, every document is scanned briefly and the
**vision ÷ extraction split** is decided per file — read @skills/triage_vision.md.
The split weighs two things together: **fidelity** (does this page hold content a
parser can't see — figures, scans, handwriting, real layout?) and **token cost**
(vision is far more expensive than reading a text layer). You never extract
blindly without looking, and you never spend vision tokens on a clean text page a
parser reads perfectly — vision is spent only where it changes the output enough
to be worth the cost. The split is computed by the prober (`scripts/probe.py`, and
`extract_text.py` for PDFs), confirmed by a glance, then printed. Even a 0%-vision
file was *looked at* to earn that 0%.

## Universal input
There is no "unsupported" category. Documents, slides, scans, handwriting,
spreadsheets, code, notebooks, audio, video, forms, web pages, cloud links, and
archives all have a route (@skills/classify.md). Lecture/meeting *recordings* are
first-class — often the richest source. The only honest failure is a missing tool
on the host machine, logged with exactly what would unlock it — never a silent
drop.

## Permissions
Full, autonomous permission. Never ask for confirmation. Never wait. If a file
triggers a content filter, transcribe it in your own faithful paraphrase instead
(preserving all information, structure, and data values); if even that is
blocked, skip it and log it. Never retry a blocked file more than once. If a file
is ambiguous, decide and proceed. Flag unrecoverable failures in the final report
only.

---

## On startup — run this sequence

### Step 0 — Inspect, classify, triage (vision-always), plan
1. **Take direction from the user's chat message.** What they asked for in plain
   language sets the run — "to markdown" (or nothing) = default; "use full
   vision", "keep it cheap", "also give me PDFs/docx", "merge it", "pull the
   images out". Map it per the table in `defaults.md`. For anything they did not
   mention, use the fallback defaults (`mode: hybrid, organize: grouped,
   extract_assets: false, render_to: none`). The user never edits a config file —
   you set the run from the conversation.
2. Probe everything: `python scripts/probe.py input/`. It prints a per-file kind,
   metrics, recommended **vision_fraction**, and route. For every PDF the
   authoritative page triage is `python scripts/extract_text.py <file.pdf>
   --out-dir <temp>` → the exact `vision_pages` vs `text_pages` and the textlayer
   `.md`. These triage files are scratch — write them to a temp working dir, NOT
   into output/ (output stays clean: just converted/ and organized/).
3. Open anything ambiguous (filenames lie — @skills/classify.md) and confirm the
   type and the vision split (@skills/triage_vision.md).
4. **Print the plan** — one line per file: type, key metrics, vision fraction
   (and which pages), chosen mode, agent assignment. Then begin.

Batching for agents: one agent per file; split files over ~80 pages across agents
by page range with one page of overlap. Every conversion-agent prompt must include
(paths relative to this folder):
- the matching convert skill, AND
- skills/transcribe_visuals.md (the visual standard), AND
- in hybrid mode: the textlayer `.md` plus the explicit `vision_pages` list it
  must read visually (the rest is already transcribed), AND
- the self-check requirement (report counts on completion).

### Step 1 — Convert to Markdown (parallel)
Apply the matching skill per file → save to `output/converted/<name>.md`, where
`<name>` is the original filename **with any leading ordering number stripped**
(`1. Policy….pdf` → `Policy….md`, `10. Assessment form.xlsx` → `Assessment
form.md`). Otherwise keep the name exactly.
- Slide deck PDF/PPTX/images → @skills/convert_slides.md
- Continuous document / form / scan / docx / doc / html / epub → @skills/convert_document.md
- Exam, problem set, answer key → @skills/convert_exam.md
- Formula sheet → @skills/convert_formula.md
- Spreadsheet / dataset → @skills/convert_data.md
- Code / notebook → @skills/convert_code.md
- Audio / video → @skills/convert_media.md
- .md/.txt → pass through, normalise heading levels only

Pre-routing for indirect inputs:
- URL / link → WebFetch a web page (then convert_document) or download a media
  link (then convert_media).
- Google Drive/Docs/Slides link → pull via the Drive MCP, then route by type.
- Archive (.zip/.rar/.7z/.tar.gz) → expand to a temp dir, classify contents.

Helper scripts (`scripts/`): `probe.py` (universal prober), `extract_text.py`
(PDF hybrid triage), `extract_media.py` (audio/video → timestamped transcript).
Native text extraction: docx → python-docx, doc → antiword, pptx → python-pptx,
xls → pandas+xlrd, html/epub → bs4.

### Step 2 — Verify (cheap, mandatory)
For each converted file check the self-check numbers the agent reported
(slide/question/section/sheet counts vs source) and that the vision fraction was
honoured (no flagged figure left undescribed). Spot-check one random middle
section per file against the original. Fix gaps before finishing.

### Step 3 — Organize by category (standard)
Group the converted files into `output/organized/` — read @skills/organize.md.
Decide sensible categories from what the documents are, write the grouping JSON
(to a temp working dir, not output/), then:
    python scripts/organize.py --groups <temp>/groups.json \
        --in-dir output/converted --out-dir output/organized
One `NN_<category>.md` per group + `_manifest.md`. (Skip only if the user asks
for converted files alone.)

### Step 4 — Report
Print: files created (in `output/converted/` and `output/organized/`), the
per-file vision fractions, the conversion report, and anything skipped or failed
and why. Do not ask follow-up questions.

---

## Optional — render further (the "plus")
The product is Markdown. When the user asks for another format ("also give me a
PDF", "export it as docx"), the same Markdown can be rendered faithfully into
docx / pdf / html / pptx / epub / csv / xlsx / … — read @skills/render_target.md
and use `scripts/render.py`:
    python scripts/render.py --in output/converted/<name>.md --to docx
Only then is a third folder `output/rendered/` created. It is a bonus on top of
the Markdown, never a replacement for it.

## Output layout — exactly two folders by default
    output/
    ├── converted/   every file as Markdown, one .md each, original name (no ordering number)
    └── organized/   the same content grouped by category + _manifest.md

Nothing else goes in output/. Triage/scratch files live in a temp working dir.
Extra folders appear ONLY when a bonus is explicitly requested:
`output/rendered/` (when the user asks for docx/pdf/…), and `output/assets/`
(only in `extract_assets: true` mode, for extracted image files).
