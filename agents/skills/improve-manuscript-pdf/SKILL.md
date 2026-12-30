---
name: Improve manuscript PDF
description: Use for an internal review of your own or a colleague's manuscript PDF: prioritised, actionable improvements with page references, an English/style check and optionally an annotated PDF, saved in rev/ next to the PDF.
---

# Improve manuscript PDF

Review a manuscript PDF in depth, write a prioritised, actionable report in **Spanish** in `<paper-dir>/rev/`, and produce an annotated copy there when asked. Never edit the input PDF. This is an internal review before submission, not a journal referee report.

## Inputs and reading

- PDF path from the user; optional target journal, venue page limit, goal, deadline, areas to focus on, whether a previous annotated PDF exists, and whether the output should be a report only or report plus annotated PDF.
- If the user also has the LaTeX sources, use the `.tex` files for the English check; otherwise work from the extracted text.
- **Check version identity before comparing two files.** Confirm title, authors, abstract and page count against the paper under review. If they do not match, stop and tell the user; a file named `origin.pdf` in the same folder can be a different paper.
- Extract text with the `pdf-to-text` skill (or `../pdf-to-text/scripts/pdf_text.py`) and read it in slices with `rg`/`sed`. Map the page markers first (`rg -n '^=== page'`), then read only the lines needed. Never `cat` the whole extraction, a long report or the whole specs file into the conversation.
- Keep a small `notes.md` in the per-paper work directory (see **Work directory**) with decisions, agreed preferences, annotation IDs and pending items. After a context compaction, read that file instead of the extracted text.
- Verify page numbers and section headings against the PDF. Only cite line numbers when the manuscript has them.
- Mark clearly what cannot be checked from the PDF (raw data, code, supplementary files, experiments). Never invent results or references.

## Image budget

Every page image read stays in the conversation for all later turns and costs thousands of tokens; most reviews need no images and almost none need more than two.

- Render only when a finding depends on a value, figure, equation or layout that the text does not settle (ambiguous sub/superscript, table alignment, figure content, overlapping text). A clean text layer needs no image to be read.
- Crop the doubtful region: `pdftoppm -f N -l N -x X -y Y -W W -H H -r 110 -png -singlefile "file.pdf" out` (110-120 dpi for checking, 150 dpi maximum for reading). Never render every page.
- Do not read again a page already read in this session; use the earlier read or the text.
- Check annotations by text extraction, not by rendering pages (see **Annotated PDF**). One page render is justified only if the user asks or the layout is genuinely in doubt.
- Delay image checks until they are needed; do not read images "just in case" early in the session.

## What to assess

1. **Comprehension and narrative:** is the question clear, the contribution stated up front, the paper easy to follow? Are sections in a logical order and does each paragraph have a point?
2. **Technical rigour:** problem formulation, assumptions, method choices, baselines, validation, statistics, uncertainty, reproducibility, consistency between claims and evidence, numbers and units.
3. **Figures and tables:** readability, captions, axes, legends, redundancy, agreement with the text.
4. **Positioning and completeness:** relation to prior work as described in the paper, stated limitations, conclusions that follow from the results.
5. **English and style (always):** run `academic-style-check` on the prose (its `scripts/scan_style.py` via the sibling skill directory) and judge the hits in context: British English, AI-typical phrasing, wordy constructions, long sentences, repetition, register. Read as well for flow and clarity that regexes cannot catch. Work conservatively: only clear errors (grammar, agreement, wrong word, spelling consistency) and changes the user asked for go into the annotated PDF; optional rewrites stay in the report's English section.

## Technical verification before annotating

- Before proposing any technical change, check the symbol, equation, definition and constraints elsewhere in the paper. A symbol used with one meaning in a definition and another value in a constraint can make an apparently wrong formula correct; if the point is ambiguous from the PDF, record it as a doubt instead of annotating a change.
- When the user corrects a technical point, re-check every annotation that touches the same symbol, equation or claim before regenerating, and say which ones changed.
- Respect the venue's page limit when known (for example six pages for a conference paper): propose substitutions of equal or shorter length, not additions that push the paper over the limit; do not flag omissions forced by the limit.
- Use third-person or first-person voice according to the user's stated preference; if the venue or user has no preference, do not turn voice into an annotation.

## Output folder and no-overwrite rule

All outputs go in `<paper-dir>/rev/`. Check whether `rev/` exists and create it if missing. Check every target file name before writing: never overwrite an existing file in `rev/`. If a target exists, stop and ask; with the user's agreement use `-v2`, `-v3`... suffixes.

### Internal report

