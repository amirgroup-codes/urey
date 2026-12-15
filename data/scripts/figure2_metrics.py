"""Rebuild the six Figure 2 metrics for the 96 benchmark networks.

Sources: the selected networks in `data/reaction_networks/`, their archived
validation reports in `data/validation_report/`, and the reaction scores in
`data/AIJudge/step_scores.csv`. Atom and charge balance is recomputed with
`core/balance_checker.py`.

Outputs
    figure2_network_metrics.csv   96 networks x 6 metrics
    figure2_overall_averages.csv  54 plotted means (3 backbones x 3 configurations)

These are the values behind Figure 2, Extended Data Fig. 3 and Supplementary
Table 4. The script checks them against the archived figure source data and the
means printed in the manuscript.

    python data/scripts/figure2_metrics.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse

import common as c

# Extended Data Fig. 3, as plotted: metric -> backbone -> (Single-prompt, No Report, Report supplied).
PUBLISHED_AVERAGES = {
    "validity": {"gpt41_direct_azure": (1.94, 1.71, 2.70),
                 "gpt5.4_xhigh_azure": (2.79, 3.41, 3.77),
                 "gpt6_xhigh_azure": (3.84, 4.05, 4.06)},
    "conditions": {"gpt41_direct_azure": (2.15, 2.59, 2.91),
                   "gpt5.4_xhigh_azure": (2.64, 3.04, 3.35),
                   "gpt6_xhigh_azure": (3.14, 3.20, 3.34)},
    "step_novelty": {"gpt41_direct_azure": (0.90, 1.35, 1.74),
                     "gpt5.4_xhigh_azure": (1.50, 1.70, 2.14),
                     "gpt6_xhigh_azure": (1.47, 1.67, 2.06)},
    "recall": {"gpt41_direct_azure": (1.19, 1.73, 2.18),
               "gpt5.4_xhigh_azure": (1.45, 1.66, 2.32),
               "gpt6_xhigh_azure": (1.79, 1.36, 2.32)},
    "novelty": {"gpt41_direct_azure": (3.37, 3.82, 3.39),
                "gpt5.4_xhigh_azure": (3.61, 3.61, 3.11),
                "gpt6_xhigh_azure": (3.50, 4.05, 3.46)},
    "atom_charge_balance": {"gpt41_direct_azure": (1.98, 1.97, 2.02),
                            "gpt5.4_xhigh_azure": (3.42, 4.86, 4.97),
                            "gpt6_xhigh_azure": (4.32, 4.82, 4.89)},
}
# Results: percentage of reactions that balance, by backbone and configuration.
PUBLISHED_BALANCE_PERCENT = {"gpt41_direct_azure": (39.58, 39.39, 40.34),
                             "gpt5.4_xhigh_azure": (68.39, 97.22, 99.48),
                             "gpt6_xhigh_azure": (86.44, 96.35, 97.82)}


def network_metrics() -> list[dict]:
    """One row per benchmark network, with every Figure 2 metric recomputed."""
    cohort = c.figure2_cohort()
    judged = c.judge_network_means().set_index(["model", "target", "config"])
    rows = []
    for (model, target, config), record in sorted(cohort.items()):
        network = record.network()
        balance = c.balance_record(network)
        reference = c.reference_metrics(record)
        scores = judged.loc[(model, target, config)]
        if int(scores.judge_repeats) != 3:
            raise ValueError(f"Expected three assessments: {record.key}")
        if int(scores.n_steps) != len(network["reactions"]):
            raise ValueError(f"Judge and network reaction inventories differ: {record.key}")
        rows.append(dict(
            model=model, model_label=c.MODELS[model], target=target, config=config,
            config_label=c.WORKFLOW_LABELS.get(config, c.REPORT_LABELS.get(config)),
            run=record.run, attempt=record.attempt,
            **{criterion: float(scores[criterion]) for criterion in c.JUDGE_CRITERIA},
            recall=reference["recall"], precision=reference["precision"],
            novelty=reference["novelty"], recall_075=reference["recall_075"],
            atom_charge_balance=balance["atom_charge_balance"],
            n_steps=balance["n_steps"], n_checked=balance["n_checked"],
            n_balanced_as_written=balance["n_balanced_as_written"],
            n_balanceable=balance["n_balanceable"], n_unbalanced=balance["n_unbalanced"],
            n_unchecked=balance["n_unchecked"], judge_repeats=int(scores.judge_repeats),
            n_reference_reactions=reference["n_reference_reactions"],
            path=record.relative_path, network_sha256=c.digest(network),
            validation_path=record.validation_path().relative_to(c.ROOT).as_posix()))
    return rows


def configuration_score(rows, model, target, config, metric) -> float:
    """Report supplied averages the two report sources within each target."""
    sources = c.REPORT_CONFIGS if config == c.REPORT_SUPPLIED else [config]
    index = {(r["model"], r["target"], r["config"]): r for r in rows}
    return c.mean(index[model, target, source][metric] for source in sources)


def overall_averages(rows) -> list[dict]:
    """Equal weight to the eight benchmark targets, as plotted in Figure 2."""
    averages = []
    for model in c.MODELS:
        for axis, metric in enumerate(c.FIGURE2_METRICS, 1):
            for config in [c.SINGLE_PROMPT, c.NO_REPORT, c.REPORT_SUPPLIED]:
                value = c.mean(configuration_score(rows, model, target, config, metric)
                               for target in c.BENCHMARK_TARGETS)
                multiplier = c.PLOT_MULTIPLIER.get(metric, 1)
                averages.append(dict(
                    model=model, model_label=c.MODELS[model], configuration=config,
                    configuration_label=c.WORKFLOW_LABELS[config], axis_order=axis,
                    metric_key=metric, metric=c.METRIC_LABELS[metric], mean_value=value,
                    plot_multiplier=multiplier, plotted_value=value * multiplier,
                    number_of_targets=len(c.BENCHMARK_TARGETS),
                    number_of_networks=len(c.BENCHMARK_TARGETS)
                    * (2 if config == c.REPORT_SUPPLIED else 1)))
    return averages


def verify(rows, averages) -> c.Checks:
    checks = c.Checks("Figure 2 metrics")
    archived = {(r["model"], r["target"], r["config"]): r
                for r in c.read_csv(c.FIGURE_DATA / "figure2_network_scores.csv")}
    checks.equal("networks", len(rows), 96)
    differences = []
    for row in rows:
        stored = archived[row["model"], row["target"], row["config"]]
        if stored["network_sha256"] != row["network_sha256"]:
            differences.append(f"{row['path']}: network content")
        for metric in c.FIGURE2_METRICS + ["precision", "recall_075"]:
            # Recall is stored to four decimals and can move by one unit in the
            # last place between Python versions (see the repository README).
            tolerance = 1.01e-4 if metric == "recall" else 1e-12
            if abs(float(stored[metric]) - row[metric]) > tolerance:
                differences.append(f"{row['path']}: {metric}")
    checks.ok("every network metric matches data/Figure2_3/figure2_network_scores.csv",
              not differences, "; ".join(differences[:4]))

    computed = {(a["model"], a["configuration"], a["axis_order"]): a["plotted_value"]
                for a in averages}
    plotted = {(r["model"], r["configuration"], int(r["axis_order"])): float(r["plotted_value"])
               for r in c.read_csv(c.FIGURE_DATA / "figure2_overall_averages.csv")}
    mismatched = [key for key, value in plotted.items()
                  if abs(value - computed[key]) > 5.1e-4]
    checks.ok("all 54 plotted means match data/Figure2_3/figure2_overall_averages.csv",
              not mismatched and len(plotted) == 54, "; ".join(map(str, mismatched[:3])))

    index = {(a["model"], a["configuration"], a["metric_key"]): a["plotted_value"]
             for a in averages}
    for metric, by_model in PUBLISHED_AVERAGES.items():
        for model, values in by_model.items():
            for config, published in zip([c.SINGLE_PROMPT, c.NO_REPORT, c.REPORT_SUPPLIED],
                                         values):
                checks.equal(f"{c.MODELS[model]} {c.WORKFLOW_LABELS[config]} "
                             f"{c.METRIC_LABELS[metric]}",
                             round(index[model, config, metric], 2), published, 5.1e-3)
    for model, values in PUBLISHED_BALANCE_PERCENT.items():
        for config, published in zip([c.SINGLE_PROMPT, c.NO_REPORT, c.REPORT_SUPPLIED], values):
            percent = index[model, config, "atom_charge_balance"] / 5 * 100
            checks.equal(f"{c.MODELS[model]} {c.WORKFLOW_LABELS[config]} balance (%)",
                         round(percent, 2), published, 5.1e-3)
    return checks


def build(output=None):
    rows = network_metrics()
    averages = overall_averages(rows)
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "figure2_network_metrics.csv", rows)
        c.write_csv(output / "figure2_overall_averages.csv", averages)
    return rows, averages


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    rows, averages = build(output)
    print(f"Wrote {output / 'figure2_network_metrics.csv'} ({len(rows)} networks)")
    print(f"Wrote {output / 'figure2_overall_averages.csv'} ({len(averages)} means)")
    return verify(rows, averages).report()


if __name__ == "__main__":
    raise SystemExit(main())
