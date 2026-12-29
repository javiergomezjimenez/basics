---
name: Text to Obsidian Markdown
description: Use when turning extracted PDF text or plain text into faithful Obsidian-ready Markdown, preserving structure, tables, maths and source language.
---

# Text to Obsidian Markdown

Produce a faithful, Obsidian-friendly Markdown file from extracted text (or directly from a PDF via `pdf-to-text`). The goal is an exact representation of the source, not a summary.

## Inputs and pipeline

1. **PDF input:** first run the `pdf-to-text` skill to get the cached, page-marked text file; use that file as the source. Do not read the PDF directly.
2. **Plain text input:** use it directly.
3. **Destination:** default to the source folder with the same stem and `.md`; if inside a repository or vault, follow its `AGENTS.md` and existing conventions (in Lōgos, use the local `pdf-to-markdown` wrapper for vault choice). Confirm only if the destination is ambiguous.
4. **Work in chunks.** For long sources, process page ranges or about 1,500-2,500 lines at a time: read only the current slice from the text file and append the formatted Markdown to the output. Never paste the whole source or output into the conversation. Keep the original text untouched.

## Front matter

Start with YAML front matter. Use English keys and values; take the title in the source language; never invent metadata (omit unknown fields or use an explicit unknown value):

```yaml
---
title: "Original title"
authors: ["Author One", "Author Two"]
year: 2024
source: "Original file.pdf"
language: en
type: source
pages: 12
---
```

Optional fields when supported by the source: `edition`, `topics`, `ocr: true`, `notes`. If the target vault already uses different keys (for example `type: fuente`, `origin`, `authors`), follow the vault's convention.

## Obsidian formatting

- **Structure:** mirror the source hierarchy with `#`/`##`/`###` headings. Do not invent sections or skip levels. Keep the title once, consistent with the vault's style.
- **Paragraphs:** one paragraph per line, separated by blank lines; do not hard-wrap inside a paragraph.
- **Page markers:** put `%% p. N %%` on its own line at each page boundary (invisible in Obsidian reading view). If the target vault already uses another marker (for example `<!-- p. N -->`), match it.
- **Emphasis and lists:** preserve bold, italics, numbered and bulleted lists, and blockquotes.
- **Tables:** rebuild as GitHub-flavoured Markdown tables; escape literal `|`. If a table cannot be represented faithfully (merged cells, complex layout), keep it as a fenced text block rather than dropping columns.
- **Mathematics:** use LaTeX: `$...$` inline, `$$...$$` or `\begin{equation}...\end{equation}` for display. Check that delimiters are balanced.
- **Footnotes:** `[^1]` with definitions collected at the end; keep reference lists as text or lists.
- **Figures:** no images or assets. Keep figure/table captions as text with their labels (for example "Figure 2. ..."). Do not create image links.
- **Unreadable or uncertain text:** mark it with an Obsidian callout instead of guessing:

  ```markdown
  > [!warning] Unreadable in source
  > [reason or partial text]
  ```

- **Code and verbatim text:** fenced blocks with a language tag when known.
- **No extras:** do not add tags, wikilinks, folders or commentary unless asked; do not translate, summarise, reorder or omit body text. Escape Markdown characters only where they would otherwise alter the structure.

## Verification

Before finishing, check against the extracted text: page-marker count and sequence, heading hierarchy, tables and maths, footnotes and references, start/middle/end spot checks, and that no passage was summarised or invented. Report pages covered, output path and any remaining uncertainty briefly. Do not paste the generated Markdown into the chat.
