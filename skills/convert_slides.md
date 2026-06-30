# Skill: Convert Slide Deck to Markdown (IR)

## Use for
PDF, PPTX, or image sets that are slide decks (lectures, talks, pitch decks,
training material).

## Before you start
Read transcribe_visuals.md — every figure, chart, diagram, photo, screenshot
and table-as-image on any slide follows that standard. Use the triage split:
slide text from the layer, vision for every chart/diagram on the slide.

## Rules

1. STRUCTURE — one heading per slide, no exceptions:
   `## Slide N — <slide title>` (or `## Slide N` if untitled).
   Number by the deck's own slide numbers if printed on the slides; otherwise
   by sequence. If the PDF is a 2-up/4-up handout, recover individual slides —
   never use PDF page numbers as slide numbers.

2. FAITHFULNESS
   Reproduce all text EXACTLY — same wording, same order, same emphasis
   (bold/italic/underline → **bold**/*italic*). Do not paraphrase, condense,
   summarise, or "fix" grammar. Keep the original language.

3. VISUALS
   Apply the visual standard to every non-text element. The reconstruction
   test applies: a reader who never saw the deck must be able to redraw the
   figure. Analysis/software output on slides gets the full exact-reproduction
   treatment (type 2).

4. FORMULAS
   LaTeX in dollar signs. Inline: $z = (x - \mu)/\sigma$. Standalone/derivations:
   $$ ... $$ blocks, one step per line, preserving the slide's alignment.
   Every subscript, superscript, hat/bar/tilde, Greek letter exactly:
   $\hat{\beta}_1$ is not $\beta_1$. If notation is ambiguous in the source
   (italic l vs 1), choose the reading consistent with the surrounding math
   and add `<!-- notation assumed -->`.

5. TABLES
   Markdown tables, all cells. Complex/merged layouts → aligned code block.

6. BULLETS AND NESTING
   Preserve list structure and nesting depth exactly. Numbered stays numbered.

7. SLIDE-LEVEL EDGE CASES
   - **Section dividers / transition slides:** one line —
     `## Slide 7 — Section divider: "Part 2: Inference"`.
   - **Build sequences** (same slide repeated with progressively more content):
     transcribe the complete final state once under one slide heading, note
     `*(built up over slides 12–15)*`, and only document the reveal order if
     the order itself teaches something.
   - **Speaker notes** (PPTX): transcribe under `**Speaker notes:**` — they
     often contain the explanation the slide lacks.
   - **Hidden slides** (PPTX): transcribe, marked `*(hidden slide)*`.
   - **Repeated template footer** (name, date on every slide): transcribe once
     on Slide 1, then note "footer repeats on all slides" — do not repeat it 60
     times.
   - **Agenda / objectives slides:** full transcription.
   - **Recap slides:** transcribe; reference earlier visuals instead of
     re-describing identical ones (per the visual standard).
   - **Embedded video frames:** note `*(embedded video: <visible title/source>)*`
     and transcribe any visible caption.

8. NO ADDITIONS — no summaries, transitions, explanations, or added context.

9. NO OMISSIONS — footnotes, source citations on slides, copyright lines,
   parenthetical asides, axis fine print: all of it. The file must contain
   100% of the deck's information content.

10. SELF-CHECK before saving: slide count in the .md equals the deck's slide
    count (state both in your completion report); no slide heading is empty;
    every VISUAL block has its Takeaway line.
