#!/usr/bin/env python3
"""Extract PDF annotations as compact JSON for manuscript corrections.

Requires PyMuPDF. Run with uv:
    uv run --with pymupdf python3 extract_annotations.py <file.pdf>

Reads the PDF only; never modifies it.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message=".*Annot.rect.*")

try:
    import pymupdf
except ImportError:  # older PyMuPDF
    try:
        import fitz as pymupdf  # type: ignore
    except ImportError:
        sys.exit("error: PyMuPDF not available; run with: uv run --with pymupdf python3 extract_annotations.py <pdf>")

MARKUP = {"Highlight", "Underline", "StrikeOut", "Squiggly"}


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def iso_date(raw: str) -> str:
    m = re.match(r"D:(\d{4})(\d{2})(\d{2})", raw or "")
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return raw or ""


def markup_text(annot, page) -> str:
    verts = getattr(annot, "vertices", None) or []
    parts: list[str] = []
    for i in range(0, len(verts) - 3, 4):
        pts = verts[i:i + 4]
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        rect = pymupdf.Rect(min(xs), min(ys), max(xs), max(ys))
        piece = clean(page.get_textbox(rect))
        if piece:
            parts.append(piece)
    if parts:
        return " ".join(parts)
    return clean(page.get_textbox(annot.rect))


def nearest_line(page, rect) -> str:
    """Closest line of body text to an annotation without a proper selection."""
    best = None
    best_distance = None
    cy = (rect.y0 + rect.y1) / 2
    cx = (rect.x0 + rect.x1) / 2
    for block in page.get_text("dict").get("blocks", []):
        for line in block.get("lines", []):
            text = clean("".join(span.get("text", "") for span in line.get("spans", [])))
            if not text:
                continue
            x0, y0, x1, y1 = line["bbox"]
            distance = abs((y0 + y1) / 2 - cy) + 0.25 * min(abs(x0 - cx), abs(x1 - cx))
            if best_distance is None or distance < best_distance:
                best_distance = distance
                best = text
    if best and len(best) > 240:
        best = best[:237] + "..."
    return best or ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract PDF annotations as JSON (A1, A2, ... in reading order).")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--no-nearby", action="store_true", help="omit nearby body text for notes without selection")
    args = parser.parse_args()

    path = args.pdf.expanduser().resolve()
    if not path.is_file():
        sys.exit(f"error: PDF not found: {path}")
    doc = pymupdf.open(str(path))
    records: list[dict] = []
    by_xref: dict[int, dict] = {}

    for page_index, page in enumerate(doc):
        annots = list(page.annots() or [])
        if not annots:
            continue
        for annot in annots:
            info = dict(annot.info or {})
            kind = annot.type[1] if annot.type else "Unknown"
            rect = annot.rect
            rec = {
                "xref": annot.xref,
                "page": page_index + 1,
                "type": kind,
                "author": clean(info.get("title", "")),
                "date": iso_date(info.get("creationDate", "")),
                "rect": [round(rect.x0, 1), round(rect.y0, 1), round(rect.x1, 1), round(rect.y1, 1)],
                "selected": markup_text(annot, page) if kind in MARKUP else "",
                "comment": (info.get("content") or "").strip(),
                "nearby": "",
                "irt": getattr(annot, "irt_xref", 0) or 0,
                "replies": [],
            }
            if kind not in MARKUP and not args.no_nearby:
                rec["nearby"] = nearest_line(page, rect)
            records.append(rec)
            by_xref[rec["xref"]] = rec

    top: list[dict] = []
    for rec in records:
        parent = by_xref.get(rec["irt"]) if rec["irt"] else None
        if parent is not None and parent is not rec:
            reply = {"author": rec["author"], "date": rec["date"], "comment": rec["comment"]}
            parent["replies"].append({k: v for k, v in reply.items() if v})
        else:
            top.append(rec)

    top.sort(key=lambda r: (r["page"], r["rect"][1], r["rect"][0]))
    annotations: list[dict] = []
    counts: dict[str, int] = {}
    for index, rec in enumerate(top, 1):
        counts[rec["type"]] = counts.get(rec["type"], 0) + 1
        item: dict = {"id": f"A{index}", "page": rec["page"], "type": rec["type"]}
        for key in ("author", "date", "selected", "comment", "nearby"):
            if rec[key]:
                item[key] = rec[key]
        if rec["replies"]:
            item["replies"] = rec["replies"]
        annotations.append(item)

    result = {
        "pdf": str(path),
        "page_count": doc.page_count,
        "total": len(annotations),
        "types": counts,
        "annotations": annotations,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
