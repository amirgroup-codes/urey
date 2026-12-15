"""Extended Data Fig. 4: expert reviews beside the AI judge.

Two domain experts scored reactions from ten GPT-6 networks guided by ChatGPT
Deep Research reports (run 1, attempt 3), using the AI judge's rubrics. The
pseudonymised reviews and their inspected mapping to attempt-three reaction IDs
are in `data/expert_evaluation/`.

Aggregation: reviewers are averaged within each matched reaction occurrence, the
occurrences are averaged within each unique reaction, and unique reactions then
carry equal weight. Two reviewed glycine reactions whose participants changed
between attempts are excluded from the comparison but kept in the released
reviews. A reaction is unique by the net-reaction identity of Supplementary
Table 1, so a reaction shared by two targets counts once overall and once in
each target panel.

Outputs
    expert_paired_reactions.csv    180 matched reaction occurrences
    expert_unique_reactions.csv    149 unique reactions
    expert_target_profiles.csv     the ten plotted target panels
    expert_score_summary.csv       mean human and AI scores per criterion

    python data/scripts/expert_comparison.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
from collections import defaultdict

import common as c

CONFIG = "deep_research_gpt6"
TARGETS = ["L_Alanine", "Arginine", "Glutamate", "Glycine", "Histidine", "L_Proline",
           "Serine", "Threonine", "Tryptophan", "Valine"]
CRITERIA = c.JUDGE_CRITERIA  # validity, conditions, step_novelty

# Results and the audit of the released comparison.
PUBLISHED = dict(reviews=220, matched_reviews=218, occurrences=180, unique_reactions=149,
                 target_memberships=161, reviewed_by_both=30, shared_across_targets=9)
PUBLISHED_MEANS = {"validity": (3.97, 3.96), "conditions": (2.03, 3.33),
                   "step_novelty": (1.15, 2.17)}  # (experts, AI judge)


def reaction_signatures() -> dict:
    """Net-reaction identity of every reaction in the ten reviewed networks."""
    cohort = c.figure3_cohort()
    signatures = {}
    for target in TARGETS:
        record = cohort[target, CONFIG]
        identities = c.NetworkIdentities(record.network(), record.key)
        for row in identities.reaction_rows:
            if not any(json_loads_signature(row)):
                raise ValueError(f"Empty net reaction among reviewed reactions: {target}")
            signatures[target, row["reaction_id"]] = row["signature_sha256"]
    return signatures


def json_loads_signature(row):
    import json

    return tuple(json.loads(row["net_inputs"])), tuple(json.loads(row["net_outputs"]))


def matched_reviews() -> list[dict]:
    """Expert reviews, mapped onto the attempt-three reaction they describe."""
    reviews = c.read_csv(c.EXPERT_DIR / "expert_reviews.csv")
    matches = {(row["reviewer"], row["target"], row["source_reaction_id"]): row
               for row in c.read_csv(c.EXPERT_DIR / "reaction_matches.csv")}
    if len(matches) != len(reviews):
        raise ValueError("The mapping must account for every review exactly once")
    mapped = []
    for review in reviews:
        if review["config"] != CONFIG or review["model"] != c.GPT6:
            raise ValueError("Unexpected reviewed network")
        rule = matches[review["reviewer"], review["target"], review["reaction_id"]]
        if rule["status"] != "matched":
            continue
        mapped.append(dict(reviewer=review["reviewer"], target=review["target"],
                           reaction_id=rule["attempt3_reaction_id"],
                           source_reaction_id=review["reaction_id"],
                           validity=int(review["validity"]),
                           conditions=int(review["conditions"]),
                           step_novelty=int(review["novelty"])))
    return mapped


def ai_scores() -> dict:
    steps = c.judge_steps()
    steps = steps[steps.model.eq(c.GPT6) & steps.config.eq(CONFIG)
                  & steps.target.isin(TARGETS)]
    means = steps.groupby(["target", "reaction_id"])[CRITERIA].mean()
    repeats = steps.groupby(["target", "reaction_id"]).run.nunique()
    if not repeats.eq(3).all():
        raise ValueError("Expected three AI assessments of every reviewed reaction")
    return {key: dict(values) for key, values in means.to_dict("index").items()}


def pair(reviews, judge, signatures) -> list[dict]:
    """One row per reviewed attempt-three reaction, with both score vectors."""
    grouped = defaultdict(list)
    for review in reviews:
        grouped[review["target"], review["reaction_id"]].append(review)
    rows = []
    for (target, rid), group in sorted(grouped.items()):
        ai = judge[target, rid]
        rows.append(dict(
            target=target, model=c.GPT6, config=CONFIG, synthesis_run=1,
            synthesis_attempt=3, reaction_id=rid,
            signature_sha256=signatures[target, rid], n_reviewers=len(group),
            reviewers=";".join(sorted(r["reviewer"] for r in group)), n_ai_assessments=3,
            **{f"human_{criterion}": c.mean(r[criterion] for r in group)
               for criterion in CRITERIA},
            **{f"ai_{criterion}": float(ai[criterion]) for criterion in CRITERIA}))
    return rows


def unique_reactions(paired, within_target=False) -> list[dict]:
    """Average matched occurrences before giving each unique reaction equal weight."""
    groups = defaultdict(list)
    for row in paired:
        groups[(row["target"] if within_target else ""), row["signature_sha256"]].append(row)
    result = []
    for (target, signature), rows in sorted(groups.items()):
        targets = sorted({row["target"] for row in rows})
        result.append(dict(
            **({"target": target} if within_target else {}),
            signature_sha256=signature, model=c.GPT6, config=CONFIG, synthesis_run=1,
            synthesis_attempt=3, targets=";".join(targets), n_targets=len(targets),
            source_reactions=";".join(f"{r['target']}:{r['reaction_id']}" for r in rows),
            n_reaction_occurrences=len(rows),
            n_reviews=sum(r["n_reviewers"] for r in rows),
            n_ai_assessments=sum(r["n_ai_assessments"] for r in rows),
            reviewers=";".join(sorted({name for r in rows
                                       for name in r["reviewers"].split(";")})),
            **{f"{rater}_{criterion}": c.mean(r[f"{rater}_{criterion}"] for r in rows)
               for rater in ("human", "ai") for criterion in CRITERIA}))
    return result


def target_profiles(by_target) -> list[dict]:
    profiles = []
    for target in TARGETS:
        group = [row for row in by_target if row["target"] == target]
        profiles.append(dict(
            target=target, model=c.GPT6, config=CONFIG,
            **{f"{rater}_{criterion}": c.mean(row[f"{rater}_{criterion}"] for row in group)
               for rater in ("ai", "human") for criterion in CRITERIA},
            n_reactions=len(group),
            n_reviews=sum(row["n_reviews"] for row in group),
            n_reaction_occurrences=sum(row["n_reaction_occurrences"] for row in group),
            reviewers=";".join(sorted({name for row in group
                                       for name in row["reviewers"].split(";")}))))
    return profiles


def score_summary(unique) -> list[dict]:
    rows = []
    for criterion in [*CRITERIA, "overall"]:
        scores = {}
        for rater in ("human", "ai"):
            if criterion == "overall":
                scores[rater] = [c.mean(row[f"{rater}_{name}"] for name in CRITERIA)
                                 for row in unique]
            else:
                scores[rater] = [row[f"{rater}_{criterion}"] for row in unique]
        rows.append(dict(criterion=criterion,
                         criterion_label=c.METRIC_LABELS.get(criterion, "Overall average"),
                         n_unique_reactions=len(unique),
                         human_mean=c.mean(scores["human"]), ai_mean=c.mean(scores["ai"]),
                         mean_ai_minus_human=c.mean(a - h for a, h
                                                    in zip(scores["ai"], scores["human"]))))
    return rows


def verify(paired, unique, by_target, profiles, summary) -> c.Checks:
    checks = c.Checks("Extended Data Fig. 4: experts and the AI judge")
    reviews = c.read_csv(c.EXPERT_DIR / "expert_reviews.csv")
    checks.equal("released expert reviews", len(reviews), PUBLISHED["reviews"])
    checks.equal("reviews matched to an attempt-three reaction",
                 sum(row["n_reviewers"] for row in paired), PUBLISHED["matched_reviews"])
    checks.equal("matched reaction occurrences", len(paired), PUBLISHED["occurrences"])
    checks.equal("unique reviewed reactions", len(unique), PUBLISHED["unique_reactions"])
    checks.equal("target memberships", len(by_target), PUBLISHED["target_memberships"])
    checks.equal("unique reactions scored by both experts",
                 sum(row["reviewers"] == "Expert 1;Expert 2" for row in unique),
                 PUBLISHED["reviewed_by_both"])
    checks.equal("unique reactions in more than one target",
                 sum(row["n_targets"] > 1 for row in unique),
                 PUBLISHED["shared_across_targets"])
    index = {row["criterion"]: row for row in summary}
    for criterion, (human, ai) in PUBLISHED_MEANS.items():
        label = c.METRIC_LABELS[criterion]
        checks.equal(f"{label}: expert mean", round(index[criterion]["human_mean"], 2),
                     human, 5.1e-3)
        checks.equal(f"{label}: AI judge mean", round(index[criterion]["ai_mean"], 2),
                     ai, 5.1e-3)

    archived = {row["signature_sha256"]: row
                for row in c.read_csv(c.EXPERT_DIR / "unique_reaction_scores.csv")}
    differences = []
    for row in unique:
        stored = archived.get(row["signature_sha256"])
        if stored is None:
            differences.append(row["signature_sha256"][:8])
            continue
        # The released table calls the third criterion `novelty`.
        for rater in ("human", "ai"):
            for criterion in CRITERIA:
                stored_field = f"{rater}_{criterion.removeprefix('step_')}"
                if abs(float(stored[stored_field]) - row[f"{rater}_{criterion}"]) > 1e-9:
                    differences.append(f"{row['signature_sha256'][:8]}:{stored_field}")
        for field in ("targets", "source_reactions", "reviewers"):
            if stored[field] != row[field]:
                differences.append(f"{row['signature_sha256'][:8]}:{field}")
    checks.ok("every unique reaction matches data/expert_evaluation/unique_reaction_scores.csv",
              not differences and len(archived) == len(unique), "; ".join(differences[:4]))
    checks.equal("plotted target panels", len(profiles), 10)
    checks.ok("every panel score is on the 0-5 scale",
              all(0 <= row[f"{rater}_{criterion}"] <= 5 for row in profiles
                  for rater in ("ai", "human") for criterion in CRITERIA))
    return checks


def build(output=None):
    signatures = reaction_signatures()
    paired = pair(matched_reviews(), ai_scores(), signatures)
    unique = unique_reactions(paired)
    by_target = unique_reactions(paired, within_target=True)
    profiles = target_profiles(by_target)
    summary = score_summary(unique)
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "expert_paired_reactions.csv", paired)
        c.write_csv(output / "expert_unique_reactions.csv", unique)
        c.write_csv(output / "expert_target_reactions.csv", by_target)
        c.write_csv(output / "expert_target_profiles.csv", profiles)
        c.write_csv(output / "expert_score_summary.csv", summary)
    return paired, unique, by_target, profiles, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    results = build(output)
    print(f"Wrote the expert comparison tables to {output}")
    return verify(*results).report()


if __name__ == "__main__":
    raise SystemExit(main())
