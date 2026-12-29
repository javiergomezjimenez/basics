#!/usr/bin/env python3
"""Extract faithful, page-marked text from a PDF.

Uses Poppler (pdfinfo, pdftotext, pdftoppm) and Tesseract for optional OCR.
Results are cached by PDF metadata so repeated reads are free.

Prints one JSON line with the output path and extraction statistics.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CACHE_VERSION = "1"
CACHE_DIR = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "pdf-to-text"
PAGE_MARKER = "=== page {n} ==="


def fail(msg: str) -> "NoReturn":
    sys.exit(f"error: {msg}")


def require(tool: str) -> None:
    if not shutil.which(tool):
        fail(f"'{tool}' not found on PATH")


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True)


def parse_pages(spec: str | None, total: int) -> list[int]:
    if not spec:
        return list(range(1, total + 1))
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            try:
                start = int(a) if a else 1
                end = int(b) if b else total
            except ValueError:
                fail(f"invalid page range '{part}'")
        else:
            try:
                start = end = int(part)
            except ValueError:
                fail(f"invalid page '{part}'")
        if start < 1 or end > total or start > end:
            fail(f"page range '{part}' outside 1-{total}")
        pages.update(range(start, end + 1))
    if not pages:
        fail("empty page selection")
    return sorted(pages)


def pdf_page_count(pdf: Path) -> int:
    proc = run(["pdfinfo", str(pdf)])
    if proc.returncode != 0:
        fail(proc.stderr.strip() or "pdfinfo failed")
    match = re.search(r"^Pages:\s+(\d+)", proc.stdout, re.MULTILINE)
    if not match:
        fail("could not read the page count")
    return int(match.group(1))


def looks_unusable(text: str) -> bool:
    """Heuristic: does this page text layer look missing or garbled?"""
    compact = re.sub(r"\s+", "", text)
    if len(compact) < 40:
        return True
    if compact.count("\ufffd") >= 3:
        return True
    letters = sum(ch.isalpha() for ch in compact)
    digits = sum(ch.isdigit() for ch in compact)
    if (letters + digits) / len(compact) < 0.55:
        return True
    tokens = text.split()
    if len(tokens) >= 12:
        tiny = sum(len(t) <= 2 for t in tokens) / len(tokens)
        if tiny > 0.60:
            return True
    return False


def ocr_page(pdf: Path, page: int, lang: str, workdir: Path) -> str:
    stem = workdir / f"page-{page}"
    render = run(
        ["pdftoppm", "-f", str(page), "-l", str(page), "-r", "300", "-png", "-singlefile", str(pdf), str(stem)]
    )
    if render.returncode != 0:
        fail(f"pdftoppm failed on page {page}: {render.stderr.strip()}")
    image = stem.with_suffix(".png")
    if not image.exists():
        fail(f"pdftoppm produced no image for page {page}")
    proc = run(["tesseract", str(image), "stdout", "-l", lang, "--psm", "3"])
    image.unlink(missing_ok=True)
    if proc.returncode != 0:
        fail(f"tesseract failed on page {page}: {proc.stderr.strip()}")
    return proc.stdout.replace("\f", "\n")


def extract_pages(pdf: Path, pages: list[int], ocr: str, lang: str) -> tuple[str, list[int]]:
    first, last = pages[0], pages[-1]
    proc = run(["pdftotext", "-layout", "-enc", "UTF-8", "-f", str(first), "-l", str(last), str(pdf), "-"])
    if proc.returncode != 0:
        fail(proc.stderr.strip() or "pdftotext failed")
    chunks = proc.stdout.split("\f")
    if chunks and not chunks[-1].strip():
        chunks = chunks[:-1]
    raw = {first + i: chunks[i] if i < len(chunks) else "" for i in range(last - first + 1)}

    out: list[str] = []
    ocr_pages: list[int] = []
    with tempfile.TemporaryDirectory(prefix="pdf-to-text-") as tmp:
        workdir = Path(tmp)
        for n in pages:
            text = raw.get(n, "")
            want_ocr = ocr == "force" or (ocr == "auto" and looks_unusable(text))
            if want_ocr:
                text = ocr_page(pdf, n, lang, workdir)
                ocr_pages.append(n)
            text = text.strip()
            text = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
            text = re.sub(r"\n{3,}", "\n\n", text)
            out.append(PAGE_MARKER.format(n=n) + "\n" + text)
    return "\n\n".join(out).rstrip() + "\n", ocr_pages


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract page-marked text from a PDF, cached and with optional OCR.")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--pages", help="page selection, e.g. 1-3,5,8- (default: all)")
    parser.add_argument("--ocr", choices=("auto", "never", "force"), default="auto",
                        help="OCR policy: auto on empty/garbled text layers (default), never, or force")
    parser.add_argument("--lang", default="eng", help="Tesseract language(s), e.g. eng, spa, eng+spa (default: eng)")
    parser.add_argument("--out", type=Path, help="also write the text to this file (use - for stdout)")
    parser.add_argument("--refresh", action="store_true", help="ignore the cache")
    args = parser.parse_args()

    pdf = args.pdf.expanduser().resolve()
    if not pdf.is_file():
        fail(f"PDF not found: {pdf}")
    for tool in ("pdfinfo", "pdftotext"):
        require(tool)
    if args.ocr != "never":
        for tool in ("pdftoppm", "tesseract"):
            require(tool)

    total = pdf_page_count(pdf)
    pages = parse_pages(args.pages, total)
    spec = ",".join(str(p) for p in pages) if len(pages) != total else "all"
    stat = pdf.stat()
    key_src = f"{CACHE_VERSION}|{pdf}|{stat.st_size}|{stat.st_mtime_ns}|{args.ocr}|{args.lang}|{spec}"
    key = hashlib.sha256(key_src.encode()).hexdigest()[:24]
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_txt = CACHE_DIR / f"{key}.txt"
    cache_meta = CACHE_DIR / f"{key}.json"

    cached = False
    if cache_txt.exists() and cache_meta.exists() and not args.refresh:
        try:
            meta = json.loads(cache_meta.read_text())
            text = cache_txt.read_text()
            cached = True
        except (OSError, json.JSONDecodeError):
            cached = False
    if not cached:
        text, ocr_pages = extract_pages(pdf, pages, args.ocr, args.lang)
        tmp = cache_txt.with_suffix(".tmp")
        tmp.write_text(text)
        tmp.replace(cache_txt)
        meta = {
            "pdf": str(pdf),
            "page_count": total,
            "pages": len(pages),
            "chars": len(text),
            "ocr_pages": ocr_pages,
            "ocr": args.ocr,
            "lang": args.lang,
        }
        cache_meta.write_text(json.dumps(meta, ensure_ascii=False))

    out_path = str(cache_txt)
    if args.out is not None:
        if str(args.out) == "-":
            sys.stdout.write(text)
            return
        args.out.expanduser().parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text)
        out_path = str(args.out.expanduser().resolve())

    result = dict(meta)
    result["out"] = out_path
    result["cached"] = cached
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
