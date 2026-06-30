# Skill: Vision Triage — decide the vision ÷ extraction split (ALWAYS run)

Vision is **always on** in this pipeline. Before converting anything, every
document is scanned briefly and a deliberate decision is made about *how much*
of it must be read with vision and *how much* can be pulled losslessly from a
text or native layer. You never default to "extract only" without looking, and
you never burn vision on a clean text page that a parser reads perfectly. The
goal is maximum fidelity at minimum waste — the right tool per page, decided per
file, stated out loud.

## The decision weighs TWO things, not one
Every page's vision-vs-extraction call balances:
1. **Fidelity / importance** — is there content here a parser cannot see
   (figures, charts, scans, handwriting, real layout, signatures)? If yes, only
   vision is faithful; extraction would silently drop it.
2. **Token cost** — vision is *far* more expensive than reading a text layer
   (a rendered page is a large image; a text page is a few hundred cheap tokens).
   So vision must *earn* its cost: spend it only where it changes the output
   enough to matter.

The two combine into a simple test per page: **does reading this page with vision
add fidelity that the text/native layer can't, by enough to justify the tokens?**
- Clean text page, parser reads it perfectly → **no** (extraction; near-zero cost).
- Page with a chart/scan/diagram/handwriting → **yes** (vision; the content only
  exists in the pixels).
- A big mostly-text document with one figure on page 12 → vision *only* page 12,
  text layer for the other 27 pages. Never vision the whole file for one figure.

## Why both, always
- **Extraction** (text layer, python-docx/pptx, openpyxl, antiword) is *more
  precise* than vision on clean text AND nearly free: exact characters, no
  transcription drift. Use it wherever a faithful machine-readable layer exists.
- **Vision** is the only faithful route for anything the parser cannot see, and
  it is the expensive tool — so it is targeted, not sprayed across a file.
- A real document is usually a **mix**. The job is to find the boundary and
  apply each method where it wins on the fidelity-per-token trade — not to pick
  one for the whole file.

## The triage procedure
1. **Probe deterministically.** `python scripts/probe.py input/` gives a
   per-file kind, metrics, and a recommended `vision_fraction` + `mode`. For
   PDFs it calls `extract_text.py`, which marks the *exact pages* that need
   vision (scanned / image-heavy / vector-figure) vs. pages fully covered by the
   text layer.
2. **Glance to confirm.** Open the file (or the flagged pages) and sanity-check
   the recommendation: does that "text-ok" page actually hide a chart? Is that
   "image-heavy" page just a full-bleed background photo behind plain text? Trust
   content over the heuristic; adjust the split.
3. **Decide the split and the mode** (below), then **state it in the plan**:
   the vision fraction and which pages/elements get vision.

## Modes (set globally in defaults.md, overridable per file)
- **hybrid** (default) — text/native layer for clean text pages (free, and more
  precise than vision); vision ONLY for the flagged pages/elements
  (`vision_pages`). Stitch the two back together in page order. ~70% fewer
  tokens, equal-or-better text precision. This is the normal mode and the
  embodiment of "vision where necessary."
- **vision** — ignore the text layer; read every page with vision. For
  figure-dense material, poor scans, or when layout fidelity matters more than
  cost.
- **text** — text/native layer only; replace each figure with a one-line
  placeholder `*[Figure on p.N — not transcribed (economy mode)]*`. Fastest,
  lossy; use only when the run explicitly wants a cheap text dump.

Even in hybrid mode, **a file with no clean text layer (scan, image, photo)
goes fully to vision** — that is the split the triage produced, not an
exception.

## Per-type defaults (starting points; confirm by looking)
| Input | Typical split | Why |
|---|---|---|
| Digital-text PDF, light figures | mostly extraction; vision only on figure pages | text layer is exact |
| Scanned PDF / photographed pages | 100% vision | no usable text layer |
| Slide-deck PDF/PPTX | per-slide: text from layer, vision for every chart/diagram | layout + figures matter |
| .docx / .doc | extraction for prose; vision for embedded images | native text is faithful |
| .xlsx / .xls / .csv | 0% vision (extraction); vision only for embedded charts/images | data is machine-readable |
| Standalone image | 100% vision | it *is* a picture |
| Audio / video | n/a — transcription route (convert_media) | not a vision problem |
| Code / .md / .txt | 0% vision | already text |

## What to print (mandatory, per file)
    <file> → <type> | <metrics> | vision <NN%> (<which pages/elements>) | mode <hybrid|vision|text>

The vision fraction is not cosmetic: it tells the conversion agent exactly which
pages to open with eyes and which to take from the text layer, and it is the
number a reviewer checks to confirm nothing visual was skipped.