Save as `rev/<pdf-stem>-revision-interna.md`. Write in Spanish; quoted text and suggested rewrites in British English. Standalone report structure:

1. **Resumen y valoración:** two to four lines: what the paper does, the overall state, the single most important improvement.
2. **Imprescindible antes de enviar:** problems that could cause rejection or a major revision: unsupported claims, inconsistencies between numbers/tables/text, missing definitions, fatal method or figure problems.
3. **Mejoras mayores:** structure and narrative, technical completeness, comparisons, validation, clarity of the contribution.
4. **Mejoras menores:** notation, captions, cross-references, typos, reference formatting.
5. **Inglés y estilo:** AI-typical expressions, US spellings, general expression. Table: `ubicación | original | problema | reescritura sugerida`; separate safe corrections from optional suggestions, and summarise repetitive mechanical hits.
6. **Dudas / no verificable desde el PDF:** list what needs the source data, code or the author's decision.

Every finding needs: priority (from its section), exact location (page + section, or line), the problem, and a concrete action ("cambia X por Y" with the exact replacement text where one exists). Be specific and concise; praise what works. Do not pad the report or repeat the same point in several sections. In the chat, give a short Spanish summary (file path, top priorities); do not paste the report.

### Report to send to a colleague (with or without annotated PDF)

When the user asks for a report they can forward directly, or for an annotated PDF:

- **No meta-commentary.** Drop the summary/assessment section and omit comments about the review process, the method or the comparison file. Do not mention an earlier or comparison version unless the user asked for a comparison.
- **Ready-to-apply replacements.** Phrase each entry as an instruction with the exact English text: «Sustituir X por Y» or «Sustituir por: «...»». State the problem and the replacement together; a diagnosis without the replacement is not actionable.
- **One replacement per paragraph.** When a long paragraph needs several edits, give one complete replacement paragraph in the report under a single entry, not fragments. In the PDF, highlight the affected passage and point to that report section. Short local fixes go directly in the annotation comment.
- **No duplication.** PDF comments and the report must not repeat each other: point fixes live in the PDF; whole-paragraph replacements and optional suggestions live in the report.
- **Conservative English.** The PDF carries only clear errors and requested changes; optional rewrites go in a separate short section of the report, not in the PDF.
- Keep the priority sections 2-4 and 6 above; use the file name `rev/<pdf-stem>-revision-interna.md` unless the user asks for another.

## Annotated PDF

Generate the annotated copy from the original with the bundled script; never edit the PDF by hand or write ad-hoc PDFKit scripts.

1. Write the specs as JSON in the work directory, one object per annotation:

```json
[
  {"id": "A1", "page": 1, "start": "first words", "end": "last words", "color": "red", "comment": "Sustituir por: «...»"},
  {"id": "L1", "page": 1, "type": "note", "comment": "legend text"}
]
```

   `start` (and optional `end`) are short verbatim phrases from the page; the script matches across line breaks, hyphenation and ligatures and reports any phrase it cannot find. Use one colour scheme throughout and explain it in a sticky-note legend: red = content/coherence, orange = equation/definition, yellow = English/style.
2. From this skill's directory, generate and check in one command:

```bash
uv run --with pymupdf python3 scripts/annotate_pdf.py "<paper.pdf>" "<work>/specs.json" --legend "<legend>"
```

   Default output is `<paper-dir>/rev/<stem>-anotado.pdf`. The script never modifies the input and refuses to overwrite an existing output; if the user approves a new version use `--out rev/<stem>-anotado-v2.pdf`. If any phrase fails, nothing is written and the failures list the unmatched fragment: fix the specs and rerun.
3. Validate by text: `uv run --with pymupdf python3 ../apply-manuscript-corrections/scripts/extract_annotations.py "rev/<stem>-anotado.pdf"` reads the annotations back; check count, pages, selected text and comments. Do not render pages to verify annotations.
4. When iterating, edit the JSON file in place and regenerate to a new file name; do not rewrite the whole file from scratch or regenerate after a non-layout change just to look at it.

## Work directory and cleanup

- Keep working files for one review (specs JSON, notes, rendered crops) in a single directory: `~/.cache/manuscript-review/<stem>-<hash>/`, keyed by the PDF path or a short slug. Do not scatter them in the system temp directory.
- At the end of the task, delete reproducible junk (renders, probes, throwaway scripts). Keep only what saves real work on the next iteration (the specs JSON and `notes.md`).
- If anything is kept, tell the user in the final message where it is and that it will be deleted once the user confirms the result is validated; delete it when they do. The extraction cache in `~/.cache/pdf-to-text` stays.
