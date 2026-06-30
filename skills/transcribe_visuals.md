# Skill: Visual Transcription Standard

This is the single source of truth for handling EVERY visual element (image,
chart, diagram, table-as-image, screenshot, photo, handwriting) in any file
being converted. All convert_* skills defer to this file. It governs the
**extraction** half of the pipeline — building the faithful Markdown
intermediate (IR) that the render step later turns into the target format.

## Prime directive
The IR is the only surviving record of the source's *content*. Downstream steps
(the renderer, a merge, a later re-conversion to another target) will NEVER see
the original file. **Anything you do not transcribe is lost forever.** A figure
transcription succeeds only if someone who has never seen the original could
redraw the figure — same shape, same labels, same data — from your text alone.
This is the **reconstruction test**. Apply it to every visual before moving on.

## Transcribe or skip? (the 99.9% rule)
SKIP a visual only if it is pure decoration carrying zero content:
- company/institution logos, template graphics, decorative banners and borders
- stock photos used as wallpaper (a generic handshake, a skyline)
- progress bars, slide-number widgets, watermark stamps

When skipping, leave a one-line trace so nobody wonders what was lost:
`*[Decorative: company logo — skipped]*`

**Everything else is transcribed. When unsure, transcribe.** A photo that
seems decorative may be the actual subject (a product, a store layout, a person
being quoted). If a visual has a caption, an arrow pointing at it, or is
referenced in the text — it carries meaning. Transcribe it.

## The standard visual block
Every transcribed visual uses this exact envelope, so downstream tools can find
them deterministically:

```
> **[VISUAL k — <type>]** <one-line title or inferred purpose>
> ...type-specific fields (below)...
> **Takeaway:** <the point this visual makes, 1 sentence>
```

`k` numbers visuals within the file (V1, V2, …). Keep every line of the block
inside the `>` blockquote so the block is visually distinct and greppable.
The **Takeaway** line is mandatory for every type except text-as-image — it
states what the visual is FOR, which a renderer or summariser needs to decide
how to re-present it.

---

## Type catalogue — fields and rules per type

### 1. Text-as-image (screenshot of text, scanned paragraph, quote graphic)
Transcribe the text verbatim, in full, with its formatting (headings, bullets,
bold). No Takeaway needed. Note: `(transcribed from image)`.

### 2. Software / analysis output (SPSS, R, Stata, jamovi, Excel, BI dashboards,
terminal reports)
A high-value visual type — often the precise numbers are the whole point.
Reproduce EXACTLY:
- Name the procedure and every panel as titled (e.g. "Model Summary",
  "ANOVA", "Coefficients", "Rotated Component Matrix").
- Reproduce every table cell — every number, every decimal place, every
  significance star/footnote — as a Markdown table, or an aligned monospace
  code block when the table has merged headers Markdown can't express.
- Include the footnotes ("a. Predictors: (Constant), X1, X2").
- For dialog/menu screenshots: the menu path (`Analyze → Regression → Linear…`),
  every field and which values/settings it contains, every checked option.

### 3. Data charts (bar, line, scatter, pie, histogram, boxplot, area)
Fields:
- **Type & title:** chart type and any title/caption.
- **Axes:** x and y labels, units, scale (linear/log), range, tick values.
- **Series:** each line/bar group, its label, and its color ONLY if color
  carries meaning (legend distinctions, "red = significant").
- **Data:** read the values off the chart. Labeled or gridline-aligned values
  are exact; otherwise estimate with `~` (e.g. `2019: ~42%`). Prefer a small
  Markdown table of points over prose. For scatterplots: overall pattern
  (direction, strength, outliers with their approximate coordinates) plus any
  fitted line and its reported equation/R².
- **Annotations:** arrows, circled regions, reference lines, text callouts —
  with what they point at.

### 4. Conceptual diagrams (frameworks, flowcharts, cycles, pyramids,
2×2 matrices, Venn, org charts, timelines, causal/path models)
Transcribe the topology, not the artwork:
- **Nodes:** every box/circle/level with its EXACT label text.
- **Edges:** every arrow/line as `A → B`, with its label, direction,
  and style only if meaningful (dashed = feedback, thick = main path).
