---
name: Academic style check
description: Use to check or improve English academic prose for British English, AI-typical phrasing, clarity and style, in manuscripts, reviews, reports, letters or responses.
---

# Academic style check

Audit English prose and, when asked, edit it. The goal is clear, precise, natural academic English in British spelling: no mechanical word swaps, no loss of technical meaning.

## Inputs and scope

- Accept files (`.tex`, `.md`, `.txt`), a section, or inline text. Ask only if the target is genuinely ambiguous.
- For a PDF, extract text first with the `pdf-to-text` skill; never load the whole PDF into context.
- Audit mode is the default (report findings, no edits). Edit only when the user asks to edit, fix or rewrite.

## Workflow

1. **Run the deterministic scanner first.** From this skill's directory:

   ```bash
   python3 scripts/scan_style.py FILE [FILE...] --format text
   ```

   Useful options: `--context` (show the source line), `--format json`, `--max-sentence N`, `- ` for stdin. For `.tex` it masks comments, maths, commands, citation keys and URLs; for Markdown it masks code, comments, maths and links. It reports only candidates.
2. **Read only what is needed.** Open the flagged lines with context (`sed -n`, `rg -n`) instead of the whole file. For structural issues (flow, passive overuse, paragraph logic, hedging, tricolons) read the requested section, not the entire manuscript.
3. **Judge each candidate against the references.** Load only the reference whose categories have candidate hits (for example `uk-spelling.md` when the scanner reports US spellings); do not load all three by default:
   - `references/ai-phrases.md` — AI-typical phrasing, inflated vocabulary, false-positive policy.
   - `references/uk-spelling.md` — British spelling, usage differences, what not to change.
   - `references/style-rules.md` — clarity, concision, voice, hedging, precision, register.
   Mark each as: safe correction, optional suggestion, or false positive (technical term, citation title, proper name, quoted text). Do not edit technical terms, citations, quotes, URLs, code, LaTeX keys/labels, numbers or units.
4. **Report (audit mode).** Write findings in the user's language; originals and rewrites stay in English. Use a compact table: location (`file:line`) | original | issue | suggested British English rewrite. Separate **safe corrections** from **optional suggestions** and summarise repetitive mechanical hits (for example repeated US spellings) instead of listing every instance. Do not paste the whole document back.
5. **Edit (only on request).** Apply the safe corrections and any optional suggestions the user approves. Keep meaning, technical precision and the author's voice; make the smallest edit that fixes the problem. Re-run the scanner on the edited text to confirm.
   - **Be conservative in manuscript reviews and someone else's text:** mark or change only what is wrong (grammar, agreement, wrong word, spelling consistency) or what the user asked for; leave anything that can stay as it is. Optional style preferences go in the report as suggestions, not in the edited text or in PDF annotations.
   - In a LaTeX manuscript under revision, wrap edits in tracked changes with the paper's `changes` macros (see `apply-manuscript-corrections` for conventions and build); otherwise edit plainly when the user wants a clean version.
   - Never touch citation keys, labels, references, numbers, units, equations or verbatim quotations.
6. **Our own English output.** Before delivering any English review, letter, response, report or suggestion list, run the scanner on the draft and fix AI-typical phrasing and US spellings. Check it silently; mention the check only if relevant.

## Limits

- No invented facts, citations or stronger claims. If a rewrite would change the claim, flag it instead.
- Keep field terminology and established methods even when a word is on a generic list (robust control, state of the art in a literature review, significant in statistics, comprehensive when literally exhaustive).
- If the user asks only for British spelling, restrict edits to spelling and UK usage; if only for AI phrasing, leave legitimate spelling alone.
- Do not rewrite for the sake of rewriting. Return the report or the edited file, not an essay about the process.
