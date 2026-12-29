---
name: Peer review manuscript
description: Use when reviewing a manuscript PDF for a journal: writes a concise review in three sections (editor, authors, decision) as a text file next to the PDF.
---

# Peer review manuscript

Write a concise, clear, constructive referee report in British English as a `.txt` file next to the manuscript PDF. Never edit the PDF.

## Inputs and reading

- Manuscript PDF: the path given; ask if missing. Optional editor's review form, target journal, or specific criteria: follow them when supplied.
- Extract text first with the `pdf-to-text` skill (or `../pdf-to-text/scripts/pdf_text.py`). Read the abstract, introduction, methods, results, discussion and conclusions with `rg`/`sed` on the cached text; inspect figure and table captions and the values they report. Render a single page with `pdftoppm -f N -l N -png -singlefile` only when a figure or table needs visual checking.
- Check the manuscript's own logic: consistency between claims and evidence, tables and text, numbers, units, definitions, references to figures/sections, missing baselines or validation. Do not judge against unverifiable external literature; if you suggest related work, describe the kind of study rather than inventing citations.
- Record page (and line, only if the manuscript has line numbers) and section for every point you will mention.

## Report structure

Write exactly these three sections, in this order:

```text
Comments for the Editor

Comments for the Authors

Decision
```

- **Comments for the Editor:** a short paragraph on scope and fit, significance, main strengths and weaknesses, and the fit of the method to the journal. Confidential remarks go here and never leak into the author section.
- **Comments for the Authors:** open with one or two sentences acknowledging what the paper does well, then numbered comments grouped into **Major** and **Minor** when there are enough of them. Each comment must be specific, actionable and verifiable: location (page/section/line), what is unclear or missing, why it matters, and what would address it. Distinguish required changes from optional suggestions. Keep the tone respectful and professional; never demand citations to the reviewer's own work; do not invent page numbers, data, or references.
- **Decision:** one clear recommendation (`Accept`, `Minor revision`, `Major revision` or `Reject`) with one to three sentences of justification consistent with the sections above. Use the journal's decision categories if the form specifies them.

## English and conciseness

- Write in British English, plain and direct, without AI-typical puffery ("delve", "leverage", "crucial role", "comprehensive", "seamless", formulaic contrasts, tricolons or filler openers).
- Before saving, run `academic-style-check` (scanner on the draft, then fix candidates in context). Avoid meta-language about being an AI or reviewing as one.
- Aim for roughly 500-1000 words in the author section unless the journal asks for more. Do not restate the summary of the paper at length or list trivial typos as major issues.

## Output

Save as `<pdf-stem>-review.txt` next to the input PDF; never overwrite an existing file without asking. Keep the report in English. In the chat, give a short Spanish summary: file path, recommendation and the main reasons. Do not paste the whole review into the conversation.
