#!/usr/bin/env python3
"""Create an annotated copy of a PDF from a JSON list of highlights and comments.

Requires PyMuPDF. Run with uv:
    uv run --with pymupdf python3 annotate_pdf.py <input.pdf> <specs.json> [options]

The input PDF is never modified. By default the output is
<paper-dir>/rev/<stem>-anotado.pdf; an existing output is never overwritten
unless --force is given. Specs:

[
  {"id": "A1", "page": 1, "start": "first words", "end": "last words",
   "color": "red", "comment": "Replacement text or instruction"},
  {"id": "L1", "page": 1, "type": "note", "x": 0.985, "y": 0.02,
   "comment": "Legend"}
]

"start" is required for highlights; "end" is optional (defaults to the end of
"start"). Phrases may span line breaks, hyphenation and ligatures. Colours are
red, orange, yellow, green, blue, purple or #rrggbb. If any annotation cannot
be matched, nothing is written and the failures are reported.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:  # older PyMuPDF
    try:
        import fitz as pymupdf  # type: ignore
    except ImportError:
        sys.exit(
            "error: PyMuPDF not available; run with: uv run --with pymupdf "
            "python3 annotate_pdf.py <pdf> <specs.json>"
        )

COLORS = {
    "red": (1.0, 0.25, 0.2),
    "orange": (1.0, 0.55, 0.0),
    "yellow": (1.0, 0.85, 0.1),
    "green": (0.2, 0.7, 0.3),
    "blue": (0.2, 0.5, 1.0),
    "purple": (0.6, 0.3, 0.8),
}
LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "st", "ﬆ": "st"}


def clean_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def query_forms(query: str) -> dict[str, str]:
    text = "".join(LIGATURES.get(ch, ch) for ch in query)
    text = clean_space(text)
    return {
        "dehyph": re.sub(r"-\s+(?=[a-z])", "", text),
        "plain": text,
    }


def page_lines(page):
    """Return glyph lines in content order: [[(char, bbox), ...], ...]."""
    raw = page.get_text("rawdict")
    lines = []
    for block in raw.get("blocks", []):
        for line in block.get("lines", []):
            glyphs = []
            for span in line.get("spans", []):
                for ch in span.get("chars", []):
                    glyphs.append((ch["c"], tuple(ch["bbox"])))
            if glyphs:
                lines.append(glyphs)
    return lines


def build_variant(lines, mode: str):
    """Normalise a page to a searchable string with character geometry.

    mode "dehyph" drops a line-end hyphen before a lowercase continuation;
    mode "plain" keeps it. Returns (text, geom) where geom[i] is
    (bbox, line_index) for real glyphs and None for synthetic spaces.
    """
    text: list[str] = []
    geom: list[tuple[tuple[float, float, float, float], int] | None] = []

    def add_space():
        if text and text[-1] != " ":
            text.append(" ")
            geom.append(None)

    non_space = [[i for i, g in enumerate(gl) if not g[0].isspace()] for gl in lines]
    join_without_space = False
    for li, glyphs in enumerate(lines):
        drop_hyphen = False
        if mode == "dehyph":
            idxs = non_space[li]
            if idxs:
                last = idxs[-1]
                hyph_pos = None
                if glyphs[last][0] == "-":
                    hyph_pos = last
                if hyph_pos is not None and li + 1 < len(lines):
                    nxt = [i for i, g in enumerate(lines[li + 1]) if not g[0].isspace()]
                    if nxt:
                        first_char = lines[li + 1][nxt[0]][0]
                        if first_char.isalpha() and first_char.islower():
                            drop_hyphen = True
                            join_without_space = True
        if li > 0 and not join_without_space:
            add_space()
        join_without_space = False
        idxs = set(non_space[li])
        for gi, (ch, bbox) in enumerate(glyphs):
            if gi not in idxs:
                add_space()
                continue
            if drop_hyphen and gi == non_space[li][-1]:
                continue
            expanded = LIGATURES.get(ch, ch)
            for out_ch in expanded:
                text.append(out_ch)
                geom.append((bbox, li))
    # trim trailing space
    while text and text[-1] == " ":
        text.pop()
        geom.pop()
    return "".join(text), geom


def resolve_color(value, default="yellow"):
    if value is None:
        value = default
    if isinstance(value, str):
        key = value.strip().lower()
        if key in COLORS:
            return COLORS[key], key
        if re.fullmatch(r"#[0-9a-fA-F]{6}", key):
            return (int(key[1:3], 16) / 255, int(key[3:5], 16) / 255, int(key[5:7], 16) / 255), key
    if isinstance(value, (list, tuple)) and len(value) == 3:
        rgb = tuple(float(v) for v in value)
        if all(0 <= v <= 1 for v in rgb):
            return rgb, "custom"
    raise ValueError(f"invalid colour: {value!r}")


def find_span(text: str, geom, start_q: str, end_q: str | None):
    s = text.find(start_q)
    if s < 0:
        return None, "start not found"
    if end_q:
        e_at = text.find(end_q, s + 1)
        if e_at < 0:
            return None, "end not found after start"
        e = e_at + len(end_q)
    else:
        e = s + len(start_q)
    rects_by_line = {}
    for idx in range(s, e):
        g = geom[idx]
        if g is None:
            continue
        bbox, li = g
        r = rects_by_line.get(li)
        if r is None:
            rects_by_line[li] = pymupdf.Rect(bbox)
        else:
            rects_by_line[li] = r | pymupdf.Rect(bbox)
    rects = [r for r in rects_by_line.values() if r.width > 0 and r.height > 0]
    if not rects:
        return None, "matched text has no geometry"
    return {"rects": rects, "selected": text[s:e]}, None


def load_specs(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        specs = data.get("annotations", [])
    else:
        specs = data
    if not isinstance(specs, list):
        raise ValueError("specs must be a list or an object with an 'annotations' list")
    return specs


def default_output(pdf: Path) -> Path:
    stem = pdf.stem
    if stem.endswith("-anotado"):
        stem = stem[: -len("-anotado")]
    return pdf.parent / "rev" / f"{stem}-anotado.pdf"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("specs", type=Path)
    ap.add_argument("--out", type=Path, help="output PDF (default: <pdf-dir>/rev/<stem>-anotado.pdf)")
    ap.add_argument("--force", action="store_true", help="overwrite an existing output PDF")
    ap.add_argument("--author", default="Revisión", help="annotation author shown in the PDF")
    ap.add_argument("--legend", help="add this text as a sticky note at the top right of page 1")
    args = ap.parse_args()

    pdf = args.pdf.expanduser().resolve()
    if not pdf.is_file():
        sys.exit(f"error: PDF not found: {pdf}")
    specs_path = args.specs.expanduser().resolve()
    if not specs_path.is_file():
        sys.exit(f"error: specs not found: {specs_path}")
    out = args.out.expanduser().resolve() if args.out else default_output(pdf)
    if out == pdf:
        sys.exit("error: output path equals input PDF; choose another --out")
    if out.exists() and not args.force:
        sys.exit(f"error: output already exists: {out} (use another name or --force)")
    rev_dir = pdf.parent / "rev"
    rev_created = False
    if not rev_dir.exists():
        rev_created = True

    try:
        specs = load_specs(specs_path)
    except Exception as exc:
        sys.exit(f"error: cannot read specs: {exc}")

    doc = pymupdf.open(str(pdf))
    page_cache: dict[tuple[int, str], tuple[str, list]] = {}
    failures: list[dict] = []
    applied: list[dict] = []

    def variant(page_index: int, mode: str):
        key = (page_index, mode)
        if key not in page_cache:
            page_cache[key] = build_variant(page_lines(doc[page_index]), mode)
        return page_cache[key]

    for n, spec in enumerate(specs, 1):
        sid = str(spec.get("id") or f"#{n}")
        page_no = spec.get("page")
        comment = str(spec.get("comment") or "").strip()
        kind = spec.get("type", "highlight")
        if not isinstance(page_no, int) or not (1 <= page_no <= doc.page_count):
            failures.append({"id": sid, "reason": f"invalid page: {page_no!r}"})
            continue
        if not comment:
            failures.append({"id": sid, "reason": "empty comment"})
            continue
        page = doc[page_no - 1]
        try:
            if kind == "note":
                fx = float(spec.get("x", 0.985))
                fy = float(spec.get("y", 0.02))
                point = pymupdf.Point(fx * page.rect.width, fy * page.rect.height)
                annot = page.add_text_annot(point, comment, icon="Comment")
                annot.set_info(content=comment, title=args.author)
                annot.update()
                applied.append({"id": sid, "page": page_no, "type": "note", "comment_chars": len(comment)})
                continue
            if kind != "highlight":
                failures.append({"id": sid, "reason": f"unknown type: {kind!r}"})
                continue
            start = spec.get("start") or spec.get("quote")
            end = spec.get("end") or None
            if not isinstance(start, str) or not start.strip():
                failures.append({"id": sid, "reason": "missing start phrase"})
                continue
            color, color_name = resolve_color(spec.get("color"))
            found = None
            last_reason = ""
            forms_start = query_forms(start)
            forms_end = query_forms(end) if end else None
            for mode in ("dehyph", "plain"):
                text, geom = variant(page_no - 1, mode)
                sq = forms_start[mode]
                eq = forms_end[mode] if forms_end else None
                if not sq:
                    continue
                found, last_reason = find_span(text, geom, sq, eq)
                if found:
                    break
            if not found:
                failures.append({
                    "id": sid, "page": page_no,
                    "reason": last_reason or "no match",
                    "start": start[:80], "end": (end or "")[:80],
                })
                continue
            annot = page.add_highlight_annot(found["rects"])
            annot.set_colors(stroke=color)
            annot.set_info(content=comment, title=args.author)
            annot.update()
            applied.append({
                "id": sid, "page": page_no, "type": "highlight", "color": color_name,
                "quads": len(found["rects"]), "selected": clean_space(found["selected"])[:200],
                "comment_chars": len(comment),
            })
        except Exception as exc:  # keep going to report every failure
            failures.append({"id": sid, "page": page_no, "reason": f"{type(exc).__name__}: {exc}"})

    if args.legend:
        page = doc[0]
        point = pymupdf.Point(0.985 * page.rect.width, 0.02 * page.rect.height)
        annot = page.add_text_annot(point, args.legend, icon="Comment")
        annot.set_info(content=args.legend, title=args.author)
        annot.update()

    summary = {
        "pdf": str(pdf),
        "out": str(out),
        "rev_dir_created": rev_created,
        "page_count": doc.page_count,
        "requested": len(specs),
        "applied": len(applied),
        "failed": failures,
        "annotations": applied,
    }
    if failures:
        summary["written"] = False
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        doc.close()
        sys.exit(1)

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    doc.save(str(tmp), garbage=4, deflate=True)
    doc.close()
    os.replace(tmp, out)
    with pymupdf.open(str(out)) as check:
        summary["page_count"] = check.page_count
        summary["written_annotations"] = sum(len(list(p.annots() or [])) for p in check)
    summary["written"] = True
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
