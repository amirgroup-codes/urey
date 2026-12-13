#!/usr/bin/env python3
"""Export all Figure 3 molecules from the packaged final-attempt measurements.

Run with Python 3 from any directory. Uses only the standard library; does not
modify source measurements, recompute chemistry, or read external networks.
"""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
SOURCE = ROOT / "fig_source/updated/restructured/heatmap"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def export():
    inputs, outputs = {}, {}

    def read(path):
        inputs[str(path.relative_to(ROOT))] = digest(path)
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            return list(reader), reader.fieldnames

    def write(name, rows, fields):
        path = OUT / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        saved, saved_fields = read(path)
        inputs.pop(str(path.relative_to(ROOT)))
        assert saved_fields == fields and len(saved) == len(rows)
        assert saved == [{key: str(row[key]) for key in fields} for row in rows]
        outputs[name] = {"rows": len(rows), "sha256": digest(path)}

    shared, shared_fields = read(SOURCE / "shared_molecules_all.csv")
    plotted, _ = read(SOURCE / "shared_molecules_plotted.csv")
    nodes, node_fields = read(SOURCE / "all_molecule_nodes.csv")
    occurrences, _ = read(SOURCE / "eligible_reactant_occurrences.csv")
    unresolved, _ = read(SOURCE / "unresolved_molecules.csv")
    manifest, manifest_fields = read(SOURCE / "source_manifest.csv")
    final_manifest, _ = read(ROOT / "fig_source/updated/restructured/figure3_last_attempt_source_manifest.csv")
    figure_heatmap, _ = read(ROOT / "fig_source/figure3d_heatmap.csv")
    figure_overall, _ = read(ROOT / "fig_source/figure3d_overall.csv")

    assert manifest == final_manifest
    assert len(manifest) == 40
    assert {r["model"] for r in manifest} == {"gpt6_xhigh_azure"}
    assert {r["attempt"] for r in manifest} == {"3"}
    assert {r["run"] for r in manifest} == {"1"}
    assert {r["config"] for r in manifest} == {"deep_research_claudeopus5.5", "deep_research_gpt6"}
    denominators = Counter(r["target"] for r in manifest)
    assert len(denominators) == 20 and set(denominators.values()) == {2}
    network_manifest = {
        f'{r["target"]}:{r["config"]}:attempt{r["attempt"]}': r for r in manifest
    }
    assert len(network_manifest) == len(manifest)
    assert len(nodes) == sum(int(r["molecules"]) for r in manifest)
    assert len({(r["network_key"], r["molecule_id"]) for r in nodes}) == len(nodes)
    for row in nodes:
        source = network_manifest[row["network_key"]]
        assert all(row[key] == source[key] for key in ("model", "target", "config", "attempt"))
        assert row["network_file"] == Path(source["path"]).name
        eligibility = bool(row["canonical_smiles"] and row["role"] != "target" and row["is_reactant"] == "True")
        assert row["eligible"] == str(eligibility)
    assert Counter(r["network_key"] for r in nodes) == {
        key: int(row["molecules"]) for key, row in network_manifest.items()
    }
    assert occurrences == [r for r in nodes if r["eligible"] == "True"]
    assert unresolved == [r for r in nodes if not r["canonical_smiles"]]

    occurrence_groups = defaultdict(list)
    for row in occurrences:
        occurrence_groups[row["canonical_smiles"]].append(row)
    assert len({r["canonical_smiles"] for r in shared}) == len(shared)
    assert set(occurrence_groups) == {r["canonical_smiles"] for r in shared}
    target_columns = {int(r["column_order"]): r["target"] for r in figure_heatmap}
    targets = [target_columns[i] for i in range(1, 21)]
    assert set(targets) == set(denominators)
    plotted_by_smiles = {r["canonical_smiles"]: (i, r) for i, r in enumerate(plotted, 1)}
    assert len(plotted_by_smiles) == len(plotted)
    cutoff = sorted((int(r["network_count"]) for r in shared), reverse=True)[31]
    assert {r["canonical_smiles"] for r in plotted} == {
        r["canonical_smiles"] for r in shared if int(r["network_count"]) >= cutoff
    }

    all_rows, heat_rows, overall_rows = [], [], []
    for order, row in enumerate(shared, 1):
        smiles = row["canonical_smiles"]
        occurrence_rows = occurrence_groups[smiles]
        networks = {r["network_key"] for r in occurrence_rows}
        counts = Counter(network_manifest[key]["target"] for key in networks)
        assert int(row["network_count"]) == len(networks)
        assert int(row["networks_total"]) == len(manifest)
        assert math.isclose(float(row["fraction"]), len(networks) / len(manifest), abs_tol=1e-12)
        assert int(row["target_count"]) == len(counts)
        assert int(row["molecule_node_occurrences"]) == len(occurrence_rows)
        assert row["network_membership"] == " | ".join(sorted(networks))
        assert row["names"] == " | ".join(sorted({r["name"] for r in occurrence_rows}))
        shown = smiles in plotted_by_smiles
        figure_row, plot_row = plotted_by_smiles.get(smiles, ("", {}))
        if shown:
            assert all(row[key] == plot_row[key] for key in shared_fields)
        label = plot_row.get("plot_label", row["display_name"])
        annotation = dict(all_molecule_order=order, shown_in_figure3=shown,
                          figure_row_order=figure_row, molecule_label=label)
        all_rows.append(dict(**annotation, **row))
        common = dict(figure=3, **annotation, canonical_smiles=smiles)
        for column, target in enumerate(targets, 1):
            count = counts[target]
            assert int(row[target + "_count"]) == count
            assert math.isclose(float(row[target + "_fraction"]), count / denominators[target], abs_tol=1e-12)
            heat_rows.append(dict(**common, column_order=column, target=target,
                                  target_label=target.replace("_", "-"),
                                  network_count=count, networks_total=denominators[target],
                                  network_fraction=count / denominators[target]))
        overall_rows.append(dict(**common, column_order=21, network_count=len(networks),
                                 networks_total=len(manifest), network_fraction=len(networks) / len(manifest)))

    def check_plotted(rows, original, keys):
        observed = {tuple(str(r[k]) for k in keys): r for r in rows if r["shown_in_figure3"]}
        assert len(observed) == len(original)
        for row in original:
            generated = observed[tuple(row[k] for k in keys)]
            for key, value in row.items():
                if key == "panel":
                    continue
                if key == "row_order":
                    assert value == str(generated["figure_row_order"])
                elif key == "network_fraction":
                    assert math.isclose(float(value), generated[key], abs_tol=1e-12)
                else:
                    assert value == str(generated[key]), (key, value, generated[key])

    check_plotted(heat_rows, figure_heatmap, ("canonical_smiles", "target"))
    check_plotted(overall_rows, figure_overall, ("canonical_smiles",))
    annotation_fields = ["all_molecule_order", "shown_in_figure3", "figure_row_order", "molecule_label"]
    write("figure3_all_reactants.csv", all_rows, annotation_fields + shared_fields)
    common_fields = ["figure"] + annotation_fields + ["canonical_smiles", "column_order"]
    write("figure3_heatmap_all_molecules.csv", heat_rows,
          common_fields + ["target", "target_label", "network_count", "networks_total", "network_fraction"])
    write("figure3_overall_all_molecules.csv", overall_rows,
          common_fields + ["network_count", "networks_total", "network_fraction"])

    def annotate_node(row):
        reasons = []
        if not row["canonical_smiles"]:
            reasons.append("missing_structure" if row["parse_status"] == "missing" else "unparseable_structure")
        if row["role"] == "target":
            reasons.append("target_node")
        if row["is_reactant"] != "True":
            reasons.append("not_a_reactant")
        shown = row["canonical_smiles"] in plotted_by_smiles
        return dict(**row, exclusion_reasons=";".join(reasons), shown_in_figure3=shown,
                    contributes_to_figure3=row["eligible"] == "True" and shown)

    extra_node_fields = ["exclusion_reasons", "shown_in_figure3", "contributes_to_figure3"]
    write("figure3_all_molecule_nodes.csv", [annotate_node(r) for r in nodes], node_fields + extra_node_fields)
    write("figure3_individual_reactant_occurrences.csv", [annotate_node(r) for r in occurrences], node_fields + extra_node_fields)
    write("figure3_unresolved_molecules.csv", [annotate_node(r) for r in unresolved], node_fields + extra_node_fields)
    manifest_rows = [dict(network_key=f'{r["target"]}:{r["config"]}:attempt{r["attempt"]}', **r) for r in manifest]
    write("figure3_source_manifest.csv", manifest_rows, ["network_key"] + manifest_fields)

    audit = dict(
        exporter_sha256=digest(Path(__file__)), inputs=inputs, outputs=outputs,
        source_networks=len(manifest), targets=len(targets), networks_per_target=2,
        source_molecule_nodes=len(nodes), eligible_reactant_nodes=len(occurrences),
        unresolved_molecule_nodes=len(unresolved), eligible_structures=len(shared),
        shown_structures=len(plotted), omitted_from_figure_structures=len(shared) - len(plotted),
        deduplicated_structure_network_occurrences=sum(int(r["network_count"]) for r in shared),
        plotted_heatmap_cells_checked=len(figure_heatmap), plotted_overall_values_checked=len(figure_overall),
        checks_passed=[
            "40-network source manifest equals the selected final-attempt manifest",
            "All source molecule nodes retained, with network and molecule identifiers",
            "Eligible and unresolved rows equal their subsets of all molecule nodes",
            "Every eligible molecular identity retained, with no display cutoff",
            "Every overall and per-target count recomputed from individual occurrences",
            "All plotted cells, fractions, labels and row/column orders match the packaged figure CSVs",
            "Every saved CSV was read back and its values checked",
        ],
        definitions=dict(
            cohort="One final attempt-3 GPT-6 network per target/report pair: 20 targets, two report sources, 40 networks.",
            eligible="Parsed non-target molecule node that is an input to at least one recorded reaction; includes starting and inorganic species.",
            molecular_identity="Canonical non-stereochemical SMILES from supplied corrected InChI; charge, protonation and tautomer distinctions retained.",
            count="At most one occurrence of a structural identity per network, even when multiple nodes share the structure.",
            fraction="network_count / networks_total: denominator 2 for a target and 40 overall.",
            shown_in_figure3="Structural identity appears in the plotted 36-species subset; on node rows, eligibility is separate.",
            contributes_to_figure3="Node is eligible and its structural identity appears in Figure 3.",
            figure_row_order="Original plotted row number; blank for species omitted from the figure.",
            unresolved="Retained as individual node rows; no identity or prevalence is inferred for missing or unparseable structures.",
            exclusion_reasons="Semicolon-separated node-level reasons; blank denotes an eligible reactant node.",
        ),
        source_note="The source CSVs and heatmap audit contain 195 eligible identities. The older fig_source/README.md count of 284 is not used.",
    )
    (OUT / "figure3_export_audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {name: value["rows"] for name, value in outputs.items()}


if __name__ == "__main__":
    print(json.dumps(export(), indent=2))
