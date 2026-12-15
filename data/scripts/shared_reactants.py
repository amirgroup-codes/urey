"""Figure 3 and Supplementary Table 5: reactants shared across targets.

A reactant is counted when its structure parses, its node is not the target, and
it is an input to at least one recorded reaction. Starting materials and
inorganic species qualify. Each structure counts once per network, over the 40
report-guided GPT-6 networks (two per target, attempt 3).

Names come from the source networks: the most frequent label, ties broken by
length and then alphabetically.

Outputs
    figure3_reactants.csv        every identified reactant, with per-target counts
    figure3_heatmap.csv          the plotted cells (reactant x target)
    figure3_molecule_nodes.csv   every molecule node, with its eligibility
    table5_shared_reactants.csv  reactants used for two or more targets

    python data/scripts/shared_reactants.py [--output-dir DIR]
"""
from __future__ import annotations

import argparse
from collections import Counter

import common as c

NETWORKS_PER_TARGET = 2
SOURCE_COUNT = len(c.TARGETS_20) * NETWORKS_PER_TARGET
DISPLAY_LIMIT = 32  # the figure keeps the 32 most prevalent species and all ties
SULFUR_TARGETS = {"Cysteine", "Methionine"}

# Results: reactant -> (networks, targets). None where the text gives no target count.
PUBLISHED_COUNTS = {"ammonia": (40, 20), "water": (40, 20), "hydrogen cyanide": (39, 20),
                    "hydrogen": (28, None), "hydrogen sulfide": (24, 14), "methane": (24, 16),
                    "glycine": (10, 7), "glycolaldehyde": (8, None), "pyruvic acid": (6, None)}
# Results: the seven targets whose networks use glycine as a reactant.
PUBLISHED_GLYCINE_TARGETS = {"Serine": 2, "Threonine": 2, "Glutamate": 2, "Glutamine": 1,
                             "L_Alanine": 1, "Tryptophan": 1, "Cysteine": 1}
PUBLISHED_ROWS = 36            # reactants shown in Figure 3
PUBLISHED_CUTOFF = 4           # they appear in at least four networks
PUBLISHED_SULFIDE_NETWORKS = 20  # hydrogen sulfide networks for sulfur-free targets
PUBLISHED_SULFIDE_TARGETS = 12


def molecule_nodes() -> list[dict]:
    rows = []
    for (target, config), record in sorted(c.figure3_cohort().items()):
        network = record.network()
        reactant_ids = {mid for reaction in network["reactions"]
                        for mid in reaction["inputs"]}
        network_key = f"{target}:{config}:attempt{record.attempt}"
        for molecule in network["molecules"]:
            inchi = molecule.get("inchi") or ""
            smiles = c.identity(inchi) or ""
            role = molecule.get("role", "")
            is_reactant = molecule["id"] in reactant_ids
            rows.append(dict(
                target=target, config=config, attempt=record.attempt,
                network_key=network_key, network_file=record.path.name,
                molecule_id=molecule["id"], role=role,
                name=molecule.get("common_name") or molecule.get("iupac_name")
                or molecule["id"],
                inchi=inchi, canonical_smiles=smiles, is_reactant=is_reactant,
                parse_status="parsed" if smiles else ("missing" if not inchi
                                                      else "unparseable"),
                eligible=bool(smiles) and role != "target" and is_reactant))
    return rows


def reactants(nodes) -> list[dict]:
    eligible = [row for row in nodes if row["eligible"]]
    rows = []
    for smiles in sorted({row["canonical_smiles"] for row in eligible}):
        occurrences = [row for row in eligible if row["canonical_smiles"] == smiles]
        networks = {row["network_key"]: row for row in occurrences}
        counts = Counter(row["name"].lower() for row in occurrences)
        name = min(counts, key=lambda value: (-counts[value], len(value), value))
        targets = {row["target"] for row in networks.values()}
        row = dict(canonical_smiles=smiles, name=name,
                   display_name=name[:1].upper() + name[1:],
                   network_count=len(networks), networks_total=SOURCE_COUNT,
                   fraction=len(networks) / SOURCE_COUNT, target_count=len(targets),
                   molecule_node_occurrences=len(occurrences),
                   names=" | ".join(sorted({row["name"] for row in occurrences})),
                   network_membership=" | ".join(sorted(networks)))
        for target in c.TARGETS_20:
            row[f"{target}_count"] = sum(1 for n in networks.values()
                                         if n["target"] == target)
        rows.append(row)
    rows.sort(key=lambda row: (-row["network_count"], row["name"]))
    cutoff = sorted((row["network_count"] for row in rows), reverse=True)[DISPLAY_LIMIT - 1]
    for order, row in enumerate(rows, 1):
        row["all_molecule_order"] = order
        row["shown_in_figure3"] = row["network_count"] >= cutoff
    return rows


def heatmap_cells(rows) -> list[dict]:
    cells = []
    for order, row in enumerate((r for r in rows if r["shown_in_figure3"]), 1):
        for column, target in enumerate(c.TARGETS_20, 1):
            cells.append(dict(figure_row_order=order, molecule_label=row["display_name"],
                              canonical_smiles=row["canonical_smiles"],
                              column_order=column, target=target,
                              target_label=c.display_target(target),
                              network_count=row[f"{target}_count"],
                              networks_total=NETWORKS_PER_TARGET))
        cells.append(dict(figure_row_order=order, molecule_label=row["display_name"],
                          canonical_smiles=row["canonical_smiles"],
                          column_order=len(c.TARGETS_20) + 1, target="All 40",
                          target_label="All 40", network_count=row["network_count"],
                          networks_total=SOURCE_COUNT))
    return cells


