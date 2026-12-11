"""Conservative identity matching for citations without an exported title.

Accept only an explicit author/year/journal/volume/page bibliographic locator.
Numbers in scientific prose cannot establish a match. Semicolon-separated
citations are evaluated independently, including citations in saved contexts.
"""
from __future__ import annotations

import html
import re
import unicodedata


def _fold(text: str) -> str:
    text = html.unescape(str(text or ""))
    text = re.sub(r".*?", "", text)
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).casefold()


def _words(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", _fold(text)))


# Explicit, familiar journal abbreviations only; never use a general fuzzy
# journal-title match when the citation does not supply a paper title.
_JOURNAL_ALIASES = [
    ("Proceedings of the National Academy of Sciences", "Proceedings of the National Academy of Sciences of the United States of America", "PNAS", "Proc Natl Acad Sci USA", "Proc Natl Acad Sci U S A"),
    ("Geochimica et Cosmochimica Acta", "Geochim Cosmochim Acta", "GCA"),
    ("Journal of Molecular Evolution", "J Mol Evol"),
    ("Origins of Life and Evolution of the Biosphere", "Origins of Life and Evolution of Biospheres", "Origins of life and evolution of the biosphere", "Orig Life Evol Biosph"),
    ("Origins of Life", "Orig Life"),
    ("Angewandte Chemie International Edition", "Angew Chem Int Ed"),
    ("Nature Chemistry", "Nat Chem"),
    ("The FEBS Journal", "FEBS Journal", "FEBS J"),
    ("Earth and Planetary Science Letters", "Earth Planet Sci Lett"),
    ("Journal of the American Chemical Society", "J Am Chem Soc", "JACS"),
    ("ACS Central Science", "ACS Cent Sci"),
]


def _journal_patterns(journal: str) -> list[str]:
    normalized = _words(journal)
    names = [journal]
    for group in _JOURNAL_ALIASES:
        if normalized in {_words(name) for name in group}:
            names.extend(group)
    patterns = []
    for name in names:
        words = _words(name).split()
        if words:
            # Punctuation/italics in abbreviated journal titles are harmless.
            patterns.append(r"(?<![a-z0-9])" + r"[\s.*_,-]*".join(map(re.escape, words)) + r"(?![a-z0-9])")
    return list(dict.fromkeys(patterns))


def _candidate_family(candidate: dict) -> str:
    families = candidate.get("author_families", [])
    if families and families[0]:
        return _words(families[0])
    authors = candidate.get("authors", [])
    if not authors:
        return ""
    first = str(authors[0]).strip()
    if not first:
        return ""
    return _words(first.split(",")[0] if "," in first else first.split()[-1])


def _first_author_agrees(row: dict, family: str) -> bool:
    hint = str(row.get("authors_hint") or row.get("author_hint") or "")
    hint = re.sub(r"(?:['’]s)\b", "", hint)
    first_segment = re.split(r";|,|\s+&\s+|\s+and\s+|\s+et\s+al\b", hint, maxsplit=1, flags=re.I)[0]
    first = _words(row.get("first_author", ""))
    if first == family:
        return True
    # Compound surnames may have been shortened by extraction, but require the
    # complete candidate surname at the end of the first cited author's name.
    segment = _words(first_segment)
    return bool(family and segment and (segment == family or segment.endswith(" " + family)))


def _page_parts(value: str) -> tuple[str, str] | None:
    value = _fold(value).strip()
    match = re.fullmatch(r"([a-z]?\d+[a-z]?)\s*(?:[-–—]\s*([a-z]?\d+[a-z]?))?", value)
    return (match.group(1), match.group(2) or "") if match else None


def _expanded_end(start: str, end: str) -> str:
    if start.isdigit() and end.isdigit() and len(end) < len(start):
        number = int(start[:-len(end)] + end)
        if number < int(start):
            number += 10 ** len(end)
        return str(number)
    return end


def _contexts(row: dict):
    seen = set()
    for value in [{"text": row.get("raw_citation", ""), "line": row.get("raw_citation_line", row.get("line_start"))},
                  *row.get("contexts", [])]:
        text = value.get("text", "") if isinstance(value, dict) else str(value)
        if text and text not in seen:
            seen.add(text)
            yield text, value.get("line") if isinstance(value, dict) else None


def locator_evidence(row: dict, candidate: dict) -> dict | None:
    """Return the matched local clause and locator, or None.

    This function is deliberately restricted to titleless citations. It requires
    an exact first-author surname and publication year, a named matching journal,
    and adjacent volume/start-page (or article identifier). A supplied range end
    must agree if the registry supplies one. All fields must coexist in one
    local semicolon-delimited citation clause; attached contexts are not pooled.
    """
    if row.get("title"):
        return None
    family = _candidate_family(candidate)
    year = str(row.get("year") or row.get("year_hint") or "")
    years = {str(value) for value in candidate.get("years", [])}
    years.add(str(candidate.get("year", "")))
    if not family or not _first_author_agrees(row, family) or not re.fullmatch(r"(?:18|19|20)\d{2}", year) or year not in years:
        return None
    volume = str(candidate.get("volume") or "").strip()
    pages = str(candidate.get("pages") or candidate.get("article_number") or candidate.get("article-number") or "").strip()
    parts = _page_parts(pages)
    if not re.fullmatch(r"[A-Za-z]?\d+[A-Za-z]?", volume) or not parts:
        return None
    start_page, end_page = parts
    journal_patterns = _journal_patterns(candidate.get("journal", ""))
    if not journal_patterns:
        return None
    author_pattern = re.compile(r"(?<![a-z])" + r"\s+".join(map(re.escape, family.split())) + r"(?![a-z])")
    volume_page = (r"[\s,*_.:]*?(?:vol(?:ume)?\.?\s*)?" + re.escape(_fold(volume)) +
                   r"(?![a-z0-9])\s*(?:\([^()]{1,15}\))?\s*[, :]\s*(?:pp?\.?\s*)?" +
                   r"(?P<start>" + re.escape(start_page) + r")(?![a-z0-9])" +
                   r"(?:\s*[-–—]\s*(?P<end>[a-z]?\d+[a-z]?))?")
    for text, line in _contexts(row):
        # Semicolons separate the grouped bibliographies in this corpus. Do not
        # borrow the year from one work and locator from the following work.
        for original_clause in re.split(r"[;\n]", text):
            clause = _fold(original_clause).replace("*", "").replace("_", "")
            for author in author_pattern.finditer(clause):
                window = clause[author.start():author.start() + 700]
                for pattern in journal_patterns:
                    for located in re.finditer(pattern + volume_page, window):
                        prefix = window[:located.start()]
                        year_occurrences = list(re.finditer(r"(?<!\d)(?:18|19|20)\d{2}(?!\d)", prefix))
                        target_years = [m for m in year_occurrences if m.group(0) == year]
                        # Only the cited year may occur between author and
                        # journal. More than one distinct year is ambiguous.
                        if not target_years or {m.group(0) for m in year_occurrences} != {year}:
                            continue
                        if target_years[0].start() > 180 or len(prefix) - target_years[-1].end() > 120:
                            continue
                        # Require citation punctuation between the author/year
                        # and journal, not narrative mentioning a later paper.
                        bridge = prefix[target_years[-1].end():]
                        if re.search(r"[a-z]", bridge):
                            continue
                        cited_end = located.group("end") or ""
                        if end_page and cited_end and _expanded_end(start_page, cited_end) != _expanded_end(start_page, end_page):
                            continue
                        return {"clause": original_clause.strip(), "line": line,
                                "first_author": family, "year": year,
                                "journal": candidate.get("journal", ""),
                                "volume": volume, "start_page": start_page,
                                "cited_end_page": cited_end}
    return None


def locator_match(row: dict, candidate: dict) -> bool:
    """Whether a titleless citation has a complete matching locator."""
    return locator_evidence(row, candidate) is not None