- **Layout meaning:** what position encodes (top = goal, left = early,
  quadrant axes of a 2×2, overlap regions of a Venn).
- For path/causal models (mediation, SEM): list paths with their
  coefficients and significance exactly as printed.
- For timelines: every event with its date/period, in order.

### 5. Tables shown as images
Reproduce as a Markdown table — all rows, columns, headers, cell values.
Merged cells: repeat the value in each spanned cell and add a note
`(merged across X–Y in original)` when the merge itself carries meaning.
Tables wider than ~8 columns or with nested headers: aligned monospace code
block preserving the layout.

### 6. Mathematical figures (geometry, function plots, regions, trees)
Give the information needed to re-plot: functions/equations shown, key
coordinates (intercepts, intersections, optima), marked angles/lengths,
shaded regions and what bounds them, labeled points. For graph-theory/
decision trees: full node-edge list with weights/probabilities/payoffs.

### 7. Maps
Region(s) shown, every label, what shading/color encodes, the legend, and
notable values (highest/lowest regions).

### 8. Photos that carry meaning (case exhibits, products, people, places)
1–2 lines: what/who is shown and its role in the material ("Photo of the
Tony's Chocolonely bar with uneven pieces — used as example of mission-driven
product design"). If text is visible in the photo (a sign, a label), transcribe it.

### 9. Handwriting (annotated pages, scanned notes, worked solutions, signatures)
Transcribe in full. Mark uncertain words `[unclear: best-guess?]`. Preserve
the math exactly — handwritten worked examples are often the only record.
Note where the annotation sits ("handwritten next to the formula:"). For
signature/initial fields on forms, note `[signed]` / `[blank signature field]`.

### 10. Code screenshots / terminal output
Fenced code block with the right language tag. Include the visible output
or error text. If line numbers are visible and referenced elsewhere, keep them.

### 11. Multi-panel figures
Transcribe each panel as its own lettered sub-block (a, b, c…) under one
VISUAL header, plus one line on what the juxtaposition shows.

### 12. Form fields and layout (applications, agreements, assessment sheets)
For forms and structured layouts where the *blank structure* is the content:
list every field label and its input type — `Name: _______`, checkbox options
`☐ Approved ☐ Rejected`, rating scales `[ 1 2 3 4 5 ]`, signature/date lines,
table-shaped grading rubrics (reproduce the full grid). The layout itself is
information: keep the field order and grouping.

---

## Cross-cutting rules
- **Precision marking:** exact values plainly; estimates with `~`; never
  silently invent a value that isn't readable. Illegible content: transcribe
  what is discernible and mark `[illegible]` for the rest.
- **Color:** mention only when it carries meaning. "The bars are blue" is noise;
  "red bars = rejected H0" is content.
- **Repeated visuals:** if the same figure reappears, transcribe fully once,
  then reference: `*(same as VISUAL 3, p.12)*` — noting any differences (new
  highlight, added arrow), because the difference is usually the point.
- **Build/animation sequences** (same content growing over several pages):
  transcribe the final, complete state once and note the build order if the
  order itself is meaningful ("revealed stepwise: first X, then Y").
- **Captions and figure numbers** in the original are part of the transcription
  — keep them inside the block.
- **Never interpret beyond the visual.** The Takeaway states what the visual
  shows in context, not your own analysis or added theory.

## Extracting images as files (asset mode — controlled by the run config)
By default, NOTHING is extracted as an image file; everything is transcribed as
text. When `defaults.md` sets `extract_assets: true`, ALSO extract a
visual as an image file into `output/assets/` and link it under its block with
`![VISUAL k](../assets/<file>_p<page>_v<k>.png)` when:
- it is a photo or artwork whose content cannot be meaningfully reconstructed
  from text, or
- it is a dense precise figure (detailed map, intricate technical drawing,
  screenshot-heavy output spanning a page) where redrawing would lose fidelity.
The text transcription is still written even when the image is extracted — the
asset is a bonus, never a substitute. Asset extraction is also implied when the
**target format can embed images** (docx/html/pdf/pptx/epub) and the run config
asks to carry visuals through rather than transcribe-only.
