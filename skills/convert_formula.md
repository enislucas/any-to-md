# Skill: Convert Formula Sheet to Markdown (IR)

## Use for
Formula sheets, equation references, cheat sheets, notation guides.

## Rules

1. FORMULAS ARE EVERYTHING
   Every formula in LaTeX. Inline `$F = ma$` for short ones inside prose;
   block `$$ ... $$` for standalone formulas (the normal case on a sheet).
   One formula per block — do not pack a column of formulas into one $$.

2. GROUPINGS
   Preserve section headings and the grouping/order exactly. The organisation
   of a formula sheet is meaningful (it often mirrors topic structure) and a
   downstream consumer uses it as a topic map.

3. LABELS AND CONDITIONS
   Keep formula names/numbers ("Sobel test:", "(7)"), applicability notes
   ("for n < 30", "if variances unequal"), and variable legends
   ("where $s_p$ = pooled standard deviation") exactly where they appear.

4. NOTATION — exact
   Subscripts, superscripts, Greek letters, hat/bar/tilde: $\hat{\beta}$ is
   not $\beta$, $s$ is not $\sigma$. Piecewise definitions use cases:
   $$f(x) = \begin{cases} ... & ... \\ ... & ... \end{cases}$$
   Matrices use pmatrix/bmatrix as printed.

5. TABLES ON THE SHEET (z-tables, t-tables, critical values)
   Reproduce as Markdown tables in full — these are computed with directly.

6. NO EXPLANATIONS
   Do not add definitions, derivations, or context not on the sheet.

7. SELF-CHECK — count of formulas in the .md vs the sheet; report it.
