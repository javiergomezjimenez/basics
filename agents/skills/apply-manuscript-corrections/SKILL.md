---
name: Apply manuscript corrections
description: Use when applying a supervisor's or reviewer's PDF annotations to a LaTeX manuscript with tracked changes, a Spanish report, doubt flags, and British English and AI-phrasing checks.
---

# Apply manuscript corrections

Apply the annotations on an annotated PDF to the matching LaTeX sources, mark every edit with the paper's `changes` package, and write a report next to the annotated PDF. Never modify the original PDF.

## 1. Locate the inputs

- **Annotated PDF:** the path given by the user. If none is given, look for the most recent PDF in the current directory and `rev/`; ask if several are plausible.
- **LaTeX root:** the root `.tex` in the current paper folder or repository (the one with `\documentclass`, often `MAIN.tex`) plus any `\input`/`\include` files. Find candidates with `rg -l '\\\\documentclass'`; ask if ambiguous.
- **Revision setup:** read the preamble for `\usepackage{changes}`, the author id (`\definechangesauthor...{XX}`) and `\revisiontrue`/`\revisionfalse`. Follow the paper's existing macros, typically `\added[id=XX]{new}`, `\deleted[id=XX]{old}`, `\replaced[id=XX]{new}{old}`. If revisions are off, switch to `\revisiontrue` for the marked build unless the user asks for a clean PDF, and note it in the report. If the package is missing, ask before adding it (preamble setup: `\newif\ifrevision`, `\revisiontrue/false`, `draft`/`final` package option on `changes`, optional red-deletion patch, `\definechangesauthor`).

## 2. Extract and read the annotations

```bash
uv run --with pymupdf python3 scripts/extract_annotations.py "<annotated.pdf>" > /tmp/manuscript-annotations.json
```

Read the JSON. Annotations are `A1`, `A2`... in reading order and include `page`, `type`, `author`, `date`, `selected` (highlighted text), `comment`, `nearby` (line next to a note without selection) and `replies`. The comments may be in Spanish or English; quote them as written. Read the JSON, not the whole PDF. Do not modify the PDF; if a passage is unclear, render only that page with `pdftoppm -f N -l N -png -singlefile` and look at it.

## 3. Map each annotation to the LaTeX source

For highlights, pass `selected` to the locator; for sticky notes use `nearby` or keywords from the comment. Search all paper `.tex` files:

```bash
python3 scripts/locate_text.py "selected text" --tex MAIN.tex Appendix.tex --top 3
```

Read only the candidate snippets with context (`sed -n 'a,bp'`) and pick the real target. The locator ignores comments, citation keys, labels and maths and tolerates small edits, but verify the snippet: a high score can point to a similar sentence elsewhere. If SyncTeX data is current you may use `synctex view` as a cross-check, but text search is the default. If the target is ambiguous or absent, put the annotation in **Dudas** instead of guessing.

## 4. Apply the edits

- **Unambiguous instructions** (replace wording, delete, insert, correct a value or term, translate a specific phrase when asked): edit the source with the paper's tracked-change macros. Keep `\cite{}`, `\ref{}`, `\label{}`, maths, units, `\%`, cases and braces valid. Do not nest macros unnecessarily: if text is already inside `\added`/`\replaced`, change its content instead of wrapping it again.
- **Questions and checks** (for example "comprueba si...", "¿es correcto?", "asegúrate de que..."): treat them as verification tasks. Check the relevant source, table, bibliography entry (`Bibliography/` or `.bib`) or cross-reference. If the text already satisfies the point or the evidence confirms a fix, apply the needed edit or state that no edit is needed; if it cannot be verified from the paper alone, do **not** invent data, citations or claims: leave the text unchanged and record it in **Dudas** with what you checked and what the author must confirm.
- **Multiple or conflicting annotations** on the same passage: resolve carefully, apply the compatible edits, and list the conflict in **Dudas**.
- Match the author's revision id and keep the tracked visual result (green added, red struck deleted in the paper's setup).

## 5. English pass on the whole paper

After the annotations, load `academic-style-check` and scan all prose `.tex` files of the paper with its `scripts/scan_style.py` (sibling skill directory: `../academic-style-check/scripts/scan_style.py`). Review AI-typical phrasing and British English across the whole manuscript, not only the edited lines. Apply safe corrections (US spellings, obvious filler, wordy stock phrases) with the same tracked-change macros when revision marks are on; keep meaningful technical words (`robust control`, statistical `significant`, a genuinely `comprehensive` review, a real `novel` contribution). Record optional or debatable rewrites in the report instead of forcing them. Re-run the scanner and justify remaining hits in the report. Never touch citation titles, reference entries, quotes, labels, numbers or units.

## 6. Build and verify

From the document root run `latexmk -pdf MAIN.tex` (or the project's documented build). Filter the log for problems rather than reading it whole: `rg -i 'error|undefined|warning' build/MAIN.log` (adjust the path). Fix errors and undefined references before finishing; confirm the output PDF exists, has a sensible page count, and shows the tracked changes. Do not overwrite the annotated PDF.

## 7. Report and commit

Write the report in **Spanish** next to the annotated PDF: `<stem>-correcciones.md` (for example `rev/MAIN-correcciones.md`). Never overwrite an existing report without asking. Include:

1. Input PDF, date and build result (PDF path, pages, warnings).
2. Table of annotations: ID | page | comment (brief) | applied change | location `file:line`.
3. **Dudas y pendientes:** annotation ID, quoted text, why it is unresolved, what the author should decide.
4. **Inglés y estilo:** AI-typical phrasing removed, UK corrections, patterns fixed, optional suggestions not applied.
5. **Verificación:** build status, undefined references, pages checked.

Then commit only the changed tracked source files (never build artefacts or the report in an ignored folder such as `rev/`; do not force ignored files). Imperative commit message; do not push unless asked.

## Token discipline

Use the extraction and locator scripts, read snippets instead of whole `.tex` files or the PDF, filter build logs, and summarise in the chat in a few lines. If there are unresolved doubts that block several edits, list them and ask the user before continuing.
