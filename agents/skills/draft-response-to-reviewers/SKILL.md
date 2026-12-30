---
name: Draft response to reviewers
description: Use when drafting a point-by-point response letter to reviewers and the editor from a decision letter or reviewer comments, coordinated with tracked manuscript revisions.
---

# Draft response to reviewers

Write a clear, polite, evidence-based response letter in British English, with one numbered response per comment and exact locations of the changes in the revised manuscript. Save it in `rev/` next to the reference PDF.

## Inputs

- **Decision letter or reviewer comments:** PDF or text. Extract a PDF with `pdf-to-text` first.
- **Manuscript:** LaTeX sources (and the current compiled PDF) for the revision. If the sources or compiled PDF are missing, ask; you cannot cite locations without them.
- If the user only wants the letter and the changes are already made, read the current sources and diff to describe those changes accurately.

## Workflow

1. **Parse the comments.** Preserve each comment faithfully and number them: `Editor.1`, `Reviewer 1.1`, `Reviewer 1.2`, `Reviewer 2.1`... Keep the reviewer's wording; use a short quote block in the letter. Identify what each comment asks for.
2. **Plan the changes.** For each point decide: accept and change; accept with a different solution; clarify what was already done; or disagree with a reasoned, evidence-based explanation. Do not promise changes that are not made.
3. **Apply manuscript changes when needed.** Use the paper's tracked-change conventions (`changes` package, `\added`, `\deleted`, `\replaced`, author id, `\revisiontrue` for the marked build) following `apply-manuscript-corrections` for editing, English pass, build and verification. Changes come from the reviewer comments here, not from PDF annotations. Build the revised PDF and verify there are no undefined references.
4. **Locate every change in the revised PDF.** Use `pdf-to-text` on the compiled PDF and `pdfinfo`, or the log/aux data, to confirm page numbers and line numbers (only if the manuscript numbers lines) or section/paragraph. Never cite a page or line you have not verified; if a location cannot be determined, say "see the revised Section X" or mark it for checking.
5. **Draft the letter** in English, British spelling, no AI clichés (run `academic-style-check` on the draft before saving). Structure:

```markdown
# Response to Reviewers

**Manuscript:** <title / ID>
**Date:** <date>

Dear Editor,

<Brief thanks and summary of the main changes.>

## Editor

### Comment E.1
> <comment>

**Response:** ...
**Changes:** Section 2, page 4, lines 120-134: ...

## Reviewer 1

### Comment 1.1
> <comment>

**Response:** ...
**Changes:** ...
```

- For a point you decline, explain the scientific reason, acknowledge the concern and state what you did instead. Keep it courteous and concise.
- Group related changes in a short **Summary of changes** section after the opening if the letter is revision-long; keep the overall letter readable.
- Do not include confidential editor-only remarks in author-facing text unless the user asks for a separate editor letter.

## Output

Default: `rev/<reference-stem>-response-to-reviewers.md` in `rev/` next to the reference PDF (the decision letter if it is a PDF; otherwise the current manuscript PDF). Check whether `rev/` exists and create it if missing; never overwrite an existing file in `rev/` (stop and ask; with agreement use `-v2`, `-v3`...). If the journal requires plain text or Word, produce the requested format. Keep any working files in one per-paper cache directory and delete them at the end of the task (see `AGENTS.md`). In the chat, give a short Spanish summary: letter path, files changed, declared disagreements and open points.
