# Skill: Convert Exam, Problem Set, or Answer Key to Markdown (IR)

## Use for
Mock exams, past papers, resits, problem sets, quizzes, tutorial exercises,
worksheets, and their answer keys / model solutions.

## Why this skill must be precise
Every formatting detail — point values, sub-question structure, the exact
phrasing of instructions — encodes the assessment's design. Loss here corrupts
any downstream use (regeneration, grading, study). Treat questions as
individually addressable records.

## Before you start
Read transcribe_visuals.md — exam figures, software outputs, and data tables
follow it (analysis output: type 2, exact reproduction).

## Rules

1. QUESTION NUMBERING — preserve exactly: Q1/Q2, 1a/1b, (i)/(ii), whatever
   the original uses. Use `## Question N` headings with sub-questions as
   bold labels: `**(a)**`, so questions are individually addressable.

2. MARKS, TIME, INSTRUCTIONS — preserve every point value `*(6 points)*`,
   total marks, time limit, permitted aids ("graphical calculator allowed",
   "formula sheet provided"), cover-page instructions, grading formula
   (e.g. guess correction), and per-section instructions. These define the
   exam's DNA.

3. MCQ FORMAT — canonical form:
       **Q12.** Stem text… *(2 pts)*
       - A) option
       - B) option
       - C) option
       - D) option
   Preserve option order exactly. If the key marks the correct answer,
   include it ONLY in the answer-key section, never inline.

4. ANSWER SPACES — `_______` for short blanks; `*[Answer space: ~6 lines]*`
   for larger; `*[Answer box with grid paper]*` etc. Space size signals
   expected answer length — keep it.

5. FORMULAS — LaTeX, exact notation. If the exam provides formulas inside a
   question, keep them inside that question.

6. VISUALS AND DATA — full visual-standard treatment. Data tables given for
   computation: reproduce every value exactly (a single wrong digit makes
   the question unsolvable). Appendices with output/tables: convert fully
   and keep the appendix labels questions refer to ("see Output 3").

7. ANSWER KEYS — convert as a clearly separated section or file:
   `# Answer Key — <exam name>`. For each answer keep: the final answer,
   the full worked solution if given, mark breakdown ("1 pt for H0,
   1 pt for test statistic…"), and accepted-alternative notes. Keep the
   key aligned to question numbers.

8. NO REORDERING — questions in original order. Versioned exams (version
   A/B): convert each version, note the mapping if evident.

9. NO ADDITIONS — do not solve, hint, correct errors, or annotate.
   A typo in the original is transcribed as-is with `<!-- sic -->`.

10. METADATA HEADER — start the file with what is knowable from the document:
        ---
        exam_of: <title as printed>
        date: <exam date if printed>
        duration: <if printed>
        total_points: <if printed>
        format: <MCQ / open / mixed / computational>
        has_answer_key: yes/no
        ---

11. SELF-CHECK — question count and total points in the .md match the
    original; report both numbers on completion.