def table5(rows) -> list[dict]:
    """Supplementary Table 5: reactants used for two or more targets."""
    shared = []
    for row in rows:
        if row["target_count"] < 2:
            continue
        targets = [f"{c.TARGET_ABBREVIATIONS[target]} ({row[f'{target}_count']})"
                   for target in c.TARGETS_20 if row[f"{target}_count"]]
        shared.append(dict(reactant=row["display_name"], targets=", ".join(targets),
                           n_targets=row["target_count"], networks=row["network_count"],
                           fraction=round(row["fraction"], 2)))
    return shared


def sulfide_usage(rows, nodes) -> dict:
    """Hydrogen sulfide appears for targets that contain no sulfur."""
    sulfide = next(row for row in rows if row["name"] == "hydrogen sulfide")
    networks = {key.split(":")[0] for key in sulfide["network_membership"].split(" | ")}
    sulfur_free = [key for key in sulfide["network_membership"].split(" | ")
                   if key.split(":")[0] not in SULFUR_TARGETS]
    return dict(networks=sulfide["network_count"], targets=sulfide["target_count"],
                sulfur_free_networks=len(sulfur_free),
                sulfur_free_targets=len({key.split(":")[0] for key in sulfur_free}),
                all_targets=sorted(networks))


def verify(nodes, rows, cells, shared, sulfide) -> c.Checks:
    checks = c.Checks("Figure 3 and Supplementary Table 5")
    shown = [row for row in rows if row["shown_in_figure3"]]
    checks.equal("molecule nodes in the 40 networks", len(nodes),
                 sum(len(record.network()["molecules"])
                     for record in c.figure3_cohort().values()))
    checks.equal("reactants shown in Figure 3", len(shown), PUBLISHED_ROWS)
    checks.equal("lowest displayed network count", min(row["network_count"] for row in shown),
                 PUBLISHED_CUTOFF)
    index = {row["name"]: row for row in rows}
    for name, (networks, targets) in PUBLISHED_COUNTS.items():
        checks.equal(f"{name}: networks", index[name]["network_count"], networks)
        if targets is not None:
            checks.equal(f"{name}: targets", index[name]["target_count"], targets)
    glycine = {target: index["glycine"][f"{target}_count"] for target in c.TARGETS_20
               if index["glycine"][f"{target}_count"]}
    checks.equal("glycine: networks by target", glycine, PUBLISHED_GLYCINE_TARGETS)
    checks.equal("hydrogen sulfide networks for sulfur-free targets",
                 sulfide["sulfur_free_networks"], PUBLISHED_SULFIDE_NETWORKS)
    checks.equal("sulfur-free targets using hydrogen sulfide",
                 sulfide["sulfur_free_targets"], PUBLISHED_SULFIDE_TARGETS)

    archived = {row["canonical_smiles"]: row
                for row in c.read_csv(c.FIGURE_DATA / "figure3_all_reactants.csv")}
    differences = [row["name"] for row in rows
                   if row["canonical_smiles"] not in archived
                   or int(archived[row["canonical_smiles"]]["network_count"])
                   != row["network_count"]
                   or (archived[row["canonical_smiles"]]["shown_in_figure3"] == "True")
                   != row["shown_in_figure3"]]
    checks.ok("every reactant matches data/Figure2_3/figure3_all_reactants.csv",
              not differences and len(archived) == len(rows), "; ".join(differences[:4]))
    archived_cells = {(row["molecule_label"], row["target"]): int(row["network_count"])
                      for row in c.read_csv(c.FIGURE_DATA
                                            / "figure3_heatmap_all_molecules.csv")
                      if row["shown_in_figure3"] == "True"}
    mismatched = [key for key, value in archived_cells.items()
                  if value != next(cell["network_count"] for cell in cells
                                   if (cell["molecule_label"], cell["target"]) == key)]
    checks.ok("every plotted heatmap cell matches the archived figure data",
              not mismatched, "; ".join(map(str, mismatched[:3])))
    checks.ok("Supplementary Table 5 lists only reactants used for two or more targets",
              all(row["n_targets"] >= 2 for row in shared) and len(shared) > 0)
    return checks


def build(output=None):
    nodes = molecule_nodes()
    rows = reactants(nodes)
    cells = heatmap_cells(rows)
    shared = table5(rows)
    sulfide = sulfide_usage(rows, nodes)
    if output is not None:
        output = c.output_dir(output)
        c.write_csv(output / "figure3_molecule_nodes.csv", nodes)
        c.write_csv(output / "figure3_reactants.csv", rows)
        c.write_csv(output / "figure3_heatmap.csv", cells)
        c.write_csv(output / "table5_shared_reactants.csv", shared)
        c.write_json(output / "figure3_sulfide_usage.json", sulfide)
    return nodes, rows, cells, shared, sulfide


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    results = build(output)
    print(f"Wrote Figure 3 source tables to {output}")
    return verify(*results).report()


if __name__ == "__main__":
    raise SystemExit(main())
