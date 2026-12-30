---
name: Peer review manuscript
description: Use when reviewing a manuscript PDF for a journal: writes a concise review in three sections (editor, authors, decision) as a text file in rev/ next to the PDF.
---

# Peer review manuscript

Write a concise, clear, constructive referee report in British English as a `.txt` file in `rev/` next to the manuscript PDF. Never edit the PDF.

## Inputs and reading

- Manuscript PDF: the path given; ask if missing. Optional editor's review form, target journal, or specific criteria: follow them when supplied.
- Extract text first with the `pdf-to-text` skill (or `../pdf-to-text/scripts/pdf_text.py`). Read the abstract, introduction, methods, results, discussion and conclusions with `rg`/`sed` on the cached text; inspect figure and table captions and the values they report.
- Images are a budget, not a reading method: render only when a figure or table value cannot be read from the text, crop the region at 110-120 dpi, read at most one or two images per review and never re-read a page. Delay image checks until needed, because every image stays in context for later turns.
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

Save as `rev/<pdf-stem>-review.txt` in `rev/` next to the input PDF. Check whether `rev/` exists and create it if missing; never overwrite an existing file in `rev/` (stop and ask; with agreement use `-v2`, `-v3`...). Keep the report in English. Keep any working notes or renders in one per-paper cache directory and delete them at the end of the task (see `AGENTS.md`). In the chat, give a short Spanish summary: file path, recommendation and the main reasons. Do not paste the whole review into the conversation.
