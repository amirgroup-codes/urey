# Urey data

This directory contains the research artifacts behind the paper *Urey: A multi-agent AI system for
reconstructing prebiotic reaction networks*: Deep Research reports, generated reaction networks with
their Critic evaluations, comparisons with ChemOrigins, AI judge and expert scores, source data for
Figures 2 and 3, run logs, and laboratory protocol drafts.

This document describes what each file is and how to use it. For installation and commands, see the
[main README](../README.md). Findings are reported in the paper. You can also browse the networks,
logs and protocols on the [project website](https://ureyagents.github.io/).

## Contents

- [Overview](#overview)
- [Read this first](#read-this-first)
- [Naming conventions](#naming-conventions)
- [Coverage](#coverage)
- [Directory details](#directory-details)
- [From the paper to the files](#from-the-paper-to-the-files)
- [Provenance notes](#provenance-notes)
- [License and third-party material](#license-and-third-party-material)

## Overview

| Directory | Contents | Size |
| --- | --- | ---: |
| [`reports/`](reports) | Literature reports given to the agents | 2 MB |
| [`reaction_networks/`](reaction_networks) | Generated networks, one JSON file per refinement iteration, with Critic evaluations | 26 MB |
| [`reaction_networks_inchi_recovered/`](reaction_networks_inchi_recovered) | Copies of 54 GPT-6 networks in which missing structure identifiers were filled in | 5 MB |
| [`validation_report/`](validation_report) | Reaction-level comparison of each network with ChemOrigins | 33 MB |
| [`AIJudge/`](AIJudge) | AI judge assessments and score tables | 3 MB |
| [`expert_evaluation/`](expert_evaluation) | Pseudonymized expert ratings and their pairing with AI judge scores | 0.2 MB |
| [`Figure2_3/`](Figure2_3) | Source data for Figures 2 and 3, with its own [README](Figure2_3/README.md) | 6 MB |
| [`logs/`](logs) | Workflow logs and the full input and output of every agent call | 74 MB |
| [`MicrosoftDiscovery_CLIO_Output/`](MicrosoftDiscovery_CLIO_Output) | Laboratory protocol drafts and the material supplied to Microsoft Discovery | 0.7 MB |

Related files elsewhere in the repository: the ChemOrigins reference modules are in
[`validator/`](../validator), the networks as shown to the AI judge are in
[`AIJudge/synth_nets/`](../AIJudge/synth_nets), and the bibliographic audit of the Deep Research
reports is in [`reference_audit/`](../reference_audit).

## Read this first

**Use the highest-numbered `_attemptN` file to follow the paper.** Each run saves one file per
refinement iteration (`_attempt1`, `_attempt2`, `_attempt3`) and one file without an attempt suffix.

| File | Meaning |
| --- | --- |
| `..._run1_attemptN.json` with the largest `N` | Last completed iteration. **The paper's analyses use this file.** |
| `..._run1.json` | Iteration with the highest Critic confidence, which may be an earlier one |

Single-prompt (`Naive`) runs have only `_attempt1`. A run ends early when the Critic's confidence
reaches the threshold, so some runs have fewer than three attempts.

This Python snippet, run from the repository root, selects the files used in the paper:

```python
import re
from pathlib import Path

selected = {}
for path in Path("data/reaction_networks/gpt6_xhigh_azure").glob("*_attempt*.json"):
    run, attempt = re.fullmatch(r"(.+)_attempt(\d+)", path.stem).groups()
    if run not in selected or int(attempt) > selected[run][0]:
        selected[run] = (int(attempt), path)

files = sorted(path for _, path in selected.values())
```

**The networks are already InChI-corrected.** The files in `reaction_networks/` are the output of the
pipeline's `inchi` stage, which replaces model-written InChI strings with PubChem records. Do not run
that stage on them again. The unmodified responses of the agent workflow are in `logs/io/`; Single-prompt
runs have no logs.

## Naming conventions

### Models

Directories are named after the `MODEL_PROVIDER` value that produced them.

| Directory | Backbone model |
| --- | --- |
| `gpt41_direct_azure` | GPT-4.1 |
| `gpt5.4_xhigh_azure` | GPT-5.4, extra high reasoning effort |
| `gpt6_xhigh_azure` | GPT-6, extra high reasoning effort |

### Configurations

| Label in filenames | Name in the paper | Judge letter | Literature context |
| --- | --- | :---: | --- |
| `Naive` | Single-prompt | A | None; one prompt, no agents |
| `no_research` | No Report | B | None |
| `deep_research_claudeopus5.5` | Report supplied (Claude) | C | Claude Opus 5.5 Deep Research report |
| `deep_research_gpt6` | Report supplied (ChatGPT) | D | GPT-6 Deep Research report |
| `perfect_rag` | Not used in the paper | None | Hand-written literature review |

### Filenames

```text
network_<Molecule>_<YYYYMMDD>_<HHMMSS>_<configuration>_run<R>[_attempt<N>].json
network_<Molecule>_Naive_run1_attempt1.json
```

- `run` is the synthesis run. Every combination was run once, so it is always `run1`.
- `attempt` is the refinement iteration within that run.
- In `AIJudge/`, `Run1` to `Run3` are three **repeated assessments of the same network**, not three
  synthesis runs.

### Molecule names

Spelling differs between directories. Replace `-` with `_` before joining tables.

| Location | L-alanine | L-proline |
| --- | --- | --- |
| `reaction_networks/`, `validation_report/` filenames, `expert_evaluation/`, `reports/perfect_rag/`, protocol drafts | `L_Alanine` | `L_Proline` |
| `reports/deep_research_*`, `AIJudge/`, `logs/io/`, `validation_report/scores.csv`, `Figure2_3/figure2_raw_judge_scores.csv` | `L-Alanine` | `L-Proline` |
| `molecule_bibliographies/` | `alanine_sources.md` | `proline_sources.md` |

Other `Figure2_3/` tables use the underscore form. All other amino acids are written without a prefix,
for example `Glycine`.

ASTRA is the former name of Urey. It still appears in some archived files, which are kept as they were
produced.

## Coverage

Three groups of targets are used:

- **Benchmark (8):** glycine, L-alanine, serine, threonine, valine, L-proline, glutamate, arginine.
  These have ChemOrigins reference networks.
- **Histidine (1).**
- **Extended (11):** asparagine, aspartate, cysteine, glutamine, isoleucine, leucine, lysine,
  methionine, phenylalanine, tryptophan, tyrosine.

| Configuration | GPT-4.1 | GPT-5.4 | GPT-6 |
| --- | --- | --- | --- |
| `Naive` | Benchmark, histidine | Benchmark, histidine | Benchmark, histidine |
| `no_research` | Benchmark, histidine | Benchmark, histidine | Benchmark, histidine |
| `deep_research_claudeopus5.5` | Benchmark, histidine | Benchmark, histidine | All 20 |
| `deep_research_gpt6` | Benchmark, histidine | Benchmark, histidine | All 20 |
| `perfect_rag` | Benchmark | Benchmark | Benchmark |

| Artifact | GPT-4.1 | GPT-5.4 | GPT-6 | Targets |
| --- | ---: | ---: | ---: | --- |
| Network files | 140 | 147 | 237 | As above |
| Validation reports | 128 | 134 | 136 | Benchmark only, because scoring needs a reference |
| AI judge assessments | 108 | 108 | 174 | Every run above except `perfect_rag`, three per network |

## Directory details

### `reports/`

| Subdirectory | Files | Contents |
| --- | ---: | --- |
| `deep_research_GPT6/` | 20 | `<Molecule>-Run1.txt`, reports from ChatGPT Deep Research (GPT-6) |
| `deep_research_ClaudeOpus5.5/` | 20 | `<Molecule>-Run1.txt`, reports from Claude Deep Research (Claude Opus 5.5) |
| `perfect_rag/` | 8 | `<Molecule>.md`, hand-written reviews for the benchmark targets |

The reports are Markdown text and were passed to the agents verbatim. The same report was used for
every backbone model. Do not edit the Deep Research reports: `reference_audit/` depends
on their exact contents.

### `reaction_networks/`

Each file from the agent workflow has this structure:

| Field | Contents |
| --- | --- |
| `target_molecule` | Target name |
| `network.molecules[]` | `id`, `formula`, `iupac_name`, `common_name`, `inchi`, `role`, `environment_formed` |
| `network.reactions[]` | `id`, `name`, `inputs`, `outputs`, `environment`, `agents`, `conditions`, `mechanism`, `reasoning` |
| `network.pathways[]` | `pathway_id`, `name`, `description`, `reaction_sequence`, `key_intermediates` |
| `network.hub_molecules`, `network.convergence_points` | Network-level annotations |
| `evaluation` | Critic output: pathway scores, reaction scores, feedback, `overall_confidence` |
| `evaluation.balance_check` | Atom and charge balance results as shown to the Critic, before InChI correction |
| `success` | Whether the confidence threshold was reached |
| `attempts`, `notes` | Run status |

`inputs` and `outputs` refer to molecule `id` values, and `reaction_sequence` refers to reaction `id`
values. Identifiers are local to one file. Use `success`, not `evaluation.approved`, to find accepted
networks; `approved` is `false` in every file. For the balance results in Figure 2, use
`Figure2_3/figure2_reaction_balance.csv`. Single-prompt files contain only `target_molecule` and
`network`, with fewer fields and sometimes extra ones chosen by the model.

### `reaction_networks_inchi_recovered/`

Copies of all three attempts of the GPT-6 networks guided by Deep Research reports, for the benchmark
targets and histidine. Missing `inchi` fields were filled in afterwards with the help of an
automated coding agent. Existing identifiers and all other fields were left unchanged.

The `all_attempts_*` files document the procedure for the 48 benchmark networks: the source of each
file (`manifest`), every molecule (`molecules`, `unique_molecules_by_target`), every filled-in
structure with its basis (`structure_recovery_audit`), and structures that remain missing
(`unresolved_molecules`). They do not cover the six histidine networks.

These files are needed for part of Figure 2; see [Provenance notes](#provenance-notes).

### `validation_report/`

| File | Contents |
| --- | --- |
| `<model>/network_*_validation.json` | Comparison of one network with its ChemOrigins module |
| `<model>/scores.csv` and `scores.csv` | One row per network, by model and for all models |
| `<model>/ablation_results.tex`, `attempt_scores.png` | Summary table and plot written by the pipeline |

Main fields in each JSON file:

| Field | Contents |
| --- | --- |
| `reaction_validations[]` | Best ChemOrigins match for each generated reaction |
| `reaction_recall[]` | Best generated match for each ChemOrigins reaction |
| `overall_precision_score`, `overall_recall_score` | Means of the two lists. Precision is rounded to two decimals |
| `molecule_match` | Overlap between generated and reference molecules |

In `scores.csv`, `iteration` is the attempt number; `Final` is the file without an attempt suffix, not
the one used in the paper. The paper's ChemOrigins novelty is one minus the unrounded mean of
`weighted_score` in `reaction_validations`. The summary table averages over attempts and the
plot shows each attempt separately, so neither follows the paper's aggregation. Both also name
configurations that are not included in this release.

### `AIJudge/`

| File | Contents |
| --- | --- |
| `<model>/<Molecule>-config<A-D>-Run<1-3>.md` | One assessment: a 0-5 score per reaction and criterion, with justification |
| `step_scores.csv` | One row per reaction and assessment |
| `network_scores.csv` | One row per network and assessment (means over reactions) |
| `usage.jsonl` | Token counts and cost of each API call |

The columns `validity`, `conditions` and `novelty` correspond to *reaction validity*, *early-Earth
condition realism* and *reaction novelty*. The judge was Claude Opus 5 at medium reasoning effort. The
rubric is [`judge_prompt_claude_steps.md`](../AIJudge/judge_prompt_claude_steps.md).

### `expert_evaluation/`

Two domain experts scored reactions from ten GPT-6 networks built with ChatGPT Deep Research reports,
using the same three criteria and 0-5 scale as the AI judge.

| File | Contents |
| --- | --- |
| `expert_reviews.csv` | One row per expert and reaction: scores, comments where given, and `rating_provenance` |
| `reaction_matches.csv` | How each reviewed reaction was matched to the last attempt of its network, and why any was excluded |
| `unique_reaction_scores.csv` | The 149 unique reactions compared in the paper, with mean expert (`human_*`) and AI judge (`ai_*`) scores |

Points to consider when reusing these scores:

- Reviewers are identified only as `Expert 1` and `Expert 2`. In `reviewers`, both are listed when both
  scored a reaction.
- `rating_provenance` states how each rating was made. Expert 1 scored the L-proline reactions on the
  review platform. For the other nine targets (164 reactions), Expert 1's ratings and comments began as
  an AI-assisted draft that the expert subsequently confirmed. All of Expert 2's ratings were entered
  on the platform.
- Expert 1 scored 180 reactions from all ten targets, and Expert 2 scored 40 reactions from six.
- Expert 2 reviewed an earlier export without attempt numbers, so `attempt` is empty. Some reaction
  descriptions changed later; `reaction_matches.csv` records this in `conditions_changed` and
  `changed_payload_fields`.
- Scores are averaged over reviewers for each reaction, then over all occurrences of the same reaction,
  within one network or across several. `source_reactions` lists the occurrences that were merged.

### `Figure2_3/`

Source tables for Figures 2 and 3. Start with `figure2_scores.csv` and `figure3_all_reactants.csv`.
The [README](Figure2_3/README.md) there describes every table, unit of observation and averaging step.

### `logs/`

| File | Contents |
| --- | --- |
| `network_workflow_<timestamp>_<model>_<configuration>_run1.log` | Progress log of one run |
| `io/<Molecule>_<model>_<configuration>_run1_<timestamp>.jsonl` | Every agent call in that run |
| `supervisor_<model>[_rest11].log` | Output of the batch script; `rest11` is the extended set |

Each record in `io/` has `timestamp`, `agent_name`, `method_name`, `step`, `attempt`,
`system_message`, `user_message`, `raw_response`, `parsed_response`, `reasoning`, `duration_ms`,
`success` and `error_message`. The first line of each file is a comment, so skip lines that start
with `#`:

```python
import json

with open("data/logs/io/<file>.jsonl") as handle:
    records = [json.loads(line) for line in handle if line.strip() and not line.startswith("#")]
```

Six runs were interrupted or superseded and have no matching network file. One of them is marked
`KILLED`. The log marked `MIXED3MODELS` was written by three processes started at the same time; it
also contains the only record of the GPT-4.1 arginine run with the Claude report.

### `MicrosoftDiscovery_CLIO_Output/`

| Path | Contents |
| --- | --- |
| `astro/<Molecule>.md` | Laboratory protocol drafts for all 20 amino acids |
| `astro/index.json` | Selected pathway, scores and citations for the 11 extended targets |
| `knowledge/task_prompts/` | Task prompts for the same 11 targets |
| `knowledge/molecule_bibliographies/` | Literature source lists for all 20 targets |
| `knowledge/molecule_bibliographies/tools/` | PowerShell scripts that queried OpenAlex, Europe PMC and Crossref |

**The protocols are unvalidated drafts.** They have not been tested experimentally and are not safe
operating procedures. The drafting instructions asked for values without a published source to be
marked as extrapolated, but not every draft does so. Treat any value without a citation as unsupported.
Do not use the drafts without expert review and a full safety assessment.

`index.json` records the pathway used for each extended target and the network file it came from. All
of them are `deep_research_gpt6` networks in the files without an attempt suffix, so a pathway can
differ from the best one in the last attempt or in the Claude-report network. The index keeps its
original paths: `outputs_inchi_corrected/` is now `data/reaction_networks/`, `reports/` is
`data/reports/`, and `MicrosoftDiscovery/rest_11_AA/` is `knowledge/task_prompts/`.

Task prompts for the benchmark targets and histidine are not included. Raw search results are not
included because they contain publishers' abstracts; the scripts can query the databases again,
although results will change over time.

## From the paper to the files

Supplementary material is listed by topic.

| Paper item | Files |
| --- | --- |
| Figure 1b, L-alanine network | `reaction_networks/gpt6_xhigh_azure/network_L_Alanine_20261019_035049_deep_research_gpt6_run1_attempt3.json` |
| Figure 1c and protocol drafting | `MicrosoftDiscovery_CLIO_Output/` |
| Figure 2 and model comparisons | `Figure2_3/figure2_*.csv`; computed from `reaction_networks/`, `reaction_networks_inchi_recovered/`, `validation_report/` and `AIJudge/` |
| Figure 3 and shared reactants | `Figure2_3/figure3_*.csv`; computed from the two report-guided configurations in `reaction_networks/gpt6_xhigh_azure/` |
| Figure 4 and glycine pathways | Last attempts for leucine, isoleucine, valine and glycine in `reaction_networks/gpt6_xhigh_azure/`, both report-guided configurations |
| Figure 5 | Last attempts for histidine in the same directory, both report-guided configurations and `no_research` |
| Scores across all 20 amino acids | `AIJudge/step_scores.csv`, `gpt6_xhigh_azure`, configurations C and D |
| Pathway confidence ranking | `evaluation.pathway_evaluations` in the last attempts of the report-guided GPT-6 networks |
| Critic confidence by iteration | `evaluation.overall_confidence` in every attempt file |
| Inventory of unique reactions and pathways | Derived from the same last attempts; the deduplicated tables are not included |
| Expert and AI judge comparison | `expert_evaluation/` |
| Single-prompt baseline prompts | [`../prompts/single_prompt.md`](../prompts/single_prompt.md) |
| Deep Research reports | `reports/` |
| Bibliographic reference audit | [`../reference_audit/`](../reference_audit) |
| Agent prompts and example outputs | `logs/io/`, [`../config/prompts.py`](../config/prompts.py) |

## Provenance notes

**Two versions of some networks.** For the 16 report-guided GPT-6 networks in Figure 2, ChemOrigins
recall and novelty were computed from `reaction_networks_inchi_recovered/`. The AI judge scores,
`validation_report/` and Figure 3 are based on `reaction_networks/`. Atom and charge balance is the same
for both versions. As a result, some values in
`validation_report/scores.csv` differ from those in `Figure2_3/`.

**Paths and hashes in `Figure2_3/`.** The tables are identical to the paper's supplementary data and
record file locations from before this repository was organized. Translate them as follows:

| Path in the tables | Location here |
| --- | --- |
| `outputs_inchi_corrected/...` | `data/reaction_networks/...` |
| `.../output_inchi_corrected_codex/...` | `data/reaction_networks_inchi_recovered/...` |
| `.../validation_report/...` | `data/validation_report/...` |
| `.../synth_nets/...` | `AIJudge/synth_nets/...` |
| `fig_source/.../step_scores.csv` | `data/AIJudge/step_scores.csv` |
| `.../recomputed_validation/*_drfp.json` | Not included; regenerate by validating `data/reaction_networks_inchi_recovered/` |
| Other `fig_source/...` files | Not included (intermediate figure files) |

The SHA-256 values in the columns `network_sha256` and `original_network_sha256` refer to earlier file
versions and do not match the files here. This also applies to `expert_evaluation/reaction_matches.csv`
and `reaction_networks_inchi_recovered/all_attempts_manifest.csv`. Use the filenames to link records.
To verify networks and judge inputs, use `source_sha256` in `figure2_source_manifest.csv` and
`judge_network_sha256` in `figure2_network_scores.csv`, which do match.

**Rounding.** Recomputed recall can differ by 0.0001 on Python 3.12 or later, where the built-in `sum`
handles floating-point numbers differently.

## License and third-party material

Data created by the Urey authors is available under [CC BY 4.0](LICENSE). Please cite the paper as
described in the [main README](../README.md#citation).

Quotations, bibliographic metadata and links from the scientific literature remain subject to the
terms of their owners. The ChemOrigins modules in `validator/` and the API records in
`reference_audit/evidence/` are also third-party material.
