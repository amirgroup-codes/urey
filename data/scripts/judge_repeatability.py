"""Supplementary Table 19: repeatability of the AI judge.

Claude Opus 5 scored each fixed network three times. For every assessment the
reaction scores are averaged within each network and the eight benchmark
networks are then averaged with equal weight. The table reports the mean and
sample standard deviation across the three assessments. The overall average
weights the three criteria equally within each assessment, before the standard
deviation is taken.

Outputs
    table19_judge_repeatability.csv

    python data/scripts/judge_repeatability.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse

import common as c

CRITERIA = [*c.JUDGE_CRITERIA, "overall"]
CRITERION_LABELS = {**{key: c.METRIC_LABELS[key] for key in c.JUDGE_CRITERIA},
                    "overall": "Overall average"}
CONFIG_LABELS = {c.SINGLE_PROMPT: "Single-prompt", c.NO_REPORT: "No Report",
                 "deep_research_claudeopus5.5": "Claude.ai report",
                 "deep_research_gpt6": "ChatGPT report"}

# Supplementary Table 19: (backbone, configuration, criterion) -> (mean, SD).
PUBLISHED = {
    "gpt41_direct_azure": {
        c.SINGLE_PROMPT: [(1.94, .11), (2.15, .09), (0.90, .10), (1.66, .08)],
        c.NO_REPORT: [(1.71, .01), (2.59, .05), (1.35, .05), (1.88, .03)],
        "deep_research_claudeopus5.5": [(2.61, .06), (2.90, .05), (1.67, .02), (2.39, .01)],
        "deep_research_gpt6": [(2.79, .04), (2.93, .06), (1.82, .03), (2.51, .04)]},
    "gpt5.4_xhigh_azure": {
        c.SINGLE_PROMPT: [(2.79, .15), (2.64, .03), (1.50, .10), (2.31, .08)],
        c.NO_REPORT: [(3.41, .04), (3.04, .02), (1.70, .03), (2.72, .01)],
        "deep_research_claudeopus5.5": [(3.84, .06), (3.34, .03), (2.10, .07), (3.10, .05)],
        "deep_research_gpt6": [(3.70, .05), (3.35, .03), (2.19, .06), (3.08, .04)]},
    "gpt6_xhigh_azure": {
        c.SINGLE_PROMPT: [(3.84, .03), (3.14, .02), (1.47, .01), (2.82, .02)],
        c.NO_REPORT: [(4.05, .08), (3.20, .09), (1.67, .06), (2.97, .06)],
        "deep_research_claudeopus5.5": [(4.09, .05), (3.31, .02), (1.92, .05), (3.11, .01)],
        "deep_research_gpt6": [(4.03, .08), (3.37, .06), (2.19, .05), (3.20, .05)]},
}


def repeatability() -> list[dict]:
    steps = c.judge_steps()
    steps = steps[steps.target.isin(c.BENCHMARK_TARGETS)]
    # The Figure 2 checks also apply here: complete, triplicate, 0-5 integer scores.
    networks = c.judge_network_means(steps)
    expected = {(model, target, config) for model in c.MODELS
                for target in c.BENCHMARK_TARGETS for config in c.CONFIGS}
    observed = set(networks[["model", "target", "config"]].itertuples(index=False, name=None))
    if observed != expected:
        raise ValueError("Expected eight benchmark targets and four configurations per backbone")

    per_run = steps.groupby(["model", "target", "config", "run"])[c.JUDGE_CRITERIA].mean()
    per_model = per_run.groupby(level=["model", "config", "run"]).mean()
    per_model["overall"] = per_model[c.JUDGE_CRITERIA].mean(axis=1)
    rows = []
    for model in c.MODELS:
        for config in c.CONFIGS:
            for criterion in CRITERIA:
                values = per_model.loc[(model, config), criterion].reindex([1, 2, 3])
                rows.append(dict(
                    model=model, model_label=c.MODELS[model], config=config,
                    config_label=CONFIG_LABELS[config], criterion=criterion,
                    criterion_label=CRITERION_LABELS[criterion],
                    run_1=float(values.loc[1]), run_2=float(values.loc[2]),
                    run_3=float(values.loc[3]), mean=float(values.mean()),
                    sample_sd=float(values.std(ddof=1)), n_judge_runs=3,
                    n_targets=len(c.BENCHMARK_TARGETS)))
    return rows


def verify(rows) -> c.Checks:
    checks = c.Checks("Supplementary Table 19")
    checks.equal("rows", len(rows), 3 * 4 * 4)
    index = {(row["model"], row["config"], row["criterion"]): row for row in rows}
    for model, configs in PUBLISHED.items():
        for config, values in configs.items():
            for criterion, (published_mean, published_sd) in zip(CRITERIA, values):
                row = index[model, config, criterion]
                label = (f"{c.MODELS[model]} {CONFIG_LABELS[config]} "
                         f"{CRITERION_LABELS[criterion]}")
                checks.equal(f"{label}: mean", round(row["mean"], 2), published_mean, 5.1e-3)
                checks.equal(f"{label}: SD", round(row["sample_sd"], 2), published_sd, 5.1e-3)
    return checks


def build(output=None):
    rows = repeatability()
    if output is not None:
        c.write_csv(c.output_dir(output) / "table19_judge_repeatability.csv", rows)
    return (rows,)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    (rows,) = build(output)
    print(f"Wrote {output / 'table19_judge_repeatability.csv'} ({len(rows)} rows)")
    return verify(rows).report()


if __name__ == "__main__":
    raise SystemExit(main())
