---
name: Literature review matrix
description: Use when comparing several papers from PDFs into a structured literature matrix (Markdown and CSV), with page references and not-reported fields.
---

# Literature review matrix

Build a compact, verifiable comparison of several papers as a Markdown table plus a CSV, both saved next to the PDFs. Cells are in English; the chat explanation is in Spanish.

## Inputs and outputs

- Input: a list of PDFs or a folder of PDFs (ask if the target is unclear), optionally a comparison topic or question.
- Output folder: the folder holding the PDFs (or the first input's folder). Write `literature-matrix.md` and `literature-matrix.csv` there; never overwrite existing files without asking.
- If a topic is supplied, tailor the `relevance` column to it; otherwise keep relevance generic.

## Columns (fixed order)

`id`, `reference`, `year`, `venue`, `research_question`, `method`, `data_or_experiment`, `metrics`, `key_results`, `limitations`, `relevance`, `evidence_pages`, `notes`.

- `reference`: Authors (Year). Title. Venue, from the PDF's first page.
- `evidence_pages`: page/section for the main fields, for example `RQ p.1; method pp.3-5; results pp.6-8`.
- Every cell stays concise (one or two sentences or a short phrase). Use `not reported` when the PDF does not state a field; never fill gaps from memory. If a value is inferred from the PDF, say so in `notes`. Use `unknown` only for unreadable metadata.

## Workflow

1. Extract each PDF with the `pdf-to-text` skill (or `../pdf-to-text/scripts/pdf_text.py`); reuse the cache. Process one paper at a time.
2. Read the abstract, introduction (research question and contribution), methods, results/discussion and conclusion with `rg`/`sed` on the cached text. Open a page image only when a table, figure or scanned page is unclear; crop the region at 110-120 dpi, never re-read a page, and keep the total to a couple of images per paper at most (images stay in context for all later turns).
3. Fill the fields from the PDF, keeping page references. Keep notes compact; do not paste long quotes.
4. Write the CSV (UTF-8, header, one row per paper, proper quoting) and the Markdown file with the same rows, a heading, one line describing the scope, and the table. Escape `|` in cells and keep each cell on one line.
5. Add a short **Trends and gaps** section only if the user asks for it (or when a comparison question clearly calls for a brief synthesis): consensus, disagreements, gaps, and relevance to the user's work, grounded in the matrix rows.
6. Verify: every row corresponds to a PDF; no invented numbers or references; each `not reported` is genuinely absent; file paths and count correct.

## Reporting

Keep temporary notes and renders in one working directory and delete them at the end of the task; the extraction cache in `~/.cache/pdf-to-text` stays. In the chat, give a brief Spanish summary: files written, number of papers, and any papers with weak or missing text. Do not paste the whole matrix.
