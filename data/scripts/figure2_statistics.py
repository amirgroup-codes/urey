"""Supplementary Table 4: 68 paired comparisons of the Figure 2 metrics.

The comparisons themselves are produced by `data/Figure2_3/export_supplementary.py`,
the exporter published with the figure source data. This script copies that
exporter and its input into the output directory, runs it there (so nothing in
`data/` is written), checks the result against the archived tables, and then
reports the statements the manuscript makes about those tests.

Each comparison is a two-sided paired t-test over the eight benchmark targets
(difference b minus a, df = 7). All 68 tests form one Benjamini-Hochberg family.

Outputs
    figure2_3/supplementary/table_3b.csv       ChemOrigins DRFP means
    figure2_3/supplementary/table_4.csv        68 comparisons with raw and BH P
    figure2_3/supplementary/table_4_pairs.csv  the 544 target-level pairs
    figure2_statement_checks.csv               the Results statements, checked

    python data/scripts/figure2_statistics.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys

import common as c

ALPHA = 0.05
EXPORTER = c.FIGURE_DATA / "export_supplementary.py"
INPUT_TABLE = c.FIGURE_DATA / "figure2_network_scores.csv"
TABLES = ["table_3b.csv", "table_4.csv", "table_4_pairs.csv"]

SP, NR, R = c.SINGLE_PROMPT, c.NO_REPORT, c.REPORT_SUPPLIED
PUBLISHED_SIGNIFICANT = 32  # Results: "32 of 68 paired comparisons"


def comparison_id(section, metric, group, a, b) -> str:
    return ":".join(part for part in (section, metric, group, a, b) if part)


def run_exporter(output) -> dict:
    """Regenerate Supplementary Tables 3b and 4 outside the published archive."""
    workspace = c.output_dir(output) / "figure2_3"
    workspace.mkdir(parents=True, exist_ok=True)
    shutil.copy2(EXPORTER, workspace / EXPORTER.name)
    shutil.copy2(INPUT_TABLE, workspace / INPUT_TABLE.name)
    subprocess.run([sys.executable, EXPORTER.name], cwd=workspace, check=True,
                   stdout=subprocess.DEVNULL)
    return {name: workspace / "supplementary" / name for name in TABLES}


def comparisons(path) -> dict:
    rows = {}
    for row in c.read_csv(path):
        for field in ("mean_a", "mean_b", "mean_difference_b_minus_a",
                      "paired_t_statistic", "paired_t_p", "paired_t_p_bh"):
            row[field] = float(row[field])
        rows[row["comparison_id"]] = row
    return rows


def statements(tests) -> list[dict]:
    """The specific claims the Results section makes about these tests."""
    def test(metric, model, a, b):
        return tests[comparison_id("workflow", metric, model, a, b)]

    claims = []

    def claim(statement, value, published, tolerance=5.1e-3):
        claims.append(dict(statement=statement, value=value, published=published,
                           tolerance=tolerance))

    significant = sum(row["paired_t_p_bh"] < ALPHA for row in tests.values())
    claim("Significant comparisons after Benjamini-Hochberg correction (of 68)",
          significant, PUBLISHED_SIGNIFICANT, 0)

    for model in c.MODELS:
        label = c.MODELS[model]
        claim(f"{label}: reaction novelty, Single-prompt to No Report, is not significant",
              test("step_novelty", model, SP, NR)["paired_t_p_bh"] >= ALPHA, True, 0)
        gain = test("step_novelty", model, NR, R)["mean_difference_b_minus_a"]
        claim(f"{label}: reaction novelty gain from a report is between 0.39 and 0.44",
              0.385 <= gain <= 0.445, True, 0)
        claim(f"{label}: that reaction novelty gain is significant",
              test("step_novelty", model, NR, R)["paired_t_p_bh"] < ALPHA, True, 0)
        claim(f"{label}: ChemOrigins novelty decreases when a report is added",
              test("novelty", model, NR, R)["mean_difference_b_minus_a"] < 0, True, 0)

    claim("GPT-5.4: ChemOrigins novelty, No Report to Report supplied, adjusted P",
          round(test("novelty", "gpt5.4_xhigh_azure", NR, R)["paired_t_p_bh"], 3), 0.081)
    for model in ("gpt41_direct_azure", "gpt6_xhigh_azure"):
        claim(f"{c.MODELS[model]}: the ChemOrigins novelty decrease is significant",
              test("novelty", model, NR, R)["paired_t_p_bh"] < ALPHA, True, 0)

    recall = test("recall", "gpt6_xhigh_azure", NR, R)
    claim("GPT-6: mean ChemOrigins recall without a report", round(recall["mean_a"], 2), 1.36)
    claim("GPT-6: mean ChemOrigins recall with a report", round(recall["mean_b"], 2), 2.32)
    claim("GPT-6: ChemOrigins recall, No Report to Report supplied, adjusted P",
          round(recall["paired_t_p_bh"], 3), 0.025)
    claim("GPT-6: mean ChemOrigins recall with a single prompt",
          round(test("recall", "gpt6_xhigh_azure", SP, R)["mean_a"], 2), 1.79)
    for model in ("gpt41_direct_azure", "gpt5.4_xhigh_azure"):
        gain = tests[comparison_id("recall_gain", "recall", "", model, "gpt6_xhigh_azure")]
        claim(f"The recall gain does not differ significantly between {c.MODELS[model]} "
              "and GPT-6", gain["paired_t_p_bh"] >= ALPHA, True, 0)

    validity = {model: test("validity", model, SP, NR) for model in c.MODELS}
    for model, (before, after) in zip(c.MODELS, [(1.94, 1.71), (2.79, 3.41), (3.84, 4.05)]):
        claim(f"{c.MODELS[model]}: mean validity with a single prompt",
              round(validity[model]["mean_a"], 2), before)
        claim(f"{c.MODELS[model]}: mean validity without a report",
              round(validity[model]["mean_b"], 2), after)
    claim("GPT-5.4: validity, Single-prompt to No Report, adjusted P",
          round(validity["gpt5.4_xhigh_azure"]["paired_t_p_bh"], 3), 0.006)
    for model in ("gpt41_direct_azure", "gpt6_xhigh_azure"):
        claim(f"{c.MODELS[model]}: that validity change is not significant",
              validity[model]["paired_t_p_bh"] >= ALPHA, True, 0)

    for model, published in zip(c.MODELS, [2.70, 3.77, 4.06]):
        claim(f"{c.MODELS[model]}: highest mean validity, with a report",
              round(test("validity", model, NR, R)["mean_b"], 2), published)
    for model, published in zip(c.MODELS, [0.32, 0.31, 0.14]):
        claim(f"{c.MODELS[model]}: condition realism gain from a report",
              round(test("conditions", model, NR, R)["mean_difference_b_minus_a"], 2), published)
    for metric in ("validity", "conditions"):
        for model in ("gpt41_direct_azure", "gpt5.4_xhigh_azure"):
            claim(f"{c.MODELS[model]}: {c.METRIC_LABELS[metric]}, No Report to Report "
                  "supplied, is significant",
                  test(metric, model, NR, R)["paired_t_p_bh"] < ALPHA, True, 0)
        claim(f"GPT-6: {c.METRIC_LABELS[metric]}, No Report to Report supplied, is not "
              "significant", test(metric, "gpt6_xhigh_azure", NR, R)["paired_t_p_bh"] >= ALPHA,
              True, 0)
    return claims


def verify(tables, tests, claims) -> c.Checks:
    checks = c.Checks("Supplementary Table 4 and the Results statements")
    for name, path in tables.items():
        archived = c.FIGURE_DATA / "supplementary" / name
        checks.ok(f"{name} regenerates identically to the archived table",
                  path.read_bytes() == archived.read_bytes())
    checks.equal("comparisons", len(tests), 68)
    checks.ok("every comparison uses 8 paired targets and 7 degrees of freedom",
              all(row["n_pairs"] == "8" and row["paired_t_df"] == "7"
                  for row in tests.values()))
    sections = {}
    for row in tests.values():
        sections[row["section"]] = sections.get(row["section"], 0) + 1
    checks.equal("workflow comparisons", sections.get("workflow"), 54)
    checks.equal("backbone comparisons", sections.get("backbone"), 12)
    checks.equal("recall-gain comparisons", sections.get("recall_gain"), 2)
    for claim in claims:
        checks.equal(claim["statement"], claim["value"], claim["published"],
                     claim["tolerance"])
    return checks


def build(output=None):
    tables = run_exporter(output)
    tests = comparisons(tables["table_4.csv"])
    claims = statements(tests)
    if output is not None:
        c.write_csv(c.output_dir(output) / "figure2_statement_checks.csv",
                    [dict(statement=claim["statement"], value=claim["value"],
                          published_value=claim["published"]) for claim in claims])
    return tables, tests, claims


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    tables, tests, claims = build(output)
    print(f"Wrote {tables['table_4.csv'].parent} ({len(tests)} comparisons)")
    return verify(tables, tests, claims).report()


if __name__ == "__main__":
    raise SystemExit(main())
