#!/usr/bin/env python3
"""Render the supplementary reference-identity audit from validated result CSVs.

Run from the code repository: python3 -m reference_audit.render_table
The renderer makes no network requests and never fills in absent results.
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path


MODELS = ("ClaudeOpus5.5", "GPT6")
LABELS = {"ClaudeOpus5.5": "Claude Opus 5.5", "GPT6": "GPT-6"}
STATUSES = ("verified_paper", "verified_other_scholarly", "nonpaper_source",
            "identifier_mismatch", "unresolved")
COUNTS = ("references", *STATUSES, "opaque_source")


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def integer(row: dict, field: str) -> int:
    value = int(row[field])
    if value < 0 or str(value) != row[field]:
        raise ValueError(f"Invalid nonnegative integer for {field}: {row[field]!r}")
    return value


def load_results(results: Path) -> tuple[dict, dict]:
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("partial_run") is not False:
        raise ValueError("Supplementary output requires a complete, nonpartial audit manifest")
    summary_rows = read_csv(results / "summary.csv")
    summary = {row["model"]: row for row in summary_rows}
    if len(summary_rows) != len(MODELS) or set(summary) != set(MODELS):
        raise ValueError(f"Expected one summary for each of {MODELS}")
    by_report = read_csv(results / "by_report.csv")
    report_keys = [(row["model"], row["report"]) for row in by_report]
    if len(set(report_keys)) != len(report_keys):
        raise ValueError("Duplicate report rows in by_report.csv")
    if set(row["model"] for row in by_report) != set(MODELS):
        raise ValueError("Unexpected or absent report model")
    if {row["report"] for row in by_report} != set(manifest["inputs"]):
        raise ValueError("Report inventory does not match the manifest input files")
    for row in by_report:
        if integer(row, "references") != sum(integer(row, s) for s in STATUSES):
            raise ValueError(f"Outcome counts do not sum for {row['report']}")
    validated = {}
    for model in MODELS:
        row = summary[model]
        counts = {field: integer(row, field) for field in COUNTS}
        reports = [r for r in by_report if r["model"] == model]
        counts["reports"] = integer(row, "reports")
        counts["unique_verified_dois"] = integer(row, "unique_verified_dois")
        counts["matched_with_flags"] = integer(row, "matched_with_flags")
        if counts["reports"] != len(reports):
            raise ValueError(f"Report count disagrees for {model}")
        for field in COUNTS:
            if counts[field] != sum(integer(r, field) for r in reports):
                raise ValueError(f"Summary and report totals disagree for {model}: {field}")
        if counts["unique_verified_dois"] > counts["verified_paper"]:
            raise ValueError(f"More unique verified DOIs than verified references for {model}")
        if counts["matched_with_flags"] > counts["verified_paper"]:
            raise ValueError(f"More flagged paper matches than paper matches for {model}")
        validated[model] = counts
    return validated, manifest


def percent(n: int, denominator: int) -> str:
    if not denominator:
        return "---"
    result = (Decimal(n) * 100 / Decimal(denominator)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{result:.2f}"


def render(summary: dict, manifest: dict) -> str:
    def values(field: str) -> str:
        return " & ".join(f"{summary[m][field]:,}" for m in MODELS)

    def row(label: str, field: str) -> str:
        return label + " & " + values(field) + r" \\"

    verified = " & ".join(
        f"{summary[m]['verified_paper']:,} ({percent(summary[m]['verified_paper'], summary[m]['references'])}\\%)"
        for m in MODELS
    )
    criteria = manifest.get("criteria", {})
    title_threshold = Decimal(str(criteria.get("title_threshold", "0.94")))
    supported_threshold = Decimal(str(criteria.get("title_with_author_year_threshold", "0.87")))
    extraction = 'We checked the bibliographic identity of references in all __GPT_REPORT_COUNT__ GPT-6 and __CLAUDE_REPORT_COUNT__ Claude Opus~5.5 Deep Research reports. For Claude, each numbered Sources entry was retained, including repeated links, together with additional sources containing URLs. For GPT-6, named author--year and quoted-title entries were deduplicated within each report. Internal search markers were counted separately, once per marker per report, because they could not be resolved from the saved exports. The export formats and counting units differ, so the percentages cannot be compared as model hallucination rates.'.replace('__GPT_REPORT_COUNT__', str(summary['GPT6']['reports'])).replace('__CLAUDE_REPORT_COUNT__', str(summary['ClaudeOpus5.5']['reports']))
    matching = 'References were matched against cached Crossref, Europe PMC and DataCite metadata. A title match required normalized similarity of at least __TITLE_THRESHOLD__, similarity of at least __SUPPORTED_THRESHOLD__ with matching author and year, or an exact normalized title of at least three words. A unique identifier could establish a match when no usable title was available or the cited title matched at least the first five words of the retrieved title. Titleless citations could also match an exact first author, year, journal, volume and start page or article identifier within one citation clause; a supplied end page had to agree when available in the registry. Nonexact titles and author/year conflicts were flagged for manual review. These matches assess bibliographic identity, not support for chemical claims.'.replace('__TITLE_THRESHOLD__', f'{title_threshold:.2f}').replace('__SUPPORTED_THRESHOLD__', f'{supported_threshold:.2f}')
    classification = 'Paper matches include journal articles, proceedings articles and preprints. Non-paper sources include encyclopedias, patents, news, profiles and search pages. Identifier--title mismatches indicate substantially different retrieved titles; unresolved records include insufficient metadata and unsuccessful lookups. Neither outcome alone establishes fabrication. The record-level results, source locations, retrieved metadata and cached evidence accompany the analysis code.'
    caption = '\\textbf{Bibliographic identity of references in Deep Research reports.} Each reference record receives one outcome. Paper-match percentages use all reference records in the same column as the denominator, excluding unresolved internal search markers. Counts retain citation occurrences across reports rather than unique papers. Flagged matches are included in the paper-match totals; unique matched DOIs are listed separately.'
    lines = [
        "% Generated by astra_rebuttal_code/reference_audit/render_table.py; do not edit counts manually.",
        r"\subsection*{Bibliographic identity of Deep Research references}",
        r"\label{sec:reference_existence_audit}",
        extraction, "", matching, "", classification, "",
        r"\begin{table}[ht]", r"\centering", r"\small",
        r"\renewcommand{\TPTminimum}{\linewidth}",
        r"\caption{" + caption + "}",
        r"\label{tab:reference_existence_audit}",
        r"\begin{tabular}{lrr}", r"\toprule",
        "Audit measure & " + " & ".join(LABELS[m] for m in MODELS) + r" \\",
        r"\midrule",
        row("Reports", "reports"),
        row("Reference records (percentage denominator)", "references"),
        r"\midrule",
        "Paper matches, $n$ (\\%) & " + verified + r" \\",
        row("Other matched scholarly records", "verified_other_scholarly"),
        row("Recognized non-paper sources", "nonpaper_source"),
        row("Identifier--title mismatches", "identifier_mismatch"),
        row("Unresolved reference records", "unresolved"),
        r"\midrule",
        row("Paper matches flagged for review", "matched_with_flags"),
        row("Unique DOIs among paper matches", "unique_verified_dois"),
        row("Opaque search markers (excluded)", "opaque_source"),
        r"\bottomrule", r"\end{tabular}", r"\end{table}", r"\clearpage", "",
    ]
    return "\n".join(lines)


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=root / "reference_audit" / "results")
    parser.add_argument("--output", type=Path, default=root.parent / "ASTRA_Nature_Comm_Oct2026_Supp_Included_TrackedChanges" / "latex_files" / "updated" / "reference_existence_audit.tex")
    args = parser.parse_args()
    summary, manifest = load_results(args.results)
    output = render(summary, manifest)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(output, encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
