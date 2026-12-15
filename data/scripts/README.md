# Analysis scripts

These scripts rebuild every number, table and script-drawn figure in the paper from the archive
in `data/`. Each one recomputes its values from the networks, validation reports, judge scores
and expert reviews, writes them as CSV, and then checks them against the values printed in the
manuscript. A script exits non-zero if any check fails, so a full run is a test of the archive.

Nothing here writes into `data/`; everything goes to the output directory, `results/paper_numbers`
by default.

## Running them

From the repository root, with the dependencies in `requirements.txt` installed:

```bash
python data/scripts/run_all.py                       # every script, then the figures
python data/scripts/run_all.py --skip-figures        # numbers only, no matplotlib or RDKit
python data/scripts/run_all.py --output-dir /tmp/out
python data/scripts/figure2_metrics.py               # or any single script
python data/scripts/figures.py --figure 3            # one figure: 2, 3, ed3, ed4, ed6
```

No credentials and no network access are needed. A full run takes about a minute.

Versions used for the archived results: Python 3.12, RDKit 2025.09.3, SciPy 1.13, pandas 2.2,
NumPy 1.26, matplotlib 3.9, tiktoken 0.12 (the paper used 0.14; both ship the same `o200k_base`
encoding). Reaction identity depends on RDKit's canonical SMILES, so a different major RDKit
release can change signature strings.

## What each script does

| Script | Paper items | Main outputs |
| --- | --- | --- |
| `figure2_metrics.py` | Figure 2, Extended Data Fig. 3, the Results means | `figure2_network_metrics.csv`, `figure2_overall_averages.csv` |
| `figure2_statistics.py` | Supplementary Tables 3b and 4, the Results statistics | `figure2_statement_checks.csv`, `figure2_3/supplementary/*.csv` |
| `reference_overlap.py` | Supplementary Tables 1, 2, 3a, 3b | `inventory_*.csv`, `reference_*.csv`, `target_coverage.csv` |
| `shared_reactants.py` | Figure 3, Supplementary Table 5 | `figure3_*.csv`, `table5_shared_reactants.csv` |
| `target_profiles.py` | Extended Data Figs. 6 and 7 | `target_profiles.csv`, `target_radar_values.csv`, `target_radar_areas.csv` |
| `expert_comparison.py` | Extended Data Fig. 4 | `expert_*.csv` |
| `critic_scores.py` | Supplementary Tables 7 and 18 | `table18_critic_confidence.csv`, `table7_target_ranking.csv` |
| `judge_repeatability.py` | Supplementary Table 19 | `table19_judge_repeatability.csv` |
| `report_tokens.py` | Supplementary Table 17 | `table17_report_tokens.csv` |
| `figures.py` | Figures 2 and 3, Extended Data Figs. 3, 4, 6, 7 | `figures/*.pdf` and `figures/*.png` |
| `common.py` | — | shared paths, cohorts, metric definitions, figure style |
| `run_all.py` | — | runs all of the above and totals the checks |

`figure2_statistics.py` copies `data/Figure2_3/export_supplementary.py` into the output directory
and runs it there, then compares the three regenerated supplementary tables byte for byte with the
archived ones. The paired t-tests and the Benjamini-Hochberg correction therefore come from the
same code that produced the published tables.

`figures.py` draws only from the values the other scripts have already verified, so a figure can
only be drawn from numbers that match the manuscript. It uses Helvetica where available and falls
back to Arial and then DejaVu Sans, which shifts the typography slightly.

`target_structures.json` holds the structures drawn beside the radar panels. They are depiction
only: stereochemistry is omitted and the canonical tautomer of each amino acid is drawn, which can
differ from the tautomer a network recorded. Each entry is checked against its molecular formula
when a figure is drawn.

## Conventions the scripts share

These live in `common.py`, so every script applies them the same way.

- **Which file is a result.** For each model, target, configuration and run, the analyses use the
  highest-numbered `_attemptN` file. The file without a suffix is the highest-confidence
  iteration, not an extra attempt, and is never counted twice.
- **Cohorts.** Figure 2 and Extended Data Fig. 3 use 96 networks: three backbones x eight
  benchmark targets x four configurations. Figure 3, Extended Data Figs. 4, 6 and 7 and the
  supplementary inventories use 40 networks: GPT-6, twenty targets, the two report-guided
  configurations, run 1, attempt 3. The `perfect_rag` networks in the archive are used by no
  figure or table in the paper and are excluded everywhere.
- **Configuration letters.** A `Naive` (single prompt), B `no_research` (no report),
  C `deep_research_claudeopus5.5` (Claude.ai report), D `deep_research_gpt6` (ChatGPT report).
  "Report supplied" is the mean of C and D within each target.
- **Judge scores.** Mean over the reactions of an assessment, then over the three assessments of a
  network, then over configurations within a target, then over targets. Scores come from
  `data/AIJudge/step_scores.csv`.
- **Reference scores.** Recall is the stored `overall_recall_score` of the validation report;
  precision is the mean `weighted_score` over its reaction validations, and novelty is
  1 - precision. Both are DRFP Tanimoto scores with stereochemistry removed, and only the eight
  targets with a curated ChemOrigins reference have them.
- **Atom and charge balance.** `core.balance_checker` is run again on each network; the reported
  fraction is (balanced as written + balanceable) / checked.
- **Reaction identity.** Each molecule becomes a canonical SMILES from its InChI with
  stereochemistry removed; a molecule whose InChI cannot be parsed becomes a placeholder that is
  unique to its network. A reaction signature is the sorted pair of input and output sets after
  cancelling species that appear on both sides; a pathway signature is the set of its reaction
  signatures. Two reactions match a reference only when their signatures are identical.
- **Scaling.** The three reference-based axes of the radar and bar figures are multiplied by five
  so that they share the 0-5 scale of the judge scores. Tables keep the unscaled values.

## Inputs

All inputs are inside this repository:

```
data/reaction_networks/<model>/        generated networks
data/validation_report/<model>/        DRFP comparisons with the ChemOrigins references
data/AIJudge/step_scores.csv           per-reaction AI judge scores
data/Figure2_3/                        the archived Figure 2 and 3 source tables
data/expert_evaluation/                pseudonymised expert reviews and their reaction matches
data/reports/                          the archived Deep Research reports
data/chemorigins_snapshot/conditions/  frozen public ChemOrigins annotations
data/validator/pbmdl-*.json            the curated ChemOrigins reference modules
AIJudge/synth_nets/<model>/            the networks as they were given to the judge
```

## What these scripts do not cover

- Figures 1, 4 and 5 are drawn by hand (ChemDraw and Illustrator) from the networks named in their
  captions. They are not generated from code.
- Supplementary Table 6 records a manual audit of the role sulfide species play in the networks.
- The two reaction labels in Figure 3 that the manuscript gives systematic names are applied as
  display labels in `figures.py`; the underlying names in the data are the ones the networks used.
- The reference audit of the Deep Research reports (Supplementary Table 16) has its own command:
  `python -m reference_audit.run --offline --output results/reference_audit`.
- Regenerating the networks themselves needs model credentials; see the root `README.md`.
