#!/usr/bin/env python3
"""Locate annotation text in LaTeX sources.

Normalises LaTeX to plain words and ranks the best matching line ranges using
fuzzy token matching. Outputs JSON candidates with file, lines, score, snippet.

Example:
    python3 locate_text.py "Cost savings of approximately 32%" --tex MAIN.tex Appendix.tex
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

# Commands whose arguments are identifiers/metadata, not prose.
DROP_WITH_ARGS = [
    r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{[^}]*\}",
    r"\\(?:ref|eqref|autoref|cref|Cref|label|pageref|nameref|citealp|citeauthor|citeyear|parencite|textcite)\*?\{[^}]*\}",
    r"\\begin\{[^}]*\}",
    r"\\end\{[^}]*\}",
    r"\\includegraphics\*?(?:\[[^\]]*\])?\{[^}]*\}",
    r"\\(?:usepackage|documentclass|bibliography|bibliographystyle|url|path|input|include|newcommand|renewcommand|definecolor|setlength|vspace|hspace)\*?(?:\[[^\]]*\])?\{[^}]*\}",
]
DROP_RE = re.compile("|".join(DROP_WITH_ARGS))
HREF_RE = re.compile(r"\\href\{[^}]*\}\{([^}]*)\}")
ACCENT_RE = re.compile(r"\\[\'\"\^~=.]\s*(?:\{([A-Za-z])\}|([A-Za-z]))")
CMD_RE = re.compile(r"\\[A-Za-z@]+\*?")
TOKEN_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+")


def strip_comment(line: str) -> str:
    out = []
    i = 0
    while i < len(line):
        if line[i] == "%":
            backslashes = 0
            j = i - 1
            while j >= 0 and line[j] == "\\":
                backslashes += 1
                j -= 1
            if backslashes % 2 == 0:
                break
        out.append(line[i])
        i += 1
    return "".join(out)


def normalise(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = strip_comment(text)
    text = HREF_RE.sub(r" \1 ", text)
    text = DROP_RE.sub(" ", text)
    text = ACCENT_RE.sub(lambda m: m.group(1) or m.group(2), text)
    text = CMD_RE.sub(" ", text)
    for ch in "{}$_^~&\\":
        text = text.replace(ch, "" if ch in "$_^{}$" else " ")
    text = re.sub(r"-\s+(?=[a-z])", "", text)
    return text


def tokens_with_lines(lines: list[str], base_line: int = 1) -> list[tuple[str, int]]:
    tokens: list[tuple[str, int]] = []
    for offset, raw in enumerate(lines):
        clean = normalise(raw)
        for match in TOKEN_RE.finditer(clean):
            tokens.append((match.group(0).lower(), base_line + offset))
    return tokens


def query_tokens(query: str) -> list[str]:
    text = unicodedata.normalize("NFKC", query)
    text = re.sub(r"(?<=[A-Za-z])-\s+(?=[a-z])", "", text)
    return [m.group(0).lower() for m in TOKEN_RE.finditer(text)]


def find_candidates(path: Path, query: list[str], top: int, min_score: float) -> list[dict]:
    raw_text = path.read_text(errors="replace")
    raw_lines = raw_text.splitlines()
    tokens = tokens_with_lines(raw_lines)
    if not tokens or not query:
        return []
    n = len(query)
    sizes = {n}
    if n >= 4:
        sizes.add(n + 2)
        sizes.add(max(2, n - 2))
    scored: list[tuple[float, int, int]] = []
    for size in sorted(sizes):
        if size > len(tokens):
            continue
        for i in range(0, len(tokens) - size + 1):
            candidate = [t for t, _ in tokens[i:i + size]]
            score = difflib.SequenceMatcher(None, query, candidate).ratio()
            if score >= min_score:
                scored.append((score, i, size))
    if not scored:
        return []
    scored.sort(key=lambda item: (-item[0], item[1]))
    picked: list[tuple[float, int, int]] = []
    seen_ranges: set[tuple[int, int]] = set()
    for score, i, size in scored:
        start_line = tokens[i][1]
        end_line = tokens[i + size - 1][1]
        if (start_line, end_line) in seen_ranges:
            continue
        if any(abs(i - j) <= max(2, n // 2) for _, j, _ in picked):
            continue
        picked.append((score, i, size))
        seen_ranges.add((start_line, end_line))
        if len(picked) >= top:
            break
    results = []
    for score, i, size in picked:
        start_line = tokens[i][1]
        end_line = tokens[i + size - 1][1]
        snippet_lines = raw_lines[start_line - 1:end_line]
        snippet = "\n".join(snippet_lines)
        if len(snippet) > 500:
            snippet = snippet[:497] + "..."
        results.append({
            "file": str(path),
            "start_line": start_line,
            "end_line": end_line,
            "score": round(score, 3),
            "snippet": snippet,
        })
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Find the LaTeX lines that best match a piece of text.")
    parser.add_argument("query", help="text selected in the annotated PDF")
    parser.add_argument("--tex", nargs="+", required=True, help="LaTeX source files to search")
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--min-score", type=float, default=0.55)
    args = parser.parse_args()

    query = query_tokens(args.query)
    if not query:
        print("[]")
        return
    candidates: list[dict] = []
    for name in args.tex:
        path = Path(name).expanduser()
        if not path.is_file():
            print(f"warning: file not found: {path}", file=sys.stderr)
            continue
        candidates.extend(find_candidates(path, query, args.top, args.min_score))
    candidates.sort(key=lambda c: -c["score"])
    print(json.dumps(candidates[:args.top], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
