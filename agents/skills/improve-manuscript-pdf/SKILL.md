---
name: Improve manuscript PDF
description: Use for an internal review of your own or a colleague's manuscript PDF: prioritised, actionable improvements with page references, including an English/style check, saved next to the PDF.
---

# Improve manuscript PDF

Review a manuscript PDF in depth and write a prioritised, actionable report in **Spanish** next to the PDF. Do not edit the PDF. This is an internal review before submission, not a journal referee report.

## Inputs and reading

- PDF path from the user; optional target journal, goal, deadline or areas to focus on. If the user also has the LaTeX sources, use the `.tex` files for the English check, otherwise work from the extracted text.
- Extract text with the `pdf-to-text` skill (or `../pdf-to-text/scripts/pdf_text.py`) and read it in slices with `rg`/`sed`. Render specific pages with `pdftoppm -f N -l N -png -singlefile` only to inspect figures, tables or layout.
- Verify page numbers and section headings against the PDF. Only cite line numbers when the manuscript has them.
- Mark clearly what cannot be checked from the PDF (raw data, code, supplementary files, experiments). Never invent results or references.

## What to assess

1. **Comprehension and narrative:** is the question clear, the contribution stated up front, the paper easy to follow? Are sections in a logical order and does each paragraph have a point?
2. **Technical rigour:** problem formulation, assumptions, method choices, baselines, validation, statistics, uncertainty, reproducibility, consistency between claims and evidence, numbers and units.
3. **Figures and tables:** readability, captions, axes, legends, redundancy, agreement with the text.
4. **Positioning and completeness:** relation to prior work as described in the paper, stated limitations, conclusions that follow from the results.
5. **English and style (always):** run `academic-style-check` on the prose (its `scripts/scan_style.py` via the sibling skill directory) and judge the hits in context: British English, AI-typical phrasing, wordy constructions, long sentences, repetition, register. Also read for flow and clarity that regexes cannot catch.

## Report structure and priorities

Save as `<pdf-stem>-revision-interna.md` next to the PDF (do not overwrite an existing file without asking). Write in Spanish; quoted text and suggested rewrites in British English. Structure:

1. **Resumen y valoración:** two to four lines: what the paper does, the overall state, the single most important improvement.
2. **Imprescindible antes de enviar:** problems that could cause rejection or a major revision: unsupported claims, inconsistencies between numbers/tables/text, missing definitions, fatal method or figure problems.
3. **Mejoras mayores:** structure and narrative, technical completeness, comparisons, validation, clarity of the contribution.
4. **Mejoras menores:** notation, captions, cross-references, typos, reference formatting.
5. **Inglés y estilo:** AI-typical expressions, US spellings, general expression. Table: `ubicación | original | problema | reescritura sugerida`; separate safe corrections from optional suggestions, and summarise repetitive mechanical hits.
6. **Dudas / no verificable desde el PDF:** list what needs the source data, code or author's decision.

Every finding needs: priority (from its section), exact location (page + section, or line), the problem, and a concrete action. Be specific and concise; praise what works. Do not pad the report or repeat the same point in several sections. In the chat, give a short Spanish summary (file path, top priorities); do not paste the report.
