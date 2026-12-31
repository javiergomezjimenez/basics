<!-- CODEGRAPH_START -->
## CodeGraph

In repositories indexed by CodeGraph (a `.codegraph/` directory exists at the repo root), reach for it BEFORE grep/find or reading files when you need to understand or locate code:

- **MCP tools** (when available): `codegraph_explore` answers most code questions in one call — the relevant symbols' verbatim source plus the call paths between them. `codegraph_node` returns one symbol's source + callers, or reads a whole file with line numbers. If the tools are listed but deferred, load them by name via tool search.
- **Shell** (always works): `codegraph explore "<symbol names or question>"` and `codegraph node <symbol-or-file>` print the same output.

If there is no `.codegraph/` directory, skip CodeGraph entirely — indexing is the user's decision.
<!-- CODEGRAPH_END -->

## Version control

Commit every change, including documentation and configuration. Stage only the
files you changed, and commit with a short message in the imperative mood using
`-m` (never open an editor). Do not push unless the user asks.

## Basics and symlinks

This repository is the source of truth for personal configuration. When you add or change anything here that must be active on this machine (agent instructions, skills, OpenCode, LaTeX, Zed), create or update the corresponding symlink in `$HOME` or `~/.config`; do not leave a separate copy outside this repository.

## Writing

- Use British English consistently (for example -ise spellings unless a
  journal mandates -ize, and British punctuation and usage).
- Avoid AI-typical phrasing and inflated prose: no "delve", "leverage",
  "crucial role", "seamless", filler openers, formulaic contrasts, tricolons
  or summary closers. State the claim, number or mechanism directly. Do not
  swap words mechanically: keep technical terms that are on generic lists
  when they carry their precise meaning.
- One paragraph per line. A blank line always ends a paragraph, so text wrapped
  with blank lines between its lines renders as one paragraph per line. Do not
  create that defect.
- If a paragraph is hard-wrapped, every line of it stays in the same block: no
  blank line inside. The safe form is one long line per paragraph.
- Read a document rendered before committing it, not only as source.

## Manuscript reviews and annotations

- Review outputs (internal review, annotated PDF, journal review, corrections report, response letter) go in `rev/` next to the paper PDF, not in the paper folder itself.
- Check whether `rev/` and the target file exist before writing. Create `rev/` if missing; never overwrite an existing file in it. If the target exists, stop and ask; with the user's agreement use `-v2`, `-v3`... suffixes.
- Never modify the input PDF; an annotated copy is a new file in `rev/`.
- Clean generated junk when the task ends: renders, probes and throwaway scripts. If a small work file (annotation specs, notes) will save work on the next iteration, keep it in one per-paper cache directory (for example `~/.cache/manuscript-review/<stem>-<hash>/`), tell the user where it is, and state that it will be deleted once the user confirms the result is validated; delete it when they do.

## Images in READMEs

- A repository that is not a vault keeps README images in `.github/assets/`.
- A vault (a directory with `.obsidian/`) keeps them in `assets/` at the root:
  Obsidian ignores dot-folders, so an image under `.github/` would not render
  there.
- Reference an image with a relative path. Never use a raw GitHub URL: it fails
  on private repositories and pins a branch.
- Other assets (diagrams, fixtures, data) are not README images and may live
  where the code uses them.
