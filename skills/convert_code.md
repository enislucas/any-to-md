# Skill: Convert Code File to Markdown (IR)

## Use for
.py, .r/.R, .sql, .do (Stata), .sps (SPSS syntax), .js, .ts, .sh, .yaml,
.json, .ipynb, .Rmd and similar.

## Rules

1. FENCED CODE BLOCK — wrap the file in one fenced block with the correct
   language tag. SPSS syntax: use `spss`; Stata: `stata`.

2. NO MODIFICATION — do not alter, reformat, lint, or comment on the code.
   Comments in the code are content — keep them.

3. FILENAME AS HEADING — `# analysis.py` at the top.

4. NOTEBOOKS (.ipynb, .Rmd) — preserve cell order and type:
   - Markdown cells → transcribed as Markdown (they are narrative).
   - Code cells → fenced blocks.
   - **Outputs** → fenced `text` blocks under each code cell; plots follow
     transcribe_visuals.md (type 3/6). Outputs are content — never drop them.

5. PROJECT FOLDERS — if multiple related code files arrive, one .md per file;
   the merge step groups them.

## Note on code-as-target
If the run wants code passed through unchanged (target = the same code format),
this is a copy, not a conversion: pass the file through verbatim. Only build the
Markdown IR when the target is a document format that should *display* the code.
