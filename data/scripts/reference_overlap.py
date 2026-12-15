"""Supplementary Tables 1, 2 and 3: inventory and ChemOrigins comparison.

Covers the 40 report-guided GPT-6 networks for the twenty canonical amino acids
(run 1, attempt 3).

  Table 1   unique recorded reactions, fully resolved reactions and pathways
  Table 2   target coverage, with the eight curated ChemOrigins references
  Table 3a  exact reaction matching against the frozen ChemOrigins snapshot
  Table 3b  mean DRFP recall, precision and novelty over the eight benchmark targets

A reaction is the directed set of its net reactants and products after unchanged
species are cancelled, with molecules identified by canonical SMILES without
stereochemistry. A pathway is the unordered set of its distinct net reactions.
Participants whose structure cannot be resolved keep a network-specific key and
are never matched against the reference.

An exact non-match is not a claim of chemical novelty: representation,
protonation, tautomer and step granularity all break exact equality.

Outputs
    inventory_by_target.csv, inventory_by_report.csv, inventory_summary.csv
    reaction_signatures.csv, pathway_signatures.csv, reference_records.csv
    target_coverage.csv, reference_overlap.csv, reference_drfp_means.csv

    python data/scripts/reference_overlap.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict

import common as c

# Supplementary Table 1 and the abstract.
PUBLISHED_INVENTORY = dict(networks=40, reaction_occurrences=706, unique_reactions=516,
                           fully_resolved_unique_reactions=370, unique_pathways=320)
# Supplementary Table 3a: report source -> (networks, resolved, matched, unmatched, percent).
PUBLISHED_OVERLAP = {
    "deep_research_claudeopus5.5": (20, 238, 22, 216, 90.76),
    "deep_research_gpt6": (20, 206, 14, 192, 93.20),
    "both": (40, 370, 24, 346, 93.51),
}
# Supplementary Table 3b: report source -> (recall, precision, novelty, reference >= 0.75).
PUBLISHED_DRFP = {"deep_research_claudeopus5.5": (0.49, 0.30, 0.70, 0.27),
                  "deep_research_gpt6": (0.43, 0.31, 0.69, 0.24)}
PUBLISHED_DRFP_POOLED = {"recall": 2.32, "novelty": 3.46}
# The frozen reference snapshot, as the paper describes it.
PUBLISHED_REFERENCE = dict(public_annotations=380, public_parseable=357,
                           public_unparseable=23, public_empty_net=2,
                           local_modules=9, local_records=77,
                           unique_eligible_signatures=358)


def collect() -> tuple[list, dict]:
    """Molecule, reaction and pathway identities of the 40 Figure 3 networks."""
    records = []
    for (target, config), record in sorted(c.figure3_cohort().items()):
        identities = c.NetworkIdentities(record.network(), record.key)
        records.append(dict(target=target, config=config, record=record,
                            network_key=record.key, identities=identities))
    return records, {r["network_key"]: r for r in records}


def summarize(records) -> dict:
    """Deduplicate within the group; never sum the rows of other groups."""
    reactions, pathways, unresolved = set(), set(), set()
    occurrences = 0
    for record in records:
        identities = record["identities"]
        reactions |= identities.net_reactions
        pathways |= identities.pathways
        unresolved |= {s for s in identities.net_reactions if c.is_unresolved(s)}
        occurrences += len(identities.reactions)
    return dict(networks=len(records), reaction_occurrences=occurrences,
                unique_reactions=len(reactions),
                fully_resolved_unique_reactions=len(reactions - unresolved),
                unresolved_unique_reactions=len(unresolved),
                unique_pathways=len(pathways))


def reference_records() -> tuple[list, dict]:
    """Parse the frozen public annotations and the local reference modules."""
    rows, lookup = [], defaultdict(list)

    def add(reference_id, source_type, path, signature, reason, smiles):
        parsed = signature is not None
        eligible = parsed and all(signature)
        if parsed and not eligible:
            reason = "Empty net reactant or product set after spectator cancellation"
        rows.append(dict(reference_id=reference_id, source_type=source_type,
                         source_path=path.relative_to(c.ROOT).as_posix(),
                         parsed=parsed, eligible=bool(eligible), exclusion_reason=reason,
                         reaction_smiles=smiles,
                         signature_sha256=c.digest(signature) if parsed else "",
                         net_inputs=json.dumps(signature[0]) if parsed else "",
                         net_outputs=json.dumps(signature[1]) if parsed else ""))
        if eligible:
            lookup[signature].append(reference_id)

    public_paths = sorted((c.CHEMORIGINS_DIR / "conditions").glob("*.json"))
    for path in public_paths:
        record = json.loads(path.read_text())
        smiles = record.get("smiles", "")
        sides = smiles.split(">>")
        signature, reason = None, ""
        if len(sides) != 2 or not all(sides):
            reason = "Missing or invalid reaction SMILES"
        else:
            parts = [[c.smiles_identity(s) for s in side.split(".")] for side in sides]
            if any(part is None for side in parts for part in side):
                reason = "Unresolved molecule"
            else:
                signature = c.net_signature(*parts)
        add("public_annotations:" + (record.get("key") or path.stem),
            "public_annotation", path, signature, reason, smiles)

    local_paths = sorted(c.VALIDATOR_DIR.glob("pbmdl-*.json"))
    for path in local_paths:
        for record in json.loads(path.read_text())["reactions"]:
            sides, reason = [], ""
            for side in ("reactants", "products"):
                identities = []
                for participant in record[side]:
                    value = (c.identity(participant["inchi"]) if participant.get("inchi")
                             else None)
                    if value is None and participant.get("smiles"):
                        value = c.smiles_identity(participant["smiles"])
                    identities.append(value)
                sides.append(identities)
            flat = [value for side in sides for value in side]
            signature = None if any(v is None for v in flat) else c.net_signature(*sides)
            if signature is None:
                reason = "Unparseable participant structure"
            add(f"local_modules:{path.stem}:{record['reaction']['key']}", "local_module",
                path, signature, reason, record["reaction"].get("smiles", ""))

    counts = dict(
        public_annotations=len(public_paths),
        public_parseable=sum(r["parsed"] for r in rows
                             if r["source_type"] == "public_annotation"),
        public_unparseable=sum(not r["parsed"] for r in rows
                               if r["source_type"] == "public_annotation"),
        public_empty_net=sum(r["parsed"] and not r["eligible"] for r in rows
                             if r["source_type"] == "public_annotation"),
        local_modules=len(local_paths),
        local_records=sum(r["source_type"] == "local_module" for r in rows),
        unique_eligible_signatures=len(lookup),
        snapshot_commit=(c.CHEMORIGINS_DIR / "SNAPSHOT_COMMIT.txt").read_text().splitlines()[0],
    )
    return rows, dict(rows=rows, lookup=lookup, counts=counts)


def match_reactions(records, lookup) -> list[dict]:
    """One row per unique recorded reaction, with its reference classification."""
    signatures, memberships = {}, defaultdict(list)
    for record in records:
        for row in record["identities"].reaction_rows:
            signature = (tuple(json.loads(row["net_inputs"])),
                         tuple(json.loads(row["net_outputs"])))
            if not any(signature):
                continue
            signatures[row["signature_sha256"]] = signature
            memberships[row["signature_sha256"]].append(
                dict(network_key=record["network_key"], target=record["target"],
                     config=record["config"], reaction_id=row["reaction_id"]))
    matches = []
    for key, signature in sorted(signatures.items()):
        unresolved = c.is_unresolved(signature)
        eligible = not unresolved and all(signature)
        references = sorted(lookup.get(signature, [])) if eligible else []
        matches.append(dict(
            signature_sha256=key, net_inputs=json.dumps(signature[0]),
            net_outputs=json.dumps(signature[1]), unresolved_identity=unresolved,
            eligible=bool(eligible),
            comparison_status="excluded" if not eligible
            else ("exact_match" if references else "no_exact_match"),
            exclusion_reason="Unresolved participant identity" if unresolved else "",
            matching_reference_ids=json.dumps(references),
            occurrence_count=len(memberships[key]),
            targets=";".join(sorted({m["target"] for m in memberships[key]})),
            configs=";".join(sorted({m["config"] for m in memberships[key]})),
            source_memberships=json.dumps(sorted(
                memberships[key], key=lambda m: (m["network_key"], m["reaction_id"])))))
    return matches


def overlap_rows(matches) -> list[dict]:
    rows = []
    for config in [*c.REPORT_CONFIGS, None]:
        subset = [m for m in matches
                  if config is None or config in m["configs"].split(";")]
        eligible = [m for m in subset if m["eligible"]]
        matched = sum(m["comparison_status"] == "exact_match" for m in eligible)
        rows.append(dict(
            report_source="Both reports" if config is None else c.REPORT_LABELS[config],
            config=config or "both", networks=40 if config is None else 20,
            unique_reactions=len(subset), resolved_reactions=len(eligible),
            exact_matches=matched, no_exact_match=len(eligible) - matched,
            unmatched_percent=100 * (len(eligible) - matched) / len(eligible)))
    return rows


def drfp_means() -> tuple[list[dict], dict]:
    """Supplementary Table 3b: DRFP measures over the eight benchmark targets."""
    cohort = c.figure2_cohort()
    columns = ["recall", "precision", "novelty", "recall_075"]
    per_network = {}
    for config in c.REPORT_CONFIGS:
        for target in c.BENCHMARK_TARGETS:
            per_network[target, config] = c.reference_metrics(cohort[c.GPT6, target, config])
    rows = []
    for config in c.REPORT_CONFIGS:
        values = {column: c.mean(per_network[target, config][column]
                                 for target in c.BENCHMARK_TARGETS) for column in columns}
        rows.append(dict(report_source=c.REPORT_LABELS[config], config=config,
                         n_networks=len(c.BENCHMARK_TARGETS), **values))
    pooled = {column: c.mean(c.mean(per_network[target, config][column]
                                    for config in c.REPORT_CONFIGS)
                             for target in c.BENCHMARK_TARGETS) * 5
              for column in ("recall", "novelty")}
    rows.append(dict(report_source="Both reports (0-5 scale)", config="report_supplied",
                     n_networks=2 * len(c.BENCHMARK_TARGETS),
                     recall=pooled["recall"], precision="", novelty=pooled["novelty"],
                     recall_075=""))
    return rows, pooled


def target_coverage() -> list[dict]:
    """Which targets have a curated ChemOrigins reference module in validator/."""
    modules = {path.stem.split("-", 2)[2].replace("-", "_"): path.name
               for path in sorted(c.VALIDATOR_DIR.glob("pbmdl-*.json"))}
    return [dict(target=c.display_target(target),
                 chemorigins_reference=target in modules,
                 reference_module=modules.get(target, "")) for target in c.TARGETS_20]


def verify(summary, by_target, by_config, overlap, references, coverage,
           drfp, pooled) -> c.Checks:
    checks = c.Checks("Supplementary Tables 1-3")
    for field, published in PUBLISHED_INVENTORY.items():
        checks.equal(f"Table 1, all 40 networks: {field}", summary[field], published)
    checks.equal("Table 1: unresolved unique reactions",
                 summary["unresolved_unique_reactions"], 146)
    checks.equal("targets", len(by_target), 20)
    checks.ok("every target pools two networks",
              all(row["networks"] == 2 for row in by_target))
    checks.ok("unique counts are never the sum of the report-source rows",
              summary["unique_reactions"] < sum(row["unique_reactions"]
                                                for row in by_config))
    checks.equal("Table 2: targets with a curated reference",
                 sum(row["chemorigins_reference"] for row in coverage), 8)
    checks.ok("Table 2: the benchmark targets are exactly those with a module",
              {c.normalize_target(row["target"]) for row in coverage
               if row["chemorigins_reference"]} == set(c.BENCHMARK_TARGETS))

    for field, published in PUBLISHED_REFERENCE.items():
        checks.equal(f"ChemOrigins snapshot: {field}", references["counts"][field], published)
    for row in overlap:
        networks, resolved, matched, unmatched, percent = PUBLISHED_OVERLAP[row["config"]]
        label = f"Table 3a, {row['report_source']}"
        checks.equal(f"{label}: networks", row["networks"], networks)
        checks.equal(f"{label}: resolved reactions", row["resolved_reactions"], resolved)
        checks.equal(f"{label}: exact matches", row["exact_matches"], matched)
        checks.equal(f"{label}: no exact match", row["no_exact_match"], unmatched)
        checks.equal(f"{label}: unmatched (%)", round(row["unmatched_percent"], 2),
                     percent, 5.1e-3)

    for row in drfp:
        if row["config"] not in PUBLISHED_DRFP:
            continue
        published = PUBLISHED_DRFP[row["config"]]
        for column, value in zip(["recall", "precision", "novelty", "recall_075"], published):
            checks.equal(f"Table 3b, {row['report_source']}: {column}",
                         round(row[column], 2), value, 5.1e-3)
    for metric, published in PUBLISHED_DRFP_POOLED.items():
        checks.equal(f"Table 3b, both reports (0-5): {metric}",
                     round(pooled[metric], 2), published, 5.1e-3)
    return checks


def build(output=None):
    records, _ = collect()
    references_rows, references = reference_records()
    matches = match_reactions(records, references["lookup"])
    summary = summarize(records)
    by_target = [dict(target=c.display_target(target),
                      **summarize([r for r in records if r["target"] == target]))
                 for target in sorted(c.TARGETS_20, key=lambda t: t.removeprefix("L_"))]
    by_config = [dict(report_source=c.REPORT_LABELS[config],
                      **summarize([r for r in records if r["config"] == config]))
                 for config in c.REPORT_CONFIGS]
    overlap = overlap_rows(matches)
    coverage = target_coverage()
    drfp, pooled = drfp_means()
    pathways = [row for record in records for row in record["identities"].pathway_rows]
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "inventory_by_target.csv", by_target)
        c.write_csv(output / "inventory_by_report.csv", by_config)
        c.write_csv(output / "inventory_summary.csv", [dict(scope="all 40 networks", **summary)])
        c.write_csv(output / "reaction_signatures.csv", matches)
        c.write_csv(output / "pathway_signatures.csv", pathways)
        c.write_csv(output / "reference_records.csv", references_rows)
        c.write_csv(output / "target_coverage.csv", coverage)
        c.write_csv(output / "reference_overlap.csv", overlap)
        c.write_csv(output / "reference_drfp_means.csv", drfp)
        c.write_json(output / "reference_snapshot.json", references["counts"])
    return summary, by_target, by_config, overlap, references, coverage, drfp, pooled


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    results = build(output)
    print(f"Wrote inventory and ChemOrigins comparison tables to {output}")
    return verify(*results).report()


if __name__ == "__main__":
    raise SystemExit(main())
