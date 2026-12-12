#!/usr/bin/env python3
"""Audit report references against cached, public bibliographic records.

Run from the repository root: python3 -m reference_audit.run --help
No language model or API key is used. Unresolved does not mean fabricated.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from difflib import SequenceMatcher
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit

from .extract import extract_corpus, corpus_coverage, identifiers as extract_identifiers
from .metadata import EvidenceClient
from .locators import locator_match, locator_evidence

VERSION = "1.0.0"
STATUS_ORDER = ["verified_paper", "verified_other_scholarly", "nonpaper_source",
                "identifier_mismatch", "unresolved"]
PAPER_TYPES = {"journal-article", "proceedings-article", "posted-content", "preprint"}
GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "κ": "kappa"}


def normalized(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text)).casefold()
    for a, b in GREEK.items():
        text = text.replace(a, b)
    text = unicodedata.normalize("NFKD", text)
    return " ".join(re.findall(r"[a-z0-9]+", text))


def clean_title(title):
    title = html.unescape(title or "").replace("\\", "")
    title = re.sub(r"^\(PDF\)\s*", "", title, flags=re.I)
    title = re.sub(r"^\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}\s+", "", title, flags=re.I)
    title = re.sub(r"\s+DOI\s*:\s*10\.\S+.*$", "", title, flags=re.I)
    title = re.sub(r"\s+-\s+.*\(RSC Publishing\).*$", "", title, flags=re.I)
    title = re.split(r"\s+[-|–]\s+(?:PMC|PubMed|ADS|Wiley|ScienceDirect|ResearchGate|Nature\b|Springer|NASA|Semantic Scholar)", title, flags=re.I)[0]
    title = re.sub(r"\s+-\s+[^-]+\s+-\s+(?:19|20)\d\d\s+-.*$", "", title)
    return title.strip(" .\"“”*_")


def title_score(a, b):
    a, b = normalized(a), normalized(b)
    if not a or not b:
        return 0.0
    seq = SequenceMatcher(None, a, b, autojunk=False).ratio()
    aa, bb = set(a.split()), set(b.split())
    dice = 2 * len(aa & bb) / (len(aa) + len(bb))
    # A cited title may omit a subtitle, but require a substantial shared prefix.
    prefix = 0.97 if min(len(a.split()), len(b.split())) >= 8 and (a.startswith(b) or b.startswith(a)) else 0
    return round(max(seq, dice, prefix), 6)


def usable_title(title):
    t = normalized(title)
    if len(t.split()) < 4 or len(t) < 24:
        return False
    if re.search(r"\bvol\.?\s*\d+.*\bpp\.?\s*\d+", title, re.I) or re.search(r"^\d+\s+.*\bPROC\.\s*N\.\s*A\.\s*S\.?", title, re.I):
        return False  # Journal/volume/page masthead or a running page header.
    return not bool(re.search(r"(?:research works|topics by science|google scholar|publications html|research articles|researchgate net|www[ .]|https?[: ]|\.pdf|^arxiv\s*:|copyright|all rights reserved|nih public access|author manuscript|issn\s+\d{4})", title, re.I))


def identifiers(row):
    dois = list(row.get("dois") or [])
    ids = []
    for url in row.get("urls", []):
        u = unquote(url)
        host = (urlsplit(u).hostname or "").lower()
        if host.endswith("nature.com"):
            m = re.search(r"/articles/([^/?#]+)", u)
            if m:
                dois.append("10.1038/" + m[1].removesuffix(".pdf"))
        m = re.search(r"\bPMC\d+", u, re.I)
        if m:
            ids.append(("epmc", m[0].upper()))
        elif host in {"pubmed.ncbi.nlm.nih.gov", "www.ncbi.nlm.nih.gov"}:
            m = re.search(r"/(?:pubmed/)?(\d{5,9})(?:/|$)", urlsplit(u).path)
            if m:
                ids.append(("epmc", m[1]))
        if host.endswith("arxiv.org"):
            m = re.search(r"/(?:abs|pdf)/(.*?)(?:\.pdf)?$", urlsplit(u).path)
            if m:
                ids.append(("datacite", "10.48550/arXiv." + re.sub(r"v\d+$", "", m[1])))
        dois.extend(extract_identifiers(u)[1])
    ids.extend(("doi", d.lower().rstrip(".,;)")) for d in dois)
    return list(dict.fromkeys(ids))


def nonpaper_reason(row):
    """Only explicit non-article URL classes, never a failed paper lookup."""
    for url in row.get("urls", []):
        u = urlsplit(url)
        host, path = (u.hostname or "").lower(), u.path.lower()
        if "wikipedia.org" in host:
            return "encyclopedia"
        if "patents.google.com" in host or "uspto.gov" in host:
            return "patent"
        if host == "scholar.google.com" or "science.gov/topicpages" in url:
            return "search_or_topic_page"
        if "/scientific-contributions/" in path or "/author/" in path or "/subjects/" in path or "publications.html" in path:
            return "profile_or_listing"
        if host in {"eos.org", "education.cosmosmagazine.com", "askastrobio.org", "metode.org", "phys.org", "www.sciencedaily.com"}:
            return "news_or_educational_page"
    return ""


def author_year_match(row, candidate):
    hint = row.get("authors_hint") or row.get("author_hint") or ""
    if isinstance(hint, list):
        hint = " ".join(hint)
    year = row.get("year") or row.get("year_hint")
    families = candidate.get("author_families", [])
    authors = candidate.get("authors", [])
    family = families[0] if families else (authors[0].split()[-1] if authors else "")
    surname = normalized(family)
    author_ok = bool(surname and (" " + surname + " ") in (" " + normalized(hint) + " "))
    years = [str(y) for y in candidate.get("years", [])] + [str(candidate.get("year", ""))]
    return author_ok and bool(year and str(year) in years)


def classify_candidate(row, candidate, direct=False):
    title = clean_title(row.get("title", ""))
    candidate_title = candidate.get("title", "")
    score = title_score(title, candidate_title)
    strong_title = usable_title(title)
    exact = normalized(title) == normalized(candidate_title)
    author_year = author_year_match(row, candidate)
    # No match is accepted from bibliographic search rank alone.
    matched = (strong_title and score >= 0.94) or (exact and len(normalized(title).split()) >= 3) or (strong_title and score >= 0.87 and author_year)
    if not strong_title and locator_match(row, candidate):
        matched = True
    if direct and len(normalized(title).split()) >= 5 and normalized(candidate_title).startswith(normalized(title)):
        matched, score = True, max(score, 0.97)
    if direct and not strong_title:
        matched = True  # Supplied unique identifier establishes an existing work.
    if not matched:
        return None, score
    kind = candidate.get("type", "")
    if re.search(r"\babstracts?\b", candidate.get("journal", ""), re.I):
        kind = "conference-abstract"
    status = "verified_paper" if kind in PAPER_TYPES else "verified_other_scholarly"
    return status, score


def candidate_rank(row, candidate):
    """Disambiguate equal title matches by cited year, venue and author list."""
    score = title_score(clean_title(row.get("title", "")), candidate.get("title", ""))
    hint = " " + normalized(row.get("authors_hint", "")) + " "
    families = candidate.get("author_families", [])
    author_coverage = sum(bool(normalized(f)) and (" " + normalized(f) + " ") in hint for f in families)
    journal = normalized(candidate.get("journal", ""))
    venue_match = len(journal) if journal and journal in normalized(row.get("raw_citation", "")) else 0
    return (score, author_year_match(row, candidate), venue_match, author_coverage)


def _audit_one(row, client):
    result = dict(row)
    result.update(status="unresolved", reason="no_strict_bibliographic_match", candidates=[], evidence_keys=[], supplied_identifiers=[], unresolved_identifiers=[])
    if row.get("extraction_kind") == "opaque_source":
        result.update(status="opaque_source", reason="internal_search_marker_without_exported_url")
        return result
    title = clean_title(row.get("title", ""))
    result["query_title"] = title
    other = nonpaper_reason(row)
    if other:
        result.update(status="nonpaper_source", reason=other)
        return result
    direct_candidates = []
    for kind, value in identifiers(row):
        result["supplied_identifiers"].append([kind, value])
        if kind == "doi":
            candidates = client.crossref_doi(value)
            if not candidates:
                candidates = client.datacite_doi(value)
        elif kind == "datacite":
            candidates = client.datacite_doi(value)
        else:
            candidates = client.europe_pmc_id(value)
        if not candidates:
            result["unresolved_identifiers"].append([kind, value])
        direct_candidates.extend(candidates)
    result["candidates"].extend(direct_candidates)
    for candidate in direct_candidates:
        status, score = classify_candidate(row, candidate, direct=True)
        if status:
            result.update(status=status, reason="identifier_and_title" if usable_title(title) else "identifier_only", match=candidate, title_score=score)
            break
    else:
        # URL labels are sometimes truncated; do not diagnose a mismatch solely
        # because a registry title differs from an incomplete label.
        if direct_candidates and usable_title(title) and not ("..." in title or "…" in title):
            best = max(direct_candidates, key=lambda c: title_score(title, c.get("title", "")))
            score = title_score(title, best.get("title", ""))
            if score < 0.65:
                result.update(status="identifier_mismatch", reason="supplied_identifier_resolves_to_different_title", match=best, title_score=score)
        if result["status"] == "unresolved":
            query = title if usable_title(title) else row.get("search_query", "")
            if not query:
                raw = re.sub(r".*?", "", row.get("raw_citation", ""))
                hint = row.get("authors_hint", "")
                position = raw.find(hint)
                excerpt = raw[max(0, position - 20):position + 350] if position >= 0 else raw[:350]
                query = " ".join([hint, str(row.get("year", "")), excerpt]).strip()
            candidates = client.crossref_search(query) if query.strip() else []
            ranked_initial = sorted(candidates, key=lambda c: candidate_rank(row, c), reverse=True)
            top_dois = {c.get("doi") for c in ranked_initial if candidate_rank(row, c) == candidate_rank(row, ranked_initial[0])} if ranked_initial else set()
            if usable_title(title) and (not any(classify_candidate(row, c)[0] for c in candidates) or len(top_dois - {"", None}) > 1):
                candidates.extend(client.europe_pmc('TITLE:"' + title.replace('"', '') + '"'))
            result["candidates"].extend(candidates)
            ranked = sorted(candidates, key=lambda c: candidate_rank(row, c), reverse=True)
            for candidate in ranked:
                status, score = classify_candidate(row, candidate)
                if status:
                    direct_dois = {c.get("doi") for c in direct_candidates if c.get("doi")}
                    if direct_dois and candidate.get("doi") not in direct_dois:
                        result.update(status="identifier_mismatch", reason="title_match_conflicts_with_supplied_identifier", match=direct_candidates[0], alternate_match=candidate, title_score=score)
                    else:
                        locator = locator_evidence(row, candidate) if not usable_title(title) else None
                        result.update(status=status, reason="bibliographic_locator_match" if locator else "bibliographic_title_match", match=candidate, title_score=score)
                        if locator:
                            result["matched_locator"] = locator
                    break
    result["evidence_keys"] = sorted({c.get("evidence_key", "") for c in result["candidates"]} - {""})
    return result


def audit_one(row, client):
    client.begin_reference()
    result = _audit_one(row, client)
    result["evidence_keys"] = sorted(client.reference_evidence_keys())
    result["metadata_flags"] = []
    if result.get("unresolved_identifiers"):
        result["metadata_flags"].append("supplied_identifier_unresolved")
    match = result.get("match", {})
    if match:
        if normalized(result.get("query_title", "")) != normalized(match.get("title", "")) and usable_title(result.get("query_title", "")):
            result["metadata_flags"].append("nonexact_title_match")
        year = str(row.get("year", ""))
        years = [str(y) for y in match.get("years", [])]
        if year and years and year not in years:
            result["metadata_flags"].append("cited_year_differs")
        hint = normalized(row.get("authors_hint", ""))
        families = match.get("author_families", [])
        if hint and families and (" " + normalized(families[0]) + " ") not in (" " + hint + " "):
            result["metadata_flags"].append("cited_first_author_differs")
        if result.get("reason") == "bibliographic_title_match":
            ties = {c.get("doi") for c in result["candidates"] if candidate_rank(row, c) == candidate_rank(row, match)} - {"", None}
            if len(ties) > 1:
                result["metadata_flags"].append("multiple_equally_ranked_dois")
    result["link_check"] = "identifier_record" if result.get("reason", "").startswith("identifier") else "not_checked"
    return result


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for k, v in row.items()})


def recover_locators_from_corpus(rows):
    """Reuse independently retrieved metadata, with no relaxed matching rule."""
    pool = {}
    for row in rows:
        for candidate in row.get("candidates", []):
            key = (candidate.get("doi", ""), candidate.get("evidence_key", ""))
            if key[0]:
                pool[key] = candidate
    for row in rows:
        if row["status"] != "unresolved" or row.get("title"):
            continue
        matches = [c for c in pool.values() if locator_match(row, c)]
        if len({c["doi"] for c in matches}) != 1:
            continue
        match = sorted(matches, key=lambda c: c.get("evidence_key", ""))[0]
        status, score = classify_candidate(row, match)
        if status:
            row.update(status=status, reason="corpus_bibliographic_locator_match", match=match,
                       title_score=score, matched_locator=locator_evidence(row, match))
            row["candidates"].append(match)
            row["evidence_keys"] = sorted(set(row["evidence_keys"]) | {match["evidence_key"]})


def output_results(rows, out, manifest):
    out.mkdir(parents=True, exist_ok=True)
    data = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows)
    (out / "references.jsonl").write_text(data)
    flat = [dict(row, matched_title=row.get("match", {}).get("title", ""), matched_doi=row.get("match", {}).get("doi", ""), matched_year=row.get("match", {}).get("year", ""), matched_type=row.get("match", {}).get("type", ""), evidence_url=row.get("match", {}).get("url", "")) for row in rows]
    fields = ["reference_id", "model", "report", "source_number", "raw_citation_line", "line_start", "extraction_kind", "status", "reason", "raw_citation", "title", "authors_hint", "year", "query_title", "urls", "dois", "source_ids", "matched_title", "matched_doi", "matched_year", "matched_type", "title_score", "evidence_url", "evidence_keys", "metadata_flags", "matched_locator", "unresolved_identifiers", "link_check"]
    write_csv(out / "references.csv", flat, fields)
    write_csv(out / "review_queue.csv", [r for r in flat if r["status"] in {"unresolved", "identifier_mismatch"} or r["metadata_flags"]], fields)
    summary = []
    for model in sorted({r["model"] for r in rows}):
        group = [r for r in rows if r["model"] == model]
        counts = Counter(r["status"] for r in group)
        total = sum(counts[s] for s in STATUS_ORDER)
        summary.append(dict(model=model, reports=len({r["report"] for r in group}), references=total,
                            **{s: counts[s] for s in STATUS_ORDER}, opaque_source=counts["opaque_source"],
                            matched_with_flags=sum(r["status"] == "verified_paper" and bool(r.get("metadata_flags")) for r in group),
                            verified_percent=round(100 * counts["verified_paper"] / total, 2) if total else 0,
                            unique_verified_dois=len({r.get("match", {}).get("doi") for r in group if r["status"] == "verified_paper" and r.get("match", {}).get("doi")})))
    write_csv(out / "summary.csv", summary, list(summary[0]) if summary else ["model"])
    per_report = []
    for model, report in sorted({(r["model"], r["report"]) for r in rows}):
        c = Counter(r["status"] for r in rows if r["model"] == model and r["report"] == report)
        per_report.append(dict(model=model, report=report, references=sum(c[s] for s in STATUS_ORDER), **{s: c[s] for s in STATUS_ORDER}, opaque_source=c["opaque_source"], matched_with_flags=sum(r["status"] == "verified_paper" and bool(r.get("metadata_flags")) for r in rows if r["model"] == model and r["report"] == report)))
    write_csv(out / "by_report.csv", per_report, list(per_report[0]) if per_report else ["model"])
    manifest["output_sha256"] = hashlib.sha256(data.encode()).hexdigest()
    manifest["summary"] = summary
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1] / "data", help="Directory containing reports/ (default: data/); report paths in the outputs are relative to it")
    p.add_argument("--output", type=Path, default=Path(__file__).resolve().parent / "results")
    p.add_argument("--cache", type=Path, default=Path(__file__).resolve().parent / "evidence")
    p.add_argument("--offline", action="store_true", help="Use frozen cached evidence only; missing requests fail")
    p.add_argument("--refresh", action="store_true", help="Explicitly refresh cached API responses")
    p.add_argument("--retry-errors", action="store_true", help="Retry cached transient transport/rate-limit errors")
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--email", default=None, help="Optional contact for Crossref polite pool")
    p.add_argument("--limit", type=int, help="Debug subset; the manifest records partial_run=true")
    args = p.parse_args()
    out = args.output
    cache = args.cache
    rows = extract_corpus(args.root)
    if isinstance(rows, tuple):
        rows = rows[0]
    if args.limit:
        rows = rows[:args.limit]
    client = EvidenceClient(cache, offline=args.offline, refresh=args.refresh, email=args.email, retry_errors=args.retry_errors)
    print(f"Auditing {len(rows)} extracted records with {args.workers} workers", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for i, result in enumerate(pool.map(lambda row: audit_one(row, client), rows), 1):
            results.append(result)
            if i % 25 == 0:
                print(f"{i}/{len(rows)}: {dict(Counter(r['status'] for r in results))}", flush=True)
    recover_locators_from_corpus(results)
    inputs = sorted((args.root / "reports" / "deep_research_GPT6").glob("*.txt")) + sorted((args.root / "reports" / "deep_research_ClaudeOpus5.5").glob("*.txt"))
    used_evidence = [cache / (k + ".json") for k in sorted(client.evidence_keys)]
    retrieval_times = [json.loads(f.read_text())["retrieved_at"] for f in used_evidence]
    manifest = {"version": VERSION, "python": sys.version.split()[0], "partial_run": bool(args.limit),
                "inputs": {str(f.relative_to(args.root)): hashlib.sha256(f.read_bytes()).hexdigest() for f in inputs},
                "code_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(Path(__file__).parent.glob("*.py"))},
                "extraction_rules_sha256": hashlib.sha256((Path(__file__).parent / "extraction_review.json").read_bytes()).hexdigest(),
                "evidence_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in used_evidence},
                "evidence_retrieved_from": min(retrieval_times) if retrieval_times else None,
                "evidence_retrieved_to": max(retrieval_times) if retrieval_times else None,
                "criteria": {"title_threshold": 0.94, "title_with_author_year_threshold": 0.87, "identifier_mismatch_below": 0.65,
                             "direct_identifier_prefix_words": 5, "shared_title_prefix_words": 8,
                             "locator_fields": ["first_author", "year", "journal", "volume", "start_page_or_article_id"]},
                "lookup_errors": sorted(client.errors, key=lambda e: (e.get("url", ""), str(e.get("status"))))}
    summary = output_results(results, out, manifest)
    (out / "extraction_coverage.json").write_text(json.dumps(corpus_coverage(args.root, rows), indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2), flush=True)
    if args.offline and any("cache" in str(e).lower() and "miss" in str(e).lower() for e in client.errors):
        raise SystemExit("Offline evidence missing; output is incomplete.")


if __name__ == "__main__":
    main()
