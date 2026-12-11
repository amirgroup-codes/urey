# Full source data for Figures 2 and 3

These CSV exports correspond to the current manuscript's `Figures/Fig2.pdf`
and `Figures/Fig3.pdf`. Original measurements, artwork and manuscript files are
unchanged. CSV files use UTF-8, one header row and one observation per row.

## Figure 2

Start with **`figure2_scores.csv`**, which contains both the overall averages
shown in the figure and the individual observations used to calculate them.
Use `row_type` to distinguish averages from individual scores. The observation
unit depends on the metric; do not average all rows together.

| File | Rows | Contents |
| --- | ---: | --- |
| `figure2_scores.csv` | 14,835 | All six criteria: 54 `overall_average` rows and 14,781 `individual` records, with native and plot-scaled values. |
| `figure2_overall_averages.csv` | 54 | The exact displayed averages, weighting and provenance from the three model panels. |
| `figure2_raw_judge_scores.csv` | 3,825 | Original reaction/assessment records, each retaining all three judge ratings. |
| `figure2_network_scores.csv` | 96 | One network per row, with all six network-level scores, counts and source identifiers. |
| `figure2_reaction_balance.csv` | 1,275 | Every generated reaction's balance classification, inputs, outputs and unchecked reason. |
| `figure2_source_manifest.csv` | 200 | Source files, SHA-256 hashes and roles. |

The cohort comprises 96 networks: eight benchmark amino acid targets, three
GPT backbones and four source configurations. The two report configurations
are combined into the figure's single **Report supplied** condition. Each
report source receives equal weight within a target, then each target receives
equal weight. Single-prompt and No Report each use eight networks per model;
Report supplied uses sixteen.

| Criterion | Individual observation and aggregation |
| --- | --- |
| Reaction validity | One 0–5 rating for each reaction and each judge assessment. Average reactions within each assessment, then the three assessments within each network. |
| Early-Earth condition realism | Same observation unit and averaging as reaction validity. |
| Reaction novelty | Same observation unit and averaging as reaction validity. |
| ChemOrigins recall | Best-match similarity for each curated reference reaction. The archived pipeline rounds individual scores to four decimals and rounds their network mean to four decimals. |
| ChemOrigins novelty | One minus the best-match similarity for each generated reaction. The network score uses the full-precision reaction similarities. |
| Atom and charge balance | A checked reaction contributes 1 if balanced and 0 otherwise. Unchecked reactions remain explicitly identified and do not enter the denominator. |

Reference metrics and balance are native fractions from 0 to 1, multiplied
by five only for the plotted scale. Judge ratings already use the 0–5 scale.
Judge repeats assess the same fixed network and are retained separately in
the raw data.

For exact recall reproduction, sort the individual reference-reaction records
within each network by `source_observation_order`, then use
`round(sum(scores) / len(scores), 4)`. This preserves the archived calculation's
floating-point summation order at rounding ties. The exported overall and
network values retain the original results.

The individual records include 3,825 ratings for each of the three judge
criteria, 756 reference-reaction recall scores, 1,275 generated-reaction
novelty scores and 1,275 balance classifications. Of the balance records,
48 are unchecked and have blank scores. Missing best-match IDs in the
corrected reference records mean the archived analysis retained the score
but did not record the matching reaction's ID.

In `figure2_scores.csv`, `score` is the native value and `plotted_value` is
`score * plot_multiplier`. `judge_repeat` identifies assessments 1–3;
`network_run` identifies the synthesis run. In the unmodified raw judge
table, `run` instead means the assessment repeat and `config` uses A for
Single-prompt, B for No Report, C for Claude Opus 5.5 reports and D for
GPT-6 reports. The combined table expands these configuration identifiers.
`figure2_network_scores.csv` explicitly contains network aggregates; use
the combined or raw judge table for observations without averaging.

## Figure 3

Start with **`figure3_all_reactants.csv`** for one row per eligible molecular
identity, with its overall and per-target counts. Filter `shown_in_figure3`
to recover the displayed subset.

| File | Rows | Contents |
| --- | ---: | --- |
| `figure3_all_reactants.csv` | 195 | Complete reactant inventory, names, SMILES, overall counts, all 20 target counts/fractions and network memberships. |
| `figure3_heatmap_all_molecules.csv` | 3,900 | One molecular identity/target pair per row, including zero counts. |
| `figure3_overall_all_molecules.csv` | 195 | Overall count and fraction for every eligible identity. |
| `figure3_all_molecule_nodes.csv` | 944 | Every original molecule node, including excluded entries and reasons. |
| `figure3_individual_reactant_occurrences.csv` | 680 | Every eligible molecule node before structure/network deduplication. |
| `figure3_unresolved_molecules.csv` | 76 | Nodes with missing or unreadable structures, preserved separately for inspection. |
| `figure3_source_manifest.csv` | 40 | Source network identifiers, paths, hashes and counts. |

The cohort comprises 40 GPT-6 networks: all 20 canonical amino acid targets,
two report sources per target, and the last completed reconstruction
(attempt 3). Earlier attempts are not part of the figure's cohort.

The full eligible inventory contains **195 molecular identities**, including
the **36 shown in the paper** and **159 not shown**. The figure displays every
identity occurring in at least four networks. Complete per-target tables
retain zero counts, with two networks per target and forty overall.

A readable, non-target molecule used as a reactant qualifies, including
starting materials and inorganic species. Each identity counts at most once
per network. Identity uses canonical non-stereochemical SMILES derived from
the recorded InChI; charge, protonation and tautomer distinctions are retained.

The complete node inventory also retains targets, products and unresolved
entries: **944 molecule nodes**, of which **680 are eligible reactant nodes**,
representing **678 distinct identity/network occurrences**. The **76 unresolved
nodes** remain in the export with their recorded identifiers and exclusion
status. Their identity-based prevalence is undefined; they are not silently
counted as zero or merged by name.

`figure_row_order` preserves the displayed order and is blank for unplotted
identities. In node tables, `shown_in_figure3` refers to the identity;
`contributes_to_figure3` additionally requires that the particular node is
eligible. Join node rows to the manifest using `network_key`.