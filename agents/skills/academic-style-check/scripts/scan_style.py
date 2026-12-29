#!/usr/bin/env python3
"""Deterministic first pass for British English, AI-typical phrasing and style.

Finds candidates; the model judges each one in context. It does not edit files.
Usage:
    python3 scan_style.py FILE_OR_STDIN [...] [--format text|json] [--context]
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Masking: replace non-prose (code, maths, commands, URLs) with spaces while
# keeping length and newlines, so offsets map back to the original lines.
# ---------------------------------------------------------------------------

def blank(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def _sub_blank(pattern: str, text: str, flags: int = 0) -> str:
    return re.sub(pattern, lambda m: blank(m.group(0)), text, flags=flags)


TEX_DROP = [
    r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{[^}]*\}",
    r"\\(?:ref|eqref|autoref|cref|Cref|label|pageref|nameref|citealp|citeauthor|citeyear|parencite|textcite)\*?\{[^}]*\}",
    r"\\includegraphics\*?(?:\[[^\]]*\])?\{[^}]*\}",
    r"\\(?:usepackage|documentclass|bibliography|bibliographystyle|url|path|input|include|newcommand|renewcommand|definecolor|setlength|vspace|hspace)\*?(?:\[[^\]]*\])?\{[^}]*\}",
]
TEX_DROP_RE = re.compile("|".join(TEX_DROP))
TEX_MATH_ENV_RE = re.compile(
    r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?|eqnarray\*?|math|displaymath|array|matrix|pmatrix|bmatrix|vmatrix)\}"
    r".*?\\end\{\1\}",
    re.DOTALL,
)
URL_RE = re.compile(r"(?:https?://|www\.|doi:\s*10\.)\S+|\b10\.\d{4,}/\S+", re.IGNORECASE)


def mask_tex(text: str) -> str:
    s = re.sub(r"(?m)(?<!\\)%.*$", lambda m: blank(m.group(0)), text)
    s = _sub_blank(r"\$\$.*?\$\$", s, re.DOTALL)
    s = _sub_blank(r"\$[^$\n]+\$", s)
    s = _sub_blank(r"\\\[.*?\\\]", s, re.DOTALL)
    s = _sub_blank(r"\\\(.*?\\\)", s)
    s = TEX_MATH_ENV_RE.sub(lambda m: blank(m.group(0)), s)
    s = TEX_DROP_RE.sub(lambda m: blank(m.group(0)), s)
    s = _sub_blank(r"\\href\{[^}]*\}", s)
    s = _sub_blank(r"\\(?:begin|end)\{[^}]*\}", s)
    s = re.sub(r"\\[A-Za-z@]+\*?", lambda m: blank(m.group(0)), s)
    s = _sub_blank(r"\\\\", s)
    s = s.replace("~", " ")
    s = URL_RE.sub(lambda m: blank(m.group(0)), s)
    return s


def mask_md(text: str) -> str:
    s = text
    if s.startswith("---\n"):
        end = s.find("\n---", 4)
        if end != -1:
            end = s.find("\n", end + 4)
            end = len(s) if end == -1 else end
            s = blank(s[:end]) + s[end:]
    s = _sub_blank(r"(?ms)^```.*?^```[^\n]*$", s)
    s = _sub_blank(r"(?ms)^~~~.*?^~~~[^\n]*$", s)
    s = _sub_blank(r"`[^`\n]+`", s)
    s = _sub_blank(r"<!--.*?-->", s, re.DOTALL)
    s = _sub_blank(r"%%.*?%%", s, re.DOTALL)
    s = _sub_blank(r"\$\$.*?\$\$", s, re.DOTALL)
    s = _sub_blank(r"\$[^$\n]+\$", s)
    s = _sub_blank(r"\]\([^)\n]*\)", s)
    s = _sub_blank(r"<[^>\n]+>", s)
    s = URL_RE.sub(lambda m: blank(m.group(0)), s)
    return s


def mask_plain(text: str) -> str:
    return URL_RE.sub(lambda m: blank(m.group(0)), text)


# ---------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------

AI_RULES: list[tuple[str, str]] = [
    (r"\bdelve(?:s|d|ing)?\b", "use examine/analyse/explore or start directly"),
    (r"\bdive(?:s|d|ing)?\s+into\b", "examine or start directly"),
    (r"\bleverag(?:e|es|ed|ing)\b", "use/exploit (keep for financial leverage)"),
    (r"\bholistic(?:ally)?\b", "specify the scope; keep only if it means whole-system"),
    (r"\bseamless(?:ly)?\b", "state what works without friction"),
    (r"\bcutting[- ]edge\b", "latest/advanced, or name the feature"),
    (r"\bgroundbreaking\b", "state the contribution"),
    (r"\btransformative\b", "state what changed"),
    (r"\brevolutioni[sz](?:e|es|ed|ing|ary)\b", "state what changed"),
    (r"\bgame[- ]chang(?:er|ers|ing)\b", "state the concrete effect"),
    (r"\bworld[- ]class\b", "remove or quantify"),
    (r"\bunparalleled\b", "remove or justify"),
    (r"\bparamount\b", "essential/important, or be specific"),
    (r"\bmeticulous(?:ly)?\b", "careful(ly), or give details"),
    (r"\bmultifaceted\b", "specify the aspects"),
    (r"\btapestry\b", "remove"),
    (r"\bin the realm of\b", "in/for"),
    (r"\bmyriad\b", "many/several"),
    (r"\b(?:a )?plethora of\b", "many/several"),
    (r"\bembark(?:s|ed|ing)?\s+(?:on|upon)\b", "start"),
    (r"\bfoster(?:s|ed|ing)?\b", "support/encourage/promote"),
    (r"\bempower(?:s|ed|ing)?\b", "enable/allow"),
    (r"\bshowcas(?:e|es|ed|ing)\b", "present/show"),
    (r"\bunderscor(?:e|es|ed|ing)\b", "show; consider stating directly"),
    (r"\billuminat(?:e|es|ed|ing)\b", "explain/clarify"),
    (r"\belucidat(?:e|es|ed|ing)\b", "explain"),
    (r"\bbolster(?:s|ed|ing)?\b", "support/strengthen"),
    (r"\bstreamlin(?:e|es|ed|ing)\b", "simplify"),
    (r"\bharness(?:es|ed|ing)?\b", "use/exploit"),
    (r"\bunlock(?:s|ed|ing)?\b", "enable/allow, or state the gain"),
    (r"\bunveil(?:s|ed|ing)?\b", "present/show"),
    (r"\bspearhead(?:s|ed|ing)?\b", "lead"),
    (r"\bplays? a (?:crucial|pivotal|vital|key|significant|critical|decisive) role\b", "state the actual function"),
    (r"\b(?:serves?|stands?) as a testament\b|\ba testament to\b", "shows/demonstrates"),
    (r"\bsheds? (?:new )?light on\b", "clarifies/reveals"),
    (r"\bpaves? the way for\b", "enables/prepares"),
    (r"\bopens? (?:up )?(?:new )?(?:avenues|possibilities|horizons)\b", "state the specific opportunity"),
    (r"\bprovides? a (?:detailed|thorough) (?:overview|understanding|analysis) of\b", "reviews/analyses/describes"),
    (r"\ba double[- ]edged sword\b", "state the trade-off"),
    (r"\bit is (?:important|crucial|essential|vital|interesting|noteworthy) to (?:note|mention|highlight|emphasi[sz]e|remember|consider|understand) that\b", "state the point directly"),
    (r"\bit is worth (?:noting|mentioning) that\b", "state the point directly"),
    (r"\bit (?:should|must) be noted that\b", "state the point directly"),
    (r"\bit can be seen that\b", "state the point directly"),
    (r"\bneedless to say\b|\bit goes without saying\b", "remove"),
    (r"\bin today's (?:fast[- ]paced|rapidly evolving|digital|modern|ever[- ]changing) world\b", "remove; state the context"),
    (r"\bhas (?:gained|attracted) (?:significant|considerable|increasing|growing) attention\b", "name who studied it and why, or cite"),
    (r"\bin the landscape of\b|\bthe landscape of\b", "in/for; name the field"),
    (r"\bwhen it comes to\b", "for/in/regarding"),
    (r"\bat the end of the day\b|\bin a nutshell\b|\bthe bottom line is\b", "remove or state the conclusion"),
    (r"\bnot only\b[^.!?\n]{1,80}?\bbut also\b", "check the contrast; often simpler without"),
    (r"\b(?:firstly|secondly|thirdly|fourthly)\b", "first/second/third, or drop numbering"),
    (r"\blast but not least\b|\bfirst and foremost\b", "remove"),
    (r"\bthis is where\b[^.!?\n]{1,40}?\bcomes in\b", "state directly"),
    (r"\bto sum up\b|\ball in all\b|\bin conclusion\b", "use once at the actual conclusion, or remove"),
    (r"\bof paramount importance\b", "essential/important"),
    (r"\bcannot be overstated\b", "state the claim with evidence"),
    (r"\ba growing body of (?:literature|research|work)\b", "name the studies or cite them"),
    (r"\bunprecedented\b", "check: is it literally unprecedented?"),
]
AI_COMPILED = [(re.compile(p, re.IGNORECASE), s) for p, s in AI_RULES]

# Explicit US -> UK spellings (each form listed; lemma groups mixed-use checks).
UK_PAIRS: list[tuple[str, str, str]] = []


def _add_forms(us_base: str, uk_base: str, suffixes: list[str], lemma: str | None = None) -> None:
    for suffix in suffixes:
        UK_PAIRS.append((us_base + suffix, uk_base + suffix, lemma or uk_base))


for suffix in ["", "s", "al", "ally"]:
    UK_PAIRS.append(("behavior" + suffix, "behaviour" + suffix, "behaviour"))
for suffix in ["", "s", "ed", "ing", "ful", "less", "fully"]:
    UK_PAIRS.append(("color" + suffix, "colour" + suffix, "colour"))
for suffix in ["", "s", "ed", "ing", "able", "ably", "ite", "ites"]:
    UK_PAIRS.append(("favor" + suffix, "favour" + suffix, "favour"))
for suffix in ["", "s", "ed", "ing", "ful", "ings"]:
    UK_PAIRS.append(("flavor" + suffix, "flavour" + suffix, "flavour"))
for suffix in ["", "s", "ed", "ing", "able", "ably"]:
    UK_PAIRS.append(("honor" + suffix, "honour" + suffix, "honour"))
for suffix in ["", "s", "ed", "ing"]:
    UK_PAIRS.append(("humor" + suffix, "humour" + suffix, "humour"))
for suffix in ["", "s", "ed", "ing"]:
    UK_PAIRS.append(("labor" + suffix, "labour" + suffix, "labour"))
for suffix in ["", "s", "ed", "ing", "hood", "hoods"]:
    UK_PAIRS.append(("neighbor" + suffix, "neighbour" + suffix, "neighbour"))
for suffix in ["", "s", "ed", "ing"]:
    UK_PAIRS.append(("rumor" + suffix, "rumour" + suffix, "rumour"))
    UK_PAIRS.append(("harbor" + suffix, "harbour" + suffix, "harbour"))
    UK_PAIRS.append(("endeavor" + suffix, "endeavour" + suffix, "endeavour"))
    UK_PAIRS.append(("armor" + suffix, "armour" + suffix, "armour"))
for us, uk, lemma in [
    ("savior", "saviour", "saviour"), ("saviors", "saviours", "saviour"),
    ("splendor", "splendour", "splendour"), ("tumor", "tumour", "tumour"),
    ("tumors", "tumours", "tumour"), ("valor", "valour", "valour"),
    ("vapor", "vapour", "vapour"), ("vapors", "vapours", "vapour"),
    ("vigor", "vigour", "vigour"), ("odor", "odour", "odour"),
    ("odors", "odours", "odour"), ("parlor", "parlour", "parlour"),
    ("parlors", "parlours", "parlour"),
    ("center", "centre", "centre"), ("centers", "centres", "centre"),
    ("centered", "centred", "centre"), ("centering", "centring", "centre"),
    ("fiber", "fibre", "fibre"), ("fibers", "fibres", "fibre"),
    ("liter", "litre", "litre"), ("liters", "litres", "litre"),
    ("theater", "theatre", "theatre"), ("theaters", "theatres", "theatre"),
    ("caliber", "calibre", "calibre"), ("calibers", "calibres", "calibre"),
    ("caliper", "calliper", "calliper"), ("calipers", "callipers", "calliper"),
    ("somber", "sombre", "sombre"), ("specter", "spectre", "spectre"),
    ("specters", "spectres", "spectre"), ("luster", "lustre", "lustre"),
    ("meager", "meagre", "meagre"), ("ocher", "ochre", "ochre"),
    ("saber", "sabre", "sabre"), ("sabers", "sabres", "sabre"),
    ("maneuver", "manoeuvre", "manoeuvre"), ("maneuvers", "manoeuvres", "manoeuvre"),
    ("maneuvered", "manoeuvred", "manoeuvre"), ("maneuvering", "manoeuvring", "manoeuvre"),
    ("defense", "defence", "defence"), ("defenses", "defences", "defence"),
    ("offense", "offence", "offence"), ("offenses", "offences", "offence"),
    ("practiced", "practised", "practise"), ("practicing", "practising", "practise"),
    ("modeling", "modelling", "model"), ("modeled", "modelled", "model"),
    ("modeler", "modeller", "model"), ("modelers", "modellers", "model"),
    ("labeling", "labelling", "label"), ("labeled", "labelled", "label"),
    ("labeler", "labeller", "label"), ("labelers", "labellers", "label"),
    ("traveling", "travelling", "travel"), ("traveled", "travelled", "travel"),
    ("traveler", "traveller", "travel"), ("travelers", "travellers", "travel"),
    ("canceled", "cancelled", "cancel"), ("canceling", "cancelling", "cancel"),
    ("cancelation", "cancellation", "cancel"), ("cancelations", "cancellations", "cancel"),
    ("signaling", "signalling", "signal"), ("signaled", "signalled", "signal"),
    ("signaler", "signaller", "signal"), ("signalers", "signallers", "signal"),
    ("fueled", "fuelled", "fuel"), ("fueling", "fuelling", "fuel"),
    ("leveled", "levelled", "level"), ("leveling", "levelling", "level"),
    ("tunneled", "tunnelled", "tunnel"), ("tunneling", "tunnelling", "tunnel"),
    ("counseled", "counselled", "counsel"), ("counseling", "counselling", "counsel"),
    ("counselor", "counsellor", "counsel"), ("counselors", "counsellors", "counsel"),
    ("jewelry", "jewellery", "jewellery"), ("jeweler", "jeweller", "jeweller"),
    ("jewelers", "jewellers", "jeweller"),
    ("marvelous", "marvellous", "marvel"), ("marvelously", "marvellously", "marvel"),
    ("quarreled", "quarrelled", "quarrel"), ("quarreling", "quarrelling", "quarrel"),
    ("fulfill", "fulfil", "fulfil"), ("fulfills", "fulfils", "fulfil"),
    ("fulfillment", "fulfilment", "fulfil"), ("fulfillments", "fulfilments", "fulfil"),
    ("enroll", "enrol", "enrol"), ("enrolls", "enrols", "enrol"),
    ("enrollment", "enrolment", "enrol"), ("enrollments", "enrolments", "enrol"),
    ("skillful", "skilful", "skilful"), ("skillfully", "skilfully", "skilful"),
    ("willful", "wilful", "wilful"), ("willfully", "wilfully", "wilful"),
    ("installment", "instalment", "instalment"), ("installments", "instalments", "instalment"),
    ("woolen", "woollen", "woollen"),
    ("analyze", "analyse", "analyse"), ("analyzes", "analyses", "analyse"),
    ("analyzed", "analysed", "analyse"), ("analyzing", "analysing", "analyse"),
    ("analyzer", "analyser", "analyse"), ("analyzers", "analysers", "analyse"),
    ("catalyze", "catalyse", "catalyse"), ("catalyzes", "catalyses", "catalyse"),
    ("catalyzed", "catalysed", "catalyse"), ("catalyzing", "catalysing", "catalyse"),
    ("paralyze", "paralyse", "paralyse"), ("paralyzes", "paralyses", "paralyse"),
    ("paralyzed", "paralysed", "paralyse"), ("paralyzing", "paralysing", "paralyse"),
    ("hydrolyze", "hydrolyse", "hydrolyse"), ("hydrolyzes", "hydrolyses", "hydrolyse"),
    ("hydrolyzed", "hydrolysed", "hydrolyse"), ("hydrolyzing", "hydrolysing", "hydrolyse"),
    ("catalog", "catalogue", "catalogue"), ("catalogs", "catalogues", "catalogue"),
    ("cataloged", "catalogued", "catalogue"), ("cataloging", "cataloguing", "catalogue"),
    ("dialog", "dialogue", "dialogue"), ("dialogs", "dialogues", "dialogue"),
    ("analog", "analogue", "analogue"), ("analogs", "analogues", "analogue"),
    ("monolog", "monologue", "monologue"), ("epilog", "epilogue", "epilogue"),
    ("aluminum", "aluminium", "aluminium"),
    ("gray", "grey", "grey"), ("grays", "greys", "grey"), ("grayish", "greyish", "grey"),
    ("aging", "ageing", "ageing"),
    ("artifact", "artefact", "artefact"), ("artifacts", "artefacts", "artefact"),
    ("mold", "mould", "mould"), ("molds", "moulds", "mould"),
    ("molded", "moulded", "mould"), ("molding", "moulding", "mould"),
    ("smolder", "smoulder", "smoulder"), ("smolders", "smoulders", "smoulder"),
    ("smoldered", "smouldered", "smoulder"), ("smoldering", "smouldering", "smoulder"),
    ("skeptic", "sceptic", "sceptic"), ("skeptics", "sceptics", "sceptic"),
    ("skeptical", "sceptical", "sceptic"), ("skeptically", "sceptically", "sceptic"),
    ("skepticism", "scepticism", "sceptic"),
    ("pediatric", "paediatric", "paediatric"), ("pediatrics", "paediatrics", "paediatric"),
    ("pediatrician", "paediatrician", "paediatric"), ("pediatricians", "paediatricians", "paediatric"),
    ("orthopedic", "orthopaedic", "orthopaedic"), ("orthopedics", "orthopaedics", "orthopaedic"),
    ("archeology", "archaeology", "archaeology"), ("archeological", "archaeological", "archaeology"),
    ("archeologist", "archaeologist", "archaeology"), ("archeologists", "archaeologists", "archaeology"),
    ("fetus", "foetus", "foetus"), ("fetuses", "foetuses", "foetus"),
    ("estrogen", "oestrogen", "oestrogen"),
    ("encyclopedia", "encyclopaedia", "encyclopaedia"), ("encyclopedias", "encyclopaedias", "encyclopaedia"),
    ("anemia", "anaemia", "anaemia"), ("anesthesia", "anaesthesia", "anaesthesia"),
    ("anesthetic", "anaesthetic", "anaesthetic"), ("anesthetics", "anaesthetics", "anaesthetic"),
    ("diarrhea", "diarrhoea", "diarrhoea"),
    ("gynecology", "gynaecology", "gynaecology"), ("hematology", "haematology", "haematology"),
    ("hemoglobin", "haemoglobin", "haemoglobin"), ("leukemia", "leukaemia", "leukaemia"),
    ("edema", "oedema", "oedema"), ("esophagus", "oesophagus", "oesophagus"),
    ("etiology", "aetiology", "aetiology"), ("celiac", "coeliac", "coeliac"),
    ("homeopathy", "homoeopathy", "homoeopathy"),
    ("plow", "plough", "plough"), ("plows", "ploughs", "plough"),
    ("plowed", "ploughed", "plough"), ("plowing", "ploughing", "plough"),
    ("mustache", "moustache", "moustache"), ("mustaches", "moustaches", "moustache"),
    ("pajamas", "pyjamas", "pyjamas"), ("cozy", "cosy", "cosy"),
    ("donut", "doughnut", "doughnut"), ("donuts", "doughnuts", "doughnut"),
]:
    UK_PAIRS.append((us, uk, lemma))

IZ_EXCEPTIONS = {
    "size", "sizes", "sized", "sizing", "resize", "resizes", "resized", "resizing",
    "oversize", "oversizes", "oversized", "prize", "prizes", "prized", "seize",
    "seizes", "seized", "seizing", "seizure", "seizures", "capsize", "capsizes",
    "capsized", "capsizing", "maize", "assize", "assizes", "baize",
}
IZ_RE = re.compile(r"\b([a-z]{3,})iz(e|es|ed|ing|ation|ations|er|ers|able)\b", re.IGNORECASE)

WORDY_RULES: list[tuple[str, str]] = [
    (r"\bdue to the fact that\b", "because"),
    (r"\bin spite of the fact that\b", "although/despite"),
    (r"\bin order to\b", "to"),
    (r"\bfor the purpose of\b", "to/for"),
    (r"\bwith the exception of\b", "except"),
    (r"\ba large number of\b", "many"),
    (r"\ba small number of\b", "a few"),
    (r"\bthe majority of\b", "most"),
    (r"\bat the present time\b", "now"),
    (r"\bin the event that\b", "if"),
    (r"\bin the near future\b", "soon"),
    (r"\bhas the ability to\b", "can"),
    (r"\bis able to\b", "can"),
    (r"\bmake use of\b", "use"),
    (r"\btake into consideration\b", "consider"),
    (r"\bthe fact that\b", "that (often removable)"),
    (r"\bin the field of\b", "in"),
    (r"\bin terms of\b", "in/for (check context)"),
    (r"\bwith respect to\b", "on/about (check context)"),
    (r"\bas a consequence of\b", "because of"),
    (r"\bfor the reason that\b", "because"),
]
WORDY_COMPILED = [(re.compile(p, re.IGNORECASE), s) for p, s in WORDY_RULES]

REPEATED_WORD_RE = re.compile(
    r"\b(the|a|an|of|to|and|in|is|are|was|were|that|for|with|as|by|on|or|be|this|it|can|may|will|has|have|from|at|which)[ \t]+\1\b",
    re.IGNORECASE,
)
CONTRACTIONS = {
    "don't": "do not", "doesn't": "does not", "didn't": "did not", "isn't": "is not",
    "aren't": "are not", "wasn't": "was not", "weren't": "were not", "won't": "will not",
    "wouldn't": "would not", "can't": "cannot", "couldn't": "could not",
    "shouldn't": "should not", "hasn't": "has not", "haven't": "have not",
    "hadn't": "had not", "we're": "we are", "we've": "we have", "we'll": "we will",
    "we'd": "we would", "it's": "it is", "that's": "that is", "there's": "there is",
    "they're": "they are", "you're": "you are", "i'm": "I am", "i've": "I have",
    "i'll": "I will",
}
CONTRACTION_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(CONTRACTIONS, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)
NOMINAL_RE = re.compile(
    r"\b(perform|performs|performed|performing|conduct|conducts|conducted|conducting|carry out|carries out|carried out|carrying out|provide|provides|provided|providing|make|makes|made|making|give|gives|gave|giving|take|takes|took|taking|offer|offers|offered|offering|achieve|achieves|achieved|achieving)\s+(?:a\s+|an\s+|the\s+)?([a-z]{4,}(?:tion|sion|ment|ance|ence))\b",
    re.IGNORECASE,
)
CONNECTIVE_RE = re.compile(
    r"(?:^|[.!?][\"')\]]?\s+)(Moreover|Furthermore|Additionally|In addition|Notably|Importantly|Consequently|Therefore|Thus|Hence|Overall|In conclusion|To sum up),",
    re.IGNORECASE | re.MULTILINE,
)
SENTENCE_RE = re.compile(r"[^.!?]+(?:[.!?]+|$)", re.MULTILINE)


def pos_to_line(starts: list[int], pos: int) -> tuple[int, int]:
    line = bisect.bisect_right(starts, pos)
    return line, pos - starts[line - 1] + 1


def line_starts(text: str) -> list[int]:
    starts = [0]
    for m in re.finditer("\n", text):
        starts.append(m.end())
    return starts


def tidy_suggestion(original: str, suggestion: str) -> str:
    if original[:1].isupper() and suggestion[:1].islower():
        return suggestion[0].upper() + suggestion[1:]
    return suggestion


def scan_text(text: str, label: str, suffix: str, max_sentence: int, context: bool) -> tuple[list[dict], dict]:
    if suffix == ".tex":
        masked = mask_tex(text)
    elif suffix in (".md", ".markdown"):
        masked = mask_md(text)
    else:
        masked = mask_plain(text)
    original_lines = text.splitlines()
    starts = line_starts(masked)
    findings: list[dict] = []

    def add(pos: int, rule: str, match: str, suggestion: str, extra: str | None = None) -> None:
        line, column = pos_to_line(starts, pos)
        item = {"file": label, "line": line, "column": column, "rule": rule,
                "match": match, "suggestion": suggestion}
        if context and 1 <= line <= len(original_lines):
            item["context"] = original_lines[line - 1].strip()[:200]
        if extra:
            item["note"] = extra
        findings.append(item)

    # AI-typical phrasing
    for regex, suggestion in AI_COMPILED:
        for m in regex.finditer(masked):
            add(m.start(), "ai.phrase", re.sub(r"\s+", " ", m.group(0)), suggestion)

    # US spellings (explicit words)
    uk_seen: dict[str, tuple[int, str]] = {}
    us_seen: dict[str, tuple[int, str, str]] = {}
    word_cache: dict[str, re.Pattern] = {}

    def word_re(word: str) -> re.Pattern:
        if word not in word_cache:
            word_cache[word] = re.compile(r"(?<![A-Za-z])" + re.escape(word) + r"(?![A-Za-z])", re.IGNORECASE)
        return word_cache[word]

    for us_word, uk_word, lemma in UK_PAIRS:
        for m in word_re(us_word).finditer(masked):
            if us_word == "mustache":
                continue
            add(m.start(), "uk.spelling", m.group(0), f'use "{tidy_suggestion(m.group(0), uk_word)}"')
            us_seen.setdefault(lemma, (m.start(), m.group(0), uk_word))
        for m in word_re(uk_word).finditer(masked):
            if uk_word.lower() != us_word.lower():
                uk_seen.setdefault(lemma, (m.start(), m.group(0)))
    # Generic -ize forms (except words where z is correct in British English)
    for m in IZ_RE.finditer(masked):
        word = m.group(0)
        if word.lower() in IZ_EXCEPTIONS:
            continue
        suggestion = m.group(1) + "is" + m.group(2)
        add(m.start(), "uk.spelling", word, f'use "{suggestion}" (prefer -ise consistently)',
            "auto -ise/-isation suggestion; check exceptions")
    # Mixed UK/US usage per lemma
    for lemma, (pos, us_word, uk_word) in us_seen.items():
        if lemma in uk_seen:
            add(pos, "uk.mixed", f"{us_word} / {uk_seen[lemma][1]}",
                "mixed US and UK spellings; use the UK form consistently")

    # Repeated words
    for m in REPEATED_WORD_RE.finditer(masked):
        add(m.start(), "style.repeated-word", m.group(0), f'remove the repeated "{m.group(1)}"')

    # Contractions
    for m in CONTRACTION_RE.finditer(masked):
        key = m.group(0).lower()
        add(m.start(), "style.contraction", m.group(0), f'use "{CONTRACTIONS[key]}" in formal prose')

    # Wordy phrases
    for regex, suggestion in WORDY_COMPILED:
        for m in regex.finditer(masked):
            add(m.start(), "style.wordy", re.sub(r"\s+", " ", m.group(0)), suggestion)

    # Nominalisations
    for m in NOMINAL_RE.finditer(masked):
        add(m.start(), "style.nominalization", m.group(0),
            "consider the direct verb (e.g. 'perform an analysis' -> 'analyse')")

    # Long sentences
    for m in SENTENCE_RE.finditer(masked):
        chunk = m.group(0)
        words = re.findall(r"\b[\w'-]+\b", chunk)
        if len(words) > max_sentence:
            lead = len(chunk) - len(chunk.lstrip())
            add(m.start() + lead, "style.long-sentence", f"{len(words)} words",
                f"shorten or split (over {max_sentence} words)")

    # Repeated sentence-opening connectives and em-dash density (per file)
    words_total = len(re.findall(r"\b\w+\b", masked)) or 1
    counts: dict[str, list[int]] = {}
    for m in CONNECTIVE_RE.finditer(masked):
        key = m.group(1).lower()
        counts.setdefault(key, []).append(m.start(1))
    for key, positions in counts.items():
        rate = len(positions) / words_total * 1000
        if len(positions) >= 4 and rate >= 2.0:
            add(positions[0], "style.connective", f"{key} x{len(positions)}",
                "sentence-opening connective repeated; vary or remove")
    dashes = [m.start() for m in re.finditer(r"---|—", masked)]
    if len(dashes) >= 4 and len(dashes) / words_total * 1000 >= 2.0:
        add(dashes[0], "style.em-dash", f"{len(dashes)} em dashes",
            "em dashes are frequent; prefer commas, colons or full stops")

    findings.sort(key=lambda f: (f["line"], f["column"], f["rule"]))
    return findings, {"words": words_total}


def main() -> None:
    parser = argparse.ArgumentParser(description="Scan prose for UK spelling, AI-typical phrasing and style candidates.")
    parser.add_argument("paths", nargs="+", help="files to scan; use - for stdin")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--max-sentence", type=int, default=40, help="word count that triggers a long-sentence candidate")
    parser.add_argument("--context", action="store_true", help="include the source line in each finding")
    args = parser.parse_args()

    all_findings: list[dict] = []
    by_rule: dict[str, int] = {}
    files_scanned = 0
    for name in args.paths:
        if name == "-":
            text = sys.stdin.read()
            label, suffix = "<stdin>", ""
        else:
            path = Path(name).expanduser()
            if not path.is_file():
                print(f"warning: file not found: {path}", file=sys.stderr)
                continue
            text = path.read_text(errors="replace")
            label, suffix = str(path), path.suffix.lower()
        findings, _ = scan_text(text, label, suffix, args.max_sentence, args.context)
        files_scanned += 1
        all_findings.extend(findings)
        for f in findings:
            by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1

    if args.format == "json":
        print(json.dumps({"files": files_scanned, "findings": all_findings, "summary": by_rule},
                         ensure_ascii=False, indent=1))
        return
    for f in all_findings:
        line = f'{f["file"]}:{f["line"]}:{f["column"]}: [{f["rule"]}] "{f["match"]}" -> {f["suggestion"]}'
        if f.get("note"):
            line += f' ({f["note"]})'
        if f.get("context"):
            line += f'  | {f["context"]}'
        print(line)
    summary = ", ".join(f"{k} {v}" for k, v in sorted(by_rule.items())) or "none"
    print(f"-- {len(all_findings)} findings in {files_scanned} file(s): {summary}")


if __name__ == "__main__":
    main()
