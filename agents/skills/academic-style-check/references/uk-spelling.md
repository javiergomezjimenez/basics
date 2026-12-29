# British English spelling and usage

Use British English consistently in the manuscript prose. The scanner (`scripts/scan_style.py`) proposes candidates; judge each one in context before changing anything.

## Patterns

| Pattern | US | UK | Notes |
|---|---|---|---|
| -ise / -isation | analyze, minimize, optimization | analyse, minimise, optimisation | British English accepts both -ise and -ize (Oxford), but never mix styles. Prefer -ise consistently unless the target journal mandates -ize. |
| -yse | analyze, catalyze, paralyze, hydrolyze | analyse, catalyse, paralyse, hydrolyse | Never -yze in British English. |
| -our | behavior, color, flavor, favor, honor, labor, neighbour, rumor, vapor, tumor | behaviour, colour, flavour, favour, honour, labour, neighbour, rumour, vapour, tumour | Exceptions with -or: author, error, sensor, motor, monitor, editor, professor, factor, vector, sector, tractor, reactor, detector, resistor, transistor, generator, operator, contractor, ancestor, receptor, mirror, interior, exterior, prior, superior, inferior, major, minor, donor, sponsor, vendor, visitor, sailor, tailor. "Honorary" has no u. |
| -re | center, fiber, liter, theater, caliber, maneuver | centre, fibre, litre, theatre, calibre, manoeuvre | Keep "meter" for a measuring instrument (flow meter); "metre" is the unit. |
| -ce / -se | defense, offense, license (noun) | defence, offence, licence (noun) | UK: licence (noun) / license (verb); practice (noun) / practise (verb); "practiced/practicing" -> "practised/practising". |
| doubled l | modeling, modeled, labeling, traveled, canceled, signaling, fueled | modelling, modelled, labelling, travelled, cancelled, signalling, fuelled | UK doubles the l before a suffix when the stress is on the final syllable (or in British usage for these common words). |
| ae / oe | pediatric, fetus, estrogen, encyclopedia, anemia, anesthesia, hemoglobin, leukemia | paediatric, foetus, oestrogen, encyclopaedia, anaemia, anaesthesia, haemoglobin, leukaemia | Keep standard technical names used by the journal or a cited source as written. |
| other | aluminum, gray, aging, artifact, mold, skeptical, plow, jewelry, fulfill, enrollment, skillful | aluminium, grey, ageing, artefact, mould, sceptical, plough, jewellery, fulfil, enrolment, skilful | "Gray" is kept in proper names (Gray code, surname). "Artefact" and "artifact" are both used in UK; prefer "artefact" unless the journal or a technical term dictates otherwise. |

`scripts/scan_style.py` checks the most common forms automatically, including inflections and generic -ize/-ization words (with exceptions such as size, prize, seize, capsize). It also reports mixed US/UK use of the same lemma.

## Do not change

- Quoted text, titles of cited works, reference-list entries, and bibliographic metadata.
- Proper names: institutions (Center, Color, Labor in names), people (Gray), products, software, file names, command-line options, API keys, code, URLs, DOIs.
- Mathematical variables, LaTeX labels/keys/commands, chemical or standard names fixed by a standards body.
- A technical term coined or consistently used with US spelling in the field; if unsure, leave it and flag it rather than changing it.
- A uniform house style requested by the journal (for example -ize). Prefer consistency over dogmatism, and mention mixed styles in the report.

## Usage points worth checking by hand

- "program" for computer software, "programme" for a plan, schedule or broadcast.
- "meter" (instrument) vs "metre" (unit); "practise" (verb) vs "practice" (noun); "license" (verb) vs "licence" (noun).
- "per cent" (two words) is common in UK academic prose; "percent" is also accepted; follow the journal's style and be consistent.
- "towards", "amongst", "whilst" are optional variants; keep the manuscript's existing choice.
- British quotation: single quotes for primary quotations, double inside; punctuation outside the closing quote unless it belongs to the quotation.
- Dates and numbers: follow the journal; do not reformat numbers or units in isolation.
