"""Deterministic, provenance-preserving extraction of the two deep-research corpora.

No network calls or model calls are made. Opaque search markers are deliberately
kept separate from bibliographic candidates: their targets were not exported.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

REPORT_DIRS = {"deep_research_GPT6": "GPT6", "deep_research_ClaudeOpus5.5": "ClaudeOpus5.5"}
YEAR = re.compile(r"\b((?:18|19|20)\d{2})\b")
TOKEN = re.compile(r"turn\d+(?:search|view)\d+")
URL = re.compile(r"https?://[^\s<>\[\]]+")
DOI = re.compile(r"10\.\d{4,9}/[^\s<>\[\]\"“”]+", re.I)
QUOTE = re.compile(r"[“\"]([^”\"\n]{12,})[”\"]")
HEADING = re.compile(r"^#{1,6}\s+(.+)")
BIB_HEADING = re.compile(r"(?:primary literature|literature cited|references|bibliography|sources)", re.I)
WORD = r"(?:(?:[A-Z]\.)+(?:-[A-Z]\.)?|(?:d['’])?[A-ZÀ-ÖØ-ÞĀ-Ž][^\W\d_]+(?:[-’'][^\W\d_]+)*)"
PERSON = rf"{WORD}(?:[ \t]+{WORD}){{0,4}}"
NAME_GROUP = re.compile(rf"{PERSON}(?:(?:(?:,|;)\s*(?:(?:and|&)\s+)?|\s+(?:and|&)\s+){PERSON})*(?:\s+(?:et al\.?|and (?:co-workers|colleagues|collaborators)))?(?:['’]s)?")
STOP_NAMES = set("A An The In This That These Those It Its No For From By At As On Of With Without However Conversely Similarly Nevertheless Nature Science Scientific Reports Chemistry Chemical Communications Journal Origins Life Earth Solar System Proceedings National Academy Sciences PNAS RNA DNA CO CO₂ HCN NH₃ H₂ UV H₂O Fe Ni ZnS DOI Table Figure CH₄ N₂ N₂O CH₂ CO₂ Nature Astronomy Planetary Astrobiology ACS Chem Key Primary Literature October September November December January February March April May June July August Experimental Prebiotic Synthesis Hydrothermal Amino Glycine Alanine Aspartate Serine Valine Histidine Arginine Cysteine Lysine Tryptophan Leucine Isoleucine Methionine Threonine Tyrosine Glutamate Glutamine Asparagine Proline Subsequent Bennu Modern Quantitative Much More Second First Third Fourth Important Notably Finally Although Together Independent Independent".split())
STOP_NAMES.update("Arg Asp FeS Strecker Strecker-like Asp-positive Acetylene Fischer Electric-discharge Trp-specific Society Bergs Heterogeneous Tropsch-like Stoichiometric Common Yet Because Yes There Analytically Neither Their Accordingly Both Tropsch HCN-rich Reported Aerosol Proposed S-rich Explicit Japan Biospheres Mechanistically Tropsch-type Likewise Moreover Tetrahedron Letters Murchison L-serine Miller–Urey H₂S-rich High Inorganic Geochemistry Biogeochemistry Theoretical Therefore Additionally Despite Although Experimental Conditions Protein Possible Production Ancient Precursors Cysteine-Persulfide".split())


def normalize(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower())


def _clean_url(value: str) -> str:
    value = html.unescape(value).rstrip(".,;>")
    while value.endswith(")") and value.count(")") > value.count("("):
        value = value[:-1]
    return value


def _clean_doi(value: str) -> str:
    doi = value.rstrip(".,;:]*")
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1]
    doi = re.sub(r"(?:/abstract|/full|/pdf|\.pdf)(?:[?#].*)?$", "", doi, flags=re.I)
    doi = doi.split("?")[0].split("#")[0]
    # A DOI embedded in a URL query ends before the next parameter.
    # Preserve ampersands not followed by a parameter assignment.
    doi = re.split(r"&(?=[A-Za-z_][\w.-]*=|=)", doi, maxsplit=1)[0]
    return doi.lower()


def identifiers(text: str) -> tuple[list[str], list[str]]:
    urls = list(dict.fromkeys(_clean_url(m.group()) for m in URL.finditer(text)))
    # bioRxiv/medRxiv append a transport version (v1, v4.full, etc.) to
    # the DOI in content URLs. These are not part of the registered DOI.
    # Restrict this rule to those hosts: ResearchSquare /v1 is a real
    # versioned DOI suffix, and bare DOI strings must not be rewritten.
    transport_dois = {}
    preprint_hosts = {"biorxiv.org", "www.biorxiv.org", "medrxiv.org", "www.medrxiv.org"}
    for url in urls:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower()
        if host in preprint_hosts:
            for match in DOI.finditer(unquote(parsed.path)):
                captured = _clean_doi(match.group())
                transport_dois[captured] = re.sub(r"(?:v\d+(?:\.full|\.abstract)?|\.full|\.abstract)$", "", captured)
        elif host in {"frontiersin.org", "www.frontiersin.org"}:
            for match in DOI.finditer(unquote(parsed.path)):
                captured = _clean_doi(match.group())
                transport_dois[captured] = re.sub(r"/xml/nlm$", "", captured)
    dois = []
    for match in DOI.finditer(unquote(html.unescape(text))):
        doi = _clean_doi(match.group())
        doi = transport_dois.get(doi, doi)
        if doi not in dois:
            dois.append(doi)
    return urls, dois


def _plain(text: str) -> str:
    return re.sub(r"[|*_]", "", text).strip()


def _surname(name: str) -> str:
    first = re.split(r",|\band\b|\bet al\b|&", name)[0].strip()
    first = re.sub(r"['’]s$", "", first)
    bits = first.split()
    return bits[-1].rstrip(".") if bits else ""


def _author_before(text: str, year_start: int) -> str:
    # Italic runs conventionally hold journals; bold runs often hold names.
    prefix = text[max(0, year_start - 500):year_start]
    prefix = re.sub(r"(?<!\*)\*(?!\*)([^*]+)\*(?!\*)", " ", prefix)
    prefix = prefix.replace("**", "")
    prefix = re.sub(r"\b(?:Likewise|Moreover|Similarly),\s*", "", prefix)
    candidates = []
    for match in NAME_GROUP.finditer(prefix):
        name = match.group().strip()
        surname = _surname(name)
        if surname not in STOP_NAMES and len(surname) > 1 and not surname.isupper():
            candidates.append((match.start(), match.end(), name))
    if not candidates:
        return ""
    start, end, name = candidates[-1]
    tail = prefix[end:]
    # Reject a year far away from the most recent named author.
    if len(tail) > 110 or YEAR.search(tail) or re.search(r"[.!?]\s+[A-Z]", tail):
        return ""
    return name


def _entry(model: str, report: str, line: int, raw: str, kind: str, **kwargs) -> dict:
    urls, dois = identifiers(raw)
    return {"reference_id": "", "model": model, "report": report,
            "line_start": line, "line_end": line, "raw_citation_line": line, "raw_citation": raw,
            "extraction_kind": kind, "source_ids": list(dict.fromkeys(TOKEN.findall(raw))),
            "urls": urls, "dois": dois, "title": "", "authors_hint": "", "year": "",
            "contexts": [{"line": line, "text": raw}], **kwargs}


def _bibliographic_candidates(lines: list[str], model: str, report: str) -> list[dict]:
    rows = []
    bibliography = False
    for i, line in enumerate(lines, 1):
        heading = HEADING.match(line)
        if heading:
            bibliography = bool(BIB_HEADING.search(heading.group(1)))
            continue
        if not line.strip():
            continue
        if bibliography:
            quotes = list(QUOTE.finditer(line))
            if quotes:
                previous_end = 0
                for q in quotes:
                    prefix = line[previous_end:q.start()]
                    years = [y for y in YEAR.finditer(prefix) if int(y.group(1)) <= 2026]
                    if not years:
                        continue
                    y = years[-1]
                    authors = _author_before(prefix, y.start())
                    title = q.group(1).strip(" .,")
                    # Each quoted title in grouped bibliography paragraphs is a separate work.
                    end = quotes[quotes.index(q)+1].start() if quotes.index(q)+1<len(quotes) else len(line)
                    raw = line
                    rows.append(_entry(model, report, i, raw, "bibliography", title=title,
                                       authors_hint=authors, year=y.group(1)))
                    previous_end = q.end()
            elif YEAR.search(line) and not line.startswith("|---"):
                for y in YEAR.finditer(line):
                    if int(y.group(1)) > 2026:
                        continue
                    authors = _author_before(line, y.start())
                    if authors:
                        rows.append(_entry(model, report, i, line, "bibliography_unstructured",
                                           authors_hint=authors, year=y.group(1)))
        else:
            for y in YEAR.finditer(line):
                if int(y.group(1)) > 2026:
                    continue
                authors = _author_before(line, y.start())
                if authors:
                    rows.append(_entry(model, report, i, line, "author_year",
                                       authors_hint=authors, year=y.group(1)))
    return rows


def _merge_candidates(rows: list[dict]) -> list[dict]:
    # Prefer explicit titles. Author/year alone can be ambiguous; do not collapse
    # distinct explicit titles sharing the same author/year.
    ordered = sorted(rows, key=lambda r: (not bool(r["title"]), r["line_start"]))
    result, title_map, author_map = [], {}, {}
    for row in ordered:
        title_key = normalize(row["title"])
        author_key = (normalize(_surname(row["authors_hint"])), row["year"])
        if title_key and title_key in title_map:
            target = title_map[title_key]
        elif not title_key and author_key[0] and len(author_map.get(author_key, [])) == 1:
            target = author_map[author_key][0]
        else:
            target = row
            result.append(target)
            if title_key:
                title_map[title_key] = target
            if author_key[0]:
                author_map.setdefault(author_key, []).append(target)
        if target is not row:
            for context in row["contexts"]:
                if context not in target["contexts"]:
                    target["contexts"].append(context)
            target["line_start"] = min(target["line_start"], row["line_start"])
            target["line_end"] = max(target["line_end"], row["line_end"])
            for key in ("urls", "dois", "source_ids"):
                target[key] = list(dict.fromkeys(target[key] + row[key]))
    return sorted(result, key=lambda r: (r["line_start"], r["title"], r["authors_hint"]))


def _apply_review(rows: list[dict], path: Path, lines: list[str], model: str, report: str) -> list[dict]:
    """Replay source-checked exceptions; fail if their source snapshot changed."""
    review_path = Path(__file__).with_name("extraction_review.json")
    if not review_path.exists():
        return rows
    review = json.loads(review_path.read_text())["reports"].get(path.name)
    if not review:
        return rows
    if hashlib.sha256(path.read_bytes()).hexdigest() != review["sha256"]:
        raise ValueError(f"Extraction annotations are stale for {path}; review extraction_review.json")
    for change in review["changes"]:
        action = change["action"]
        if action == "exclude":
            rows = [r for r in rows if not (normalize(_surname(r["authors_hint"])) == normalize(change["first_author"]) and r["year"] == change["year"])]
        elif action == "update":
            for row in rows:
                if change["title_contains"] in row["title"]:
                    row["authors_hint"] = change["authors_hint"]
                    row["extraction_review_note"] = change["reason"]
        elif action == "add":
            line = change["line"]
            if lines[line - 1] != change["expected_text"]:
                raise ValueError(f"Extraction annotation text mismatch at {path}:{line}")
            rows.append(_entry(model, report, line, lines[line - 1], change["extraction_kind"],
                               authors_hint=change["authors_hint"], year=change["year"],
                               title=change["title"], extraction_review_note=change["reason"]))
        else:
            raise ValueError(f"Unknown extraction annotation action: {action}")
    return rows


def extract_report(path: Path, model: str | None = None, root: Path | None = None) -> list[dict]:
    path = Path(path)
    root = Path(root) if root is not None else path.parent.parent.parent
    model = model or REPORT_DIRS.get(path.parent.name, path.parent.name)
    try:
        report = path.relative_to(root).as_posix()
    except ValueError:
        report = path.name
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    rows = []
    if model == "ClaudeOpus5.5":
        in_sources = False
        for i, line in enumerate(lines, 1):
            heading = HEADING.match(line)
            if heading:
                in_sources = heading.group(1).strip().lower() == "sources"
                continue
            match = re.match(r"\s*(\d+)\.\s+(.*)", line)
            if in_sources and match:
                raw = match.group(2)
                title_match = re.match(r"\[(.*)\]\(https?://", raw)
                title = title_match.group(1) if title_match else ""
                rows.append(_entry(model, report, i, raw, "numbered_source",
                                   source_number=int(match.group(1)), title=title))
        seen_urls = {u for row in rows for u in row["urls"]}
        # Preserve any extra URL-bearing source outside the exported Sources list.
        for i, line in enumerate(lines, 1):
            urls, _ = identifiers(line)
            missing = [u for u in urls if u not in seen_urls]
            if missing:
                rows.append(_entry(model, report, i, line, "inline_url", urls=missing))
                seen_urls.update(missing)
    else:
        rows = _merge_candidates(_apply_review(_bibliographic_candidates(lines, model, report), path, lines, model, report))
        markers = {}
        for i, line in enumerate(lines, 1):
            for token in dict.fromkeys(TOKEN.findall(line)):
                if token not in markers:
                    markers[token] = _entry(model, report, i, line, "opaque_source", source_ids=[token])
                else:
                    markers[token]["contexts"].append({"line": i, "text": line})
                    markers[token]["line_end"] = i
        rows += list(markers.values())
    for row in rows:
        row["first_author"] = _surname(row["authors_hint"])
        identity = "|".join([report, row["extraction_kind"], str(row.get("source_number", "")),
                             row["title"], row["authors_hint"], str(row["year"]),
                             ",".join(row["source_ids"]) if row["extraction_kind"] == "opaque_source" else "",
                             str(row["line_start"])])
        row["reference_id"] = hashlib.sha256(identity.encode()).hexdigest()[:16]
    return rows


def extract_corpus(root: Path | str) -> list[dict]:
    """Extract root-relative provenance from all .txt files in both report folders."""
    root = Path(root)
    reports = root / "reports" if (root / "reports").is_dir() else root
    rows = []
    for directory, model in REPORT_DIRS.items():
        paths = sorted((reports / directory).glob("*.txt"))
        if not paths:
            raise FileNotFoundError(f"No reports in {reports / directory}")
        for path in paths:
            rows.extend(extract_report(path, model, root))
    return rows

def corpus_coverage(root: Path | str, rows: list[dict] | None = None) -> dict:
    """Inventory exact source-list/marker coverage and flag prose for inspection.

    Prose warnings are deliberately not added to the bibliographic denominator:
    a bare historical year or experimental date is not necessarily a citation.
    """
    root = Path(root)
    reports_dir = root / "reports" if (root / "reports").is_dir() else root
    rows = extract_corpus(root) if rows is None else rows
    reports = []
    unparsed = []
    for directory, model in REPORT_DIRS.items():
        for path in sorted((reports_dir / directory).glob("*.txt")):
            text = path.read_text(encoding="utf-8-sig")
            lines = text.splitlines()
            relative = path.relative_to(root).as_posix()
            matches = [r for r in rows if r["report"] == relative and r["model"] == model]
            named = [r for r in matches if r["extraction_kind"] != "opaque_source"]
            covered_lines = {c["line"] for r in named for c in r["contexts"]}
            source_tokens = set(TOKEN.findall(text))
            extracted_tokens = {t for r in matches if r["extraction_kind"] == "opaque_source" for t in r["source_ids"]}
            source_numbers = []
            in_sources = False
            headings = []
            for i, line in enumerate(lines, 1):
                heading = HEADING.match(line)
                if heading:
                    in_sources = heading.group(1).strip().lower() == "sources"
                    if BIB_HEADING.search(heading.group(1)):
                        headings.append({"line": i, "heading": heading.group(1)})
                    continue
                if in_sources and (match := re.match(r"\s*(\d+)\.\s+", line)):
                    source_numbers.append(int(match.group(1)))
                if model == "GPT6" and YEAR.search(line) and i not in covered_lines:
                    unparsed.append({"report": relative, "line": i, "text": line,
                                     "warning": "Year-bearing prose not represented by a named/title candidate at this line; inspect for anonymous references, repeated discussions, or nonpublication dates."})
            extracted_numbers = [r["source_number"] for r in matches if r["extraction_kind"] == "numbered_source"]
            reports.append({"report": relative, "model": model, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                            "line_count": len(lines), "bibliography_headings": headings,
                            "bibliographic_candidates": len(named), "candidates_with_title": sum(bool(r["title"]) for r in named),
                            "numbered_sources_in_text": len(source_numbers), "numbered_sources_extracted": len(extracted_numbers),
                            "numbered_source_coverage_complete": source_numbers == extracted_numbers,
                            "opaque_markers_in_text": len(source_tokens), "opaque_markers_extracted": len(extracted_tokens),
                            "opaque_marker_coverage_complete": source_tokens == extracted_tokens})
    return {"schema_version": 1,
            "scope": "Every .txt report in both requested folders; numbered sources preserved per entry; GPT6 titles and author-year prose consolidated within each report; opaque markers are a separate inventory.",
            "limitations": ["GPT6 reports do not export source URLs or the mapping from opaque markers to sources; context is not a recovered link.",
                            "Author-year prose can be ambiguous and cannot establish a unique paper; matching evidence is required downstream.",
                            "Prose extraction combines deterministic grammar with hash-guarded source annotations. Potential year-bearing contexts are retained for review rather than silently claimed as complete bibliography records.",
                            "Multiple works by the same author in the same year remain distinct when explicit titles are present. Untitled author-year mentions cannot safely resolve that ambiguity."],
            "report_count": len(reports), "reports": reports, "unparsed_year_contexts": unparsed}



if __name__ == "__main__":
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "data", help="Directory containing reports/ (default: data/); report paths in the outputs are relative to it")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--coverage-output", type=Path)
    args = parser.parse_args()
    data = extract_corpus(args.root)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.coverage_output:
        args.coverage_output.write_text(json.dumps(corpus_coverage(args.root, data), ensure_ascii=False, indent=2) + "\n")
    if args.output:
        args.output.write_text(payload)
    else:
        print(payload)
