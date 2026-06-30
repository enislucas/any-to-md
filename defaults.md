# Workflow Defaults

**You never need to open or edit this file.** Just drop files in `input/` and tell
Claude in plain language what you want — e.g.:

- "convert these to markdown" (the default — you don't even have to say it)
- "use full vision on the scanned ones"
- "keep it cheap, text only"
- "also give me PDFs" / "also export the data as csv"
- "don't bother grouping, just the converted files"

Claude reads your message, sets the run accordingly, and goes. This file only
records the **fallback** used when you say nothing specific. Claude updates the
run from your chat, not from you editing here.

By default the output is **exactly two folders**: `output/converted/` (every file
as Markdown, original name without any leading ordering number) and
`output/organized/` (the same content grouped by category + a manifest).

## Defaults (used when you don't say otherwise)

```yaml
output: md            # always Markdown -> output/converted/ . This is the product.

mode: hybrid          # vision triage, balancing fidelity AND token cost:
                      #   hybrid = text/native layer for clean pages, vision only
                      #            where it actually changes the output enough to
                      #            be worth the tokens (the default).
                      #   vision = read every page with vision (max fidelity; use
                      #            for scans/figure-dense or when you ask for it).
                      #   text   = text/native layer only, figures become one-line
                      #            placeholders (cheapest; when you ask to keep it
                      #            cheap).

organize: grouped     # also produce output/organized/, the converted files
                      # grouped by category (+ manifest). "off" = converted only.

extract_assets: false # transcribe visuals to text only; no image files extracted.

render_to: none       # optional plus: also render the Markdown into another
                      # format (docx/pdf/html/pptx/epub/csv/xlsx/…). Say e.g.
                      # "also give me docx" to turn it on. Adds output/rendered/.
```

## How chat maps to the run (examples)
| You say… | Claude sets |
|---|---|
| (nothing) / "convert to md" | the defaults above (converted/ + organized/) |
| "use full vision" / "these are scans" | `mode: vision` |
| "keep it cheap" / "text only" | `mode: text` |
| "just the converted files, no grouping" | `organize: off` |
| "also give me pdf/docx" | `render_to: pdf` / `docx` |
| "export the spreadsheet as csv" | `render_to: csv` (that file) |
| "pull the images out too" | `extract_assets: true` |
