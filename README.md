# any-to-md

An AI-driven [Claude Code](https://claude.com/claude-code) workflow that converts
**any file → clean, faithful, loss-free Markdown**. General purpose — documents,
forms, slides, scans, spreadsheets, code, audio/video, web pages.

The guiding rule is the **reconstruction test**: nothing summarised, nothing
dropped — every table, formula, form field, and figure is transcribed so the
original could be rebuilt from the Markdown alone.

## How it works

You drop files in `input/` and tell Claude in plain language what you want
("convert these", "use full vision on the scans", "also give me PDFs"). You never
edit a config file. The run:

1. **Inspect & triage (vision always on).** Every file is scanned and a per-file
   **vision ÷ extraction split** is decided, balancing *fidelity* (is there
   content a parser can't see — figures, scans, handwriting, layout?) against
   *token cost* (vision is far pricier than reading a text layer). Vision is spent
   only where it changes the output enough to be worth it.
2. **Convert to Markdown** — one agent per file, applying the matching skill
   (document / slides / data / code / media / exam / formula).
3. **Verify** the result against the source.
4. **Organize** the converted files into category groups.

Output is **exactly two folders**:

```
output/
├── converted/   every file as Markdown, original name (no ordering number)
└── organized/   the same content grouped by category + _manifest.md
```

### Optional "plus" — render further
Markdown is the product. If you also want another format, the Markdown can be
rendered faithfully into **docx / pdf / html / pptx / epub / csv / xlsx / …**
(`scripts/render.py`, via pandoc + a LaTeX engine for PDF). That only adds a
third `output/rendered/` folder when you ask for it.

## Layout

```
CLAUDE.md          orchestration the agent follows (the entry point)
defaults.md        fallback settings — you never edit this; just talk to Claude
examples.md        worked examples
skills/            the conversion playbooks
  classify · triage_vision · transcribe_visuals (the fidelity standard)
  convert_{document,slides,exam,formula,data,code,media} · organize · render_target
scripts/
  probe.py         universal prober → per-file vision/extraction split
  extract_text.py  PDF hybrid triage (which pages need vision)
  extract_media.py audio/video → timestamped transcript (ffmpeg + faster-whisper)
  render.py        Markdown → docx/pdf/html/pptx/csv/xlsx/… (the optional plus)
  organize.py      group converted files into output/organized/
input/   output/   (your files and results — gitignored)
```

## Requirements

- Python 3 with: `PyMuPDF` (fitz), `python-docx`, `python-pptx`, `openpyxl`,
  `pandas` (+ `xlrd` for legacy `.xls`), `beautifulsoup4`
- [`pandoc`](https://pandoc.org/) (+ a LaTeX engine such as TeX Live/MiKTeX for PDF) — only for the optional render step
- `antiword` for legacy `.doc`; `ffmpeg` + `faster-whisper` for audio/video
- Run inside Claude Code: open this folder and tell Claude what to convert.

The pipeline degrades gracefully — a missing tool is logged with exactly what
would unlock it, never a silent drop.
