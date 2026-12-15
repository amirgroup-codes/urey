"""Extended Data Figs. 6 and 7: the twenty GPT-6 target profiles.

Each target has two report-guided networks (run 1, attempt 3) scored on the six
Figure 2 axes. The twelve targets without a curated ChemOrigins reference have
no reference measurement; both reference axes are displayed as zero, and the
source value stays empty.

Targets are ordered by the combined area of the two displayed polygons,
area = 0.5 sin(2 pi / 6) sum_i r_i r_(i+1), largest first. Histidine has the
smallest combined area, which is why the paper examines it in Figure 5.

Outputs
    target_profiles.csv        one row per network, with every measured value
    target_radar_values.csv    the 240 plotted values
    target_radar_areas.csv     polygon areas and the figure order

    python data/scripts/target_profiles.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import math

import common as c

MULTIPLIERS = [1, 1, 1, 5, 5, 5]  # validity, conditions, step_novelty, recall, novelty, balance

# The order of the panels in Extended Data Figs. 6 and 7.
PUBLISHED_ORDER = [
    "Serine", "L_Alanine", "L_Proline", "Threonine", "Glutamate", "Glycine", "Arginine",
    "Valine", "Methionine", "Asparagine", "Phenylalanine", "Tryptophan", "Leucine",
    "Tyrosine", "Cysteine", "Lysine", "Glutamine", "Aspartate", "Isoleucine", "Histidine",
]
# Results: the report-guided GPT-6 means over the eight benchmark targets.
PUBLISHED_BENCHMARK_MEANS = {"validity": 4.06, "conditions": 3.34, "step_novelty": 2.06}
PUBLISHED_BENCHMARK_BALANCE = 97.82


def profiles() -> list[dict]:
    cohort = c.figure3_cohort()
    judged = c.judge_network_means().set_index(["model", "target", "config"])
    rows = []
    for (target, config), record in sorted(cohort.items()):
        network = record.network()
        balance = c.balance_record(network)
        scores = judged.loc[(c.GPT6, target, config)]
        if int(scores.judge_repeats) != 3:
            raise ValueError(f"Expected three assessments: {record.key}")
        if int(scores.n_steps) != len(network["reactions"]):
            raise ValueError(f"Judge and network reaction inventories differ: {record.key}")
        has_reference = target in c.BENCHMARK_TARGETS
        reference = c.reference_metrics(record) if has_reference else {}
        rows.append(dict(
            target=target, model=c.GPT6, config=config,
            report_source=c.REPORT_LABELS[config],
            has_chemorigins_reference=has_reference,
            **{criterion: float(scores[criterion]) for criterion in c.JUDGE_CRITERIA},
            recall=reference.get("recall", ""), novelty=reference.get("novelty", ""),
            atom_charge_balance=balance["atom_charge_balance"],
            n_steps=balance["n_steps"], n_checked=balance["n_checked"],
            judge_repeats=int(scores.judge_repeats), path=record.relative_path,
            network_sha256=c.digest(network)))
    return rows


def plotted_values(rows) -> list[dict]:
    values = []
    for row in rows:
        for axis, (metric, multiplier) in enumerate(zip(c.FIGURE2_METRICS, MULTIPLIERS), 1):
            measured = row[metric]
            if measured == "":
                plotted, status = 0.0, "no_reference_display_zero"
            else:
                if not 0 <= measured <= 5 / multiplier:
                    raise ValueError(f"Score out of range: {row['target']} {metric}")
                plotted, status = measured * multiplier, "measured"
            values.append(dict(target=row["target"], config=row["config"],
                               report_source=row["report_source"], axis_order=axis,
                               metric=metric, axis_label=c.METRIC_LABELS[metric],
                               source_value=measured, plot_multiplier=multiplier,
                               plotted_value=plotted, value_status=status))
    return values


def areas(values) -> tuple[list[str], list[dict]]:
    polygon = {}
    for config in c.REPORT_CONFIGS:
        for target in c.TARGETS_20:
            radii = [row["plotted_value"] for row in sorted(
                (v for v in values if v["target"] == target and v["config"] == config),
                key=lambda row: row["axis_order"])]
            if len(radii) != 6:
                raise ValueError("Each polygon needs all six axes")
            polygon[target, config] = 0.5 * math.sin(2 * math.pi / 6) * sum(
                radii[i] * radii[(i + 1) % 6] for i in range(6))
    combined = {target: sum(polygon[target, config] for config in c.REPORT_CONFIGS)
                for target in c.TARGETS_20}
    order = sorted(c.TARGETS_20, key=lambda t: (-combined[t], t.replace("L_", "")))
    rank = {target: index + 1 for index, target in enumerate(order)}
    rows = [dict(rank=rank[target], target=target, config=config,
                 report_source=c.REPORT_LABELS[config],
                 area_score_squared=polygon[target, config],
                 combined_area_score_squared=combined[target])
            for target in order for config in c.REPORT_CONFIGS]
    return order, rows


def verify(rows, values, order, area_rows) -> c.Checks:
    checks = c.Checks("Extended Data Figs. 6 and 7")
    checks.equal("networks", len(rows), 40)
    checks.equal("plotted values", len(values), 240)
    checks.equal("targets without a ChemOrigins reference",
                 sum(not row["has_chemorigins_reference"] for row in rows) // 2, 12)
    checks.equal("display zeros", sum(v["value_status"] == "no_reference_display_zero"
                                      for v in values), 12 * 2 * 2)
    checks.equal("panel order", order, PUBLISHED_ORDER)
    checks.equal("the smallest combined area is histidine's", order[-1], "Histidine")

    benchmark = [row for row in rows if row["has_chemorigins_reference"]]
    for criterion, published in PUBLISHED_BENCHMARK_MEANS.items():
        value = c.mean(c.mean(row[criterion] for row in benchmark
                              if row["target"] == target)
                       for target in c.BENCHMARK_TARGETS)
        checks.equal(f"report-guided GPT-6 mean {c.METRIC_LABELS[criterion]} "
                     "over the benchmark targets", round(value, 2), published, 5.1e-3)
    balance = c.mean(c.mean(row["atom_charge_balance"] for row in benchmark
                            if row["target"] == target)
                     for target in c.BENCHMARK_TARGETS) * 100
    checks.equal("report-guided GPT-6 reactions that balance (%)",
                 round(balance, 2), PUBLISHED_BENCHMARK_BALANCE, 5.1e-3)
    return checks


def build(output=None):
    rows = profiles()
    values = plotted_values(rows)
    order, area_rows = areas(values)
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "target_profiles.csv", rows)
        c.write_csv(output / "target_radar_values.csv", values)
        c.write_csv(output / "target_radar_areas.csv", area_rows)
    return rows, values, order, area_rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    results = build(output)
    print(f"Wrote the twenty target profiles to {output}")
    return verify(*results).report()


if __name__ == "__main__":
    raise SystemExit(main())
