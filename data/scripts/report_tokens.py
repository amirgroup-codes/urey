"""Supplementary Table 17: Deep Research report lengths.

Counts the tokens of every archived report with the `o200k_base` encoding, which
gives one common measure of text length across the two research services. These
counts are not provider-reported or billed tokens.

Needs `tiktoken` and its cached `o200k_base` encoding; the paper used tiktoken
0.14.0. The encoding is downloaded on first use.

Outputs
    table17_report_tokens.csv    one row per report
    table17_report_summary.csv   mean, minimum and maximum per service

    python data/scripts/report_tokens.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse

import common as c

SERVICES = {"Claude.ai": "deep_research_ClaudeOpus5.5", "ChatGPT": "deep_research_GPT6"}
ENCODING = "o200k_base"

# Supplementary Table 17: target -> (Claude.ai, ChatGPT).
PUBLISHED_TOKENS = {
    "L_Alanine": (9494, 12252), "Arginine": (8678, 10613), "Asparagine": (8470, 8170),
    "Aspartate": (10774, 13168), "Cysteine": (9266, 7905), "Glutamate": (14534, 13288),
    "Glutamine": (10131, 8762), "Glycine": (13017, 14205), "Histidine": (7926, 10890),
    "Isoleucine": (12549, 9507), "Leucine": (10306, 10594), "Lysine": (9942, 9825),
    "Methionine": (7785, 9699), "Phenylalanine": (10920, 8109), "L_Proline": (11279, 11546),
    "Serine": (9924, 14802), "Threonine": (9788, 12437), "Tryptophan": (7752, 9462),
    "Tyrosine": (7723, 7979), "Valine": (8805, 10892),
}
PUBLISHED_SUMMARY = {"Claude.ai": (20, 9953.15, 7723, 14534),
                     "ChatGPT": (20, 10705.25, 7905, 14802)}


def count_tokens() -> list[dict]:
    import tiktoken

    encoding = tiktoken.get_encoding(ENCODING)
    rows = []
    for service, folder in SERVICES.items():
        for target in c.TARGETS_20:
            path = c.REPORT_DIR / folder / f"{c.display_target(target)}-Run1.txt"
            raw = path.read_bytes()
            text = raw.decode("utf-8")
            rows.append(dict(service=service, target=c.display_target(target),
                             tokens=len(encoding.encode(text, disallowed_special=())),
                             characters=len(text), encoding=encoding.name,
                             tiktoken_version=tiktoken.__version__,
                             sha256=c.sha256_file(path),
                             source=path.relative_to(c.DATA).as_posix()))
    return rows


def summarize(rows) -> list[dict]:
    summary = []
    for service in SERVICES:
        tokens = [row["tokens"] for row in rows if row["service"] == service]
        summary.append(dict(service=service, reports=len(tokens), mean_tokens=c.mean(tokens),
                            min_tokens=min(tokens), max_tokens=max(tokens)))
    return summary


def verify(rows, summary) -> c.Checks:
    checks = c.Checks("Supplementary Table 17")
    checks.equal("reports", len(rows), 40)
    index = {(row["service"], c.normalize_target(row["target"])): row["tokens"]
             for row in rows}
    differences = [target for target, published in PUBLISHED_TOKENS.items()
                   if (index["Claude.ai", target], index["ChatGPT", target]) != published]
    checks.ok("every report reproduces its published token count", not differences,
              ", ".join(differences[:5]))
    for row in summary:
        reports, mean_tokens, minimum, maximum = PUBLISHED_SUMMARY[row["service"]]
        checks.equal(f"{row['service']}: reports", row["reports"], reports)
        checks.equal(f"{row['service']}: mean tokens", round(row["mean_tokens"], 2),
                     mean_tokens, 5.1e-3)
        checks.equal(f"{row['service']}: minimum tokens", row["min_tokens"], minimum)
        checks.equal(f"{row['service']}: maximum tokens", row["max_tokens"], maximum)
    return checks


def build(output=None):
    rows = count_tokens()
    summary = summarize(rows)
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "table17_report_tokens.csv", rows)
        c.write_csv(output / "table17_report_summary.csv", summary)
    return rows, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    rows, summary = build(output)
    print(f"Wrote {output / 'table17_report_tokens.csv'} ({len(rows)} reports)")
    return verify(rows, summary).report()


if __name__ == "__main__":
    raise SystemExit(main())
