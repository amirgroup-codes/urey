"""Supplementary Tables 7 and 18: Critic Agent confidence.

Table 18 summarises the network-level confidence of the terminal (highest
numbered) attempt of each run, for the three backbones, the three iterative
configurations and the eight benchmark targets. The single-prompt baseline has
no Critic score.

Table 7 ranks the twenty targets by the highest pathway confidence in either
report-guided GPT-6 network. The ranking selected the targets shown in Figure 4.

Outputs
    table18_critic_confidence.csv   one row per backbone and configuration
    critic_attempt_confidence.csv   every numbered attempt
    table7_target_ranking.csv       the twenty ranked targets

    python data/scripts/critic_scores.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import statistics
from decimal import ROUND_HALF_UP, Decimal

import common as c

THRESHOLD = 0.9
CRITIC_CONFIGS = [c.NO_REPORT, *c.REPORT_CONFIGS]
CONFIG_LABELS = {c.NO_REPORT: "No report", "deep_research_claudeopus5.5": "Claude.ai report",
                 "deep_research_gpt6": "ChatGPT report"}

# Supplementary Table 18: (backbone, configuration) -> (mean, SD, min, max, n >= 0.9).
PUBLISHED_CONFIDENCE = {
    ("gpt41_direct_azure", c.NO_REPORT): (0.75, 0.15, 0.50, 0.98, 2),
    ("gpt41_direct_azure", "deep_research_claudeopus5.5"): (0.78, 0.11, 0.65, 0.94, 2),
    ("gpt41_direct_azure", "deep_research_gpt6"): (0.78, 0.10, 0.60, 0.90, 1),
    ("gpt5.4_xhigh_azure", c.NO_REPORT): (0.76, 0.08, 0.60, 0.85, 0),
    ("gpt5.4_xhigh_azure", "deep_research_claudeopus5.5"): (0.79, 0.05, 0.70, 0.84, 0),
    ("gpt5.4_xhigh_azure", "deep_research_gpt6"): (0.76, 0.13, 0.54, 0.89, 0),
    ("gpt6_xhigh_azure", c.NO_REPORT): (0.74, 0.07, 0.60, 0.81, 0),
    ("gpt6_xhigh_azure", "deep_research_claudeopus5.5"): (0.78, 0.14, 0.43, 0.88, 0),
    ("gpt6_xhigh_azure", "deep_research_gpt6"): (0.80, 0.05, 0.70, 0.88, 0),
}
# Table 18 caption: attempts reaching the threshold, out of all numbered attempts.
PUBLISHED_ATTEMPTS = {"gpt41_direct_azure": (5, 67), "gpt5.4_xhigh_azure": (0, 72),
                      "gpt6_xhigh_azure": (0, 72)}
# Supplementary Table 7: target -> (rank, ChatGPT report, Claude.ai report, maximum).
PUBLISHED_RANKING = {
    "Leucine": (1, 0.93, 0.91, 0.93), "Isoleucine": (2, 0.91, 0.83, 0.91),
    "Valine": (2, 0.89, 0.91, 0.91), "Glycine": (2, 0.91, 0.89, 0.91),
    "Aspartate": (5, 0.90, 0.89, 0.90), "L_Alanine": (5, 0.90, 0.89, 0.90),
    "Histidine": (7, 0.89, 0.84, 0.89), "Methionine": (7, 0.84, 0.89, 0.89),
    "Tyrosine": (7, 0.89, 0.85, 0.89), "Phenylalanine": (10, 0.88, 0.88, 0.88),
    "Asparagine": (11, 0.87, 0.83, 0.87), "Glutamate": (11, 0.87, 0.81, 0.87),
    "L_Proline": (13, 0.85, 0.82, 0.85), "Serine": (13, 0.82, 0.85, 0.85),
    "Tryptophan": (13, 0.84, 0.85, 0.85), "Threonine": (16, 0.83, 0.82, 0.83),
    "Lysine": (17, 0.81, 0.51, 0.81), "Cysteine": (18, 0.75, 0.66, 0.75),
    "Arginine": (19, 0.74, 0.45, 0.74), "Glutamine": (20, 0.57, 0.49, 0.57),
}


def two_decimals(value) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def attempt_confidence() -> list[dict]:
    """Network-level Critic confidence of every numbered attempt."""
    rows = []
    for record in c.iter_attempts(configs=CRITIC_CONFIGS, targets=c.BENCHMARK_TARGETS):
        document = record.load()
        confidence = document["evaluation"]["overall_confidence"]
        if not 0 <= confidence <= 1:
            raise ValueError(f"Confidence outside 0-1: {record.path}")
        rows.append(dict(model=record.model, model_label=c.MODELS[record.model],
                         config=record.config, config_label=CONFIG_LABELS[record.config],
                         target=record.target, run=record.run, attempt=record.attempt,
                         confidence=confidence, path=record.relative_path))
    return rows


def confidence_table(attempts) -> list[dict]:
    terminal = {}
    for row in attempts:
        key = (row["model"], row["config"], row["target"], row["run"])
        if key not in terminal or row["attempt"] > terminal[key]["attempt"]:
            terminal[key] = row
    rows = []
    for model in c.MODELS:
        for config in CRITIC_CONFIGS:
            finals = [row for key, row in terminal.items()
                      if key[0] == model and key[1] == config]
            every = [row for row in attempts
                     if row["model"] == model and row["config"] == config]
            values = [row["confidence"] for row in finals]
            rows.append(dict(
                model=model, model_label=c.MODELS[model], config=config,
                config_label=CONFIG_LABELS[config], n_runs=len(finals),
                terminal_mean=statistics.mean(values),
                terminal_sample_sd=statistics.stdev(values),
                terminal_min=min(values), terminal_max=max(values),
                terminal_n_ge_threshold=sum(value >= THRESHOLD for value in values),
                n_attempts=len(every),
                attempt_n_ge_threshold=sum(row["confidence"] >= THRESHOLD for row in every)))
    return rows


def target_ranking() -> list[dict]:
    """The highest pathway confidence in each report-guided GPT-6 network."""
    cohort = c.figure3_cohort()
    maxima = {}
    for (target, config), record in cohort.items():
        evaluations = record.load()["evaluation"]["pathway_evaluations"]
        maxima[target, config] = max(row["overall_confidence"] for row in evaluations)
    best = {target: max(maxima[target, config] for config in c.REPORT_CONFIGS)
            for target in c.TARGETS_20}
    rows = []
    for target in sorted(c.TARGETS_20, key=lambda t: (-best[t], t)):
        rows.append(dict(
            rank=1 + sum(value > best[target] for value in best.values()),
            target=c.display_target(target),
            chatgpt_report=maxima[target, "deep_research_gpt6"],
            claude_report=maxima[target, "deep_research_claudeopus5.5"],
            maximum=best[target]))
    return rows


def verify(table18, attempts, ranking) -> c.Checks:
    checks = c.Checks("Supplementary Tables 7 and 18")
    checks.equal("terminal runs", sum(row["n_runs"] for row in table18), 72)
    for row in table18:
        published = PUBLISHED_CONFIDENCE[row["model"], row["config"]]
        label = f"Table 18, {row['model_label']} {row['config_label']}"
        checks.equal(f"{label}: runs", row["n_runs"], 8)
        checks.equal(f"{label}: mean", two_decimals(row["terminal_mean"]), published[0], 1e-9)
        checks.equal(f"{label}: SD", two_decimals(row["terminal_sample_sd"]), published[1], 1e-9)
        checks.equal(f"{label}: minimum", two_decimals(row["terminal_min"]), published[2], 1e-9)
        checks.equal(f"{label}: maximum", two_decimals(row["terminal_max"]), published[3], 1e-9)
        checks.equal(f"{label}: at or above the threshold",
                     row["terminal_n_ge_threshold"], published[4])
    for model, (reached, total) in PUBLISHED_ATTEMPTS.items():
        rows = [row for row in table18 if row["model"] == model]
        checks.equal(f"{c.MODELS[model]}: numbered attempts",
                     sum(row["n_attempts"] for row in rows), total)
        checks.equal(f"{c.MODELS[model]}: attempts reaching the threshold",
                     sum(row["attempt_n_ge_threshold"] for row in rows), reached)

    checks.equal("Table 7: ranked targets", len(ranking), 20)
    for row in ranking:
        target = c.normalize_target(row["target"])
        rank, chatgpt, claude, maximum = PUBLISHED_RANKING[target]
        label = f"Table 7, {row['target']}"
        checks.equal(f"{label}: rank", row["rank"], rank)
        checks.equal(f"{label}: ChatGPT report", two_decimals(row["chatgpt_report"]),
                     chatgpt, 1e-9)
        checks.equal(f"{label}: Claude.ai report", two_decimals(row["claude_report"]),
                     claude, 1e-9)
        checks.equal(f"{label}: maximum", two_decimals(row["maximum"]), maximum, 1e-9)
    selected = {row["target"] for row in ranking
                if row["rank"] <= 3 and row["target"] not in {"Glycine", "L-Alanine"}}
    checks.ok("Figure 4 shows the three highest-ranked eligible targets",
              selected == {"Leucine", "Isoleucine", "Valine"}, ", ".join(sorted(selected)))
    return checks


def build(output=None):
    attempts = attempt_confidence()
    table18 = confidence_table(attempts)
    ranking = target_ranking()
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "table18_critic_confidence.csv", table18)
        c.write_csv(output / "critic_attempt_confidence.csv", attempts)
        c.write_csv(output / "table7_target_ranking.csv", ranking)
    return table18, attempts, ranking


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    results = build(output)
    print(f"Wrote the Critic confidence tables to {output}")
    return verify(*results).report()


if __name__ == "__main__":
    raise SystemExit(main())
