---
name: PDF to text
description: Use when reading, searching or inspecting the text of a PDF; extracts cached, page-marked text (with OCR fallback) so the PDF is not loaded into context.
---

# PDF to text

Turn a PDF into faithful, page-marked plain text with local tools before reading it. The model should read the extracted file in slices, not the PDF itself.

## Extraction

From this skill's directory, run:

```bash
python3 scripts/pdf_text.py "file.pdf" [--pages 1-3,5-] [--ocr auto|never|force] [--lang eng] [--out FILE] [--refresh]
```

It prints one JSON line: `out` (cached text file path), `pages`, `page_count`, `chars`, `ocr_pages`, and `cached`. Output uses `=== page N ===` markers. Results are cached by file metadata, so repeat reads are instant.

- Read the cached file with `rg -n`, `sed -n 'a,bp'`, `head` or `tail`. Never dump the whole text into the conversation.
- Page markers let you cite or render specific pages. `--pages` accepts ranges and open ends (`5-`).
- `--out FILE` also writes the text to a chosen path; `--out -` prints it to stdout.
- Requires `pdfinfo`, `pdftotext` and, for OCR, `pdftoppm` and `tesseract`. Use `tesseract --list-langs` to see available languages (`--lang eng+spa` for mixed documents).

## OCR and visual checks

- Default `--ocr auto` runs OCR only on pages whose text layer is missing or garbled (empty, replacement characters, mostly non-text, or fragmented tokens).
- Use `--ocr force` for a scanned PDF with a bad layer, and `--ocr never` when a text layer is known to be good.
- OCR is 300 dpi Tesseract output: expect hyphenation and occasional character errors; verify doubtful passages against the page image.

## Visual checks (budget)

Every page image read stays in the conversation for all later turns and costs thousands of tokens, so images are the exception, not the way to read a PDF.

- Render only when the finding depends on a value, figure, equation, table alignment or layout that the text does not settle. A clean text layer needs no image.
- Render one page and crop the doubtful region: `pdftoppm -f 4 -l 4 -x X -y Y -W W -H H -r 110 -png -singlefile "file.pdf" out` (110-120 dpi for checking, 150 dpi maximum for reading). Never render the whole document.
- Do not read the same page twice; use the earlier image or the text. Delay image reads until they are needed.
- For two-column layouts, `-layout` keeps columns but reading order can interleave; check a page image only when order matters.
- Keep temporary renders in one per-document directory and delete them when the task ends; the extraction cache in `~/.cache/pdf-to-text` stays. For long documents, keep a small `notes.md` with decisions and page references so a context compaction does not force a full re-read.

## Limits

- Never modify the original PDF.
- Text extraction is the only job here. For faithful Obsidian Markdown use `text-to-obsidian-markdown`; for annotations and tracked manuscript changes use `apply-manuscript-corrections`.
- PDFs with no text layer and failed OCR must be reported as unreadable rather than guessed.
