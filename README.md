<p align="center">
  <img src="img/urey-logo-600.webp" alt="Urey" width="380">
</p>

<h1 align="center">Urey: A multi-agent AI system for reconstructing prebiotic reaction networks</h1>

<p align="center">
  <a href="https://ureyagents.github.io/"><img src="https://img.shields.io/badge/website-ureyagents.github.io-1f6feb.svg" alt="Project website"></a>
  <a href="https://doi.org/10.26434/chemrxiv.15005927/v1"><img src="https://img.shields.io/badge/preprint-ChemRxiv-b31b1b.svg" alt="ChemRxiv preprint"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776ab.svg" alt="Python 3.10 or later">
  <a href="LICENSE"><img src="https://img.shields.io/badge/code-MIT-2ea44f.svg" alt="Code license: MIT"></a>
  <a href="data/LICENSE"><img src="https://img.shields.io/badge/data-CC%20BY%204.0-2ea44f.svg" alt="Data license: CC BY 4.0"></a>
</p>

<p align="center">
  <a href="https://ureyagents.github.io/">Website</a> |
  <a href="https://ureyagents.github.io/pathway_explorer/">Pathway Explorer</a> |
  <a href="https://ureyagents.github.io/demo/index.html">Demo</a> |
  <a href="https://ureyagents.github.io/agents_logs/">Agent Logs</a> |
  <a href="https://ureyagents.github.io/experimental_protocols/">Protocol Drafts</a> |
  <a href="data/README.md">Data Guide</a>
</p>

Urey builds candidate reaction networks that connect simple prebiotic feedstocks to a target molecule.
This repository contains the code, prompts and data for the paper. It is organized so that you can
check the published scores without an API key, or run the full system on your own targets.

## Contents

- [How Urey works](#how-urey-works)
- [Repository layout](#repository-layout)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Reproduce the analyses without API keys](#reproduce-the-analyses-without-api-keys)
- [Generate new networks](#generate-new-networks)
- [Settings used in the paper](#settings-used-in-the-paper)
- [Reproducibility notes](#reproducibility-notes)
- [Citation](#citation)
- [License](#license)
- [Authors and contact](#authors-and-contact)

## How Urey works

<p align="center">
  <img src="img/Fig1.png" alt="Overview of the Urey workflow, an example reaction network, and protocol drafting" width="820">
</p>

1. **Deep Research Agent.** Reviews the literature on a target molecule and writes a report. The paper
   used the commercial Deep Research services of ChatGPT and Claude.
2. **SynthNet Agent.** Uses the report to propose molecules, reactions and pathways as one JSON network.
   Each reaction is assigned to a hydrothermal, surface or biochemical environment and annotated with
   conditions, catalysts, mechanism and references.
3. **Critic Agent.** Scores the network, using an atom and charge balance check among its inputs. If
   the confidence is below the threshold, its feedback goes back to SynthNet for another iteration.

Generated reactions are then compared with curated reactions from
[ChemOrigins](https://doi.org/10.1098/rsfs.2025.0034), and an AI judge scores each reaction separately.

## Repository layout

| Path | Contents |
| --- | --- |
| [`pipeline.py`](pipeline.py) | Command-line interface: `generate`, `inchi`, `validate`, `all` |
| [`QuickStart.ipynb`](QuickStart.ipynb) | Notebook that builds one network step by step |
| [`agents/`](agents) | SynthNet, Critic and Deep Research agents, and the ChemOrigins validator |
| [`core/`](core) | Workflow, atom and charge balance check, reference loader, logging |
| [`config/`](config) | Model clients and all agent prompts ([`prompts.py`](config/prompts.py)) |
| [`models/`](models) | Data models for networks, evaluations and validation reports |
| [`AIJudge/`](AIJudge) | AI judge: scripts, rubric and the networks it assessed |
| [`reference_audit/`](reference_audit) | Audit of the references cited in the Deep Research reports |
| [`validator/`](validator) | ChemOrigins reference modules (third-party) |
| [`data/`](data) | Reports, networks, scores, logs and figure source data ([guide](data/README.md)) |
| [`prompts/`](prompts) | Prompts for the Single-prompt baseline |
| [`docs/`](docs) | Browsable version of the agent prompts |
| [`scripts/`](scripts) | Batch script for long runs |
| [`tests/`](tests) | Offline smoke tests |

## Installation

Python 3.10 or later is required.

```bash
git clone https://github.com/amirgroup-codes/urey.git
cd urey
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Check the installation. These tests run offline and take up to two minutes the first time:

```bash
python -m pytest tests
```

The code has been tested with Python 3.11 and 3.12.

Run every command in this document from the repository root unless stated otherwise.

### Credentials

You need credentials only to call a language model. Copy the template and fill in the entries for the
backend you plan to use:

```bash
cp config.env.example config.env
```

`config.env` is ignored by git. Do not commit it.

The three backends used in the paper run on Azure AI Foundry and authenticate with Microsoft Entra ID.
Sign in with `az login`; they do not use an API key.

| `--provider` | Model | Required settings | Used in the paper |
| --- | --- | --- | :---: |
| `gpt6_xhigh_azure` | GPT-6, extra high reasoning effort | `AZURE_GPT6_AGENT_ENDPOINT` | Yes |
| `gpt5.4_xhigh_azure` | GPT-5.4, extra high reasoning effort | `AZURE_GPT6_AGENT_ENDPOINT` | Yes |
| `gpt41_direct_azure` | GPT-4.1 | `AZURE_GPT41_AGENT_ENDPOINT` | Yes |
| `claude` | Claude | `ANTHROPIC_API_KEY` | No |
| `gpt41` | GPT-4.1 through Azure OpenAI | `AZURE_GPT41_*` | No |
| `gpt5.4_openai` | GPT-5.4 through the OpenAI API, low reasoning effort | `OPENAI_DIRECT_API_KEY` | No |
| `gpt6_agent_azure`, `gpt5.4_agent_azure`, `gpt41_agent_azure` | Azure agents you configure yourself | See the template | No |

For the three paper backends, both endpoint settings accept the Azure AI Foundry project URL,
`https://<resource>.services.ai.azure.com/api/projects/<project>`. The project must contain
the deployment that your backend calls: `gpt-5.4`, `gpt-4.1`, or the GPT-6 deployment named in
`AZURE_GPT6_MODEL` (default `gpt-6-astra`).

The AI judge uses `ANTHROPIC_API_KEY`.

## Quick start

To build one network interactively, set up `config.env` and open the notebook:

```bash
pip install jupyterlab
jupyter lab QuickStart.ipynb
```

It uses a Deep Research report from this repository, or one that you paste in, and then runs SynthNet
and the Critic.

To look at existing networks without installing anything, use the
[Pathway Explorer](https://ureyagents.github.io/pathway_explorer/).

## Reproduce the analyses without API keys

These steps use the archived files in `data/`. They write to new locations and leave the archive
unchanged.

### 1. Compare the networks with ChemOrigins

```bash
python pipeline.py validate \
    --input-dir data/reaction_networks \
    --output-dir results/validation_report
```

This takes about 15 minutes for all models. Compare the result with the archived table:

```bash
diff results/validation_report/scores.csv data/validation_report/scores.csv
```

On Python 3.12 or later, a few recall values differ by 0.0001 because of rounding.
To score a single model, add `--provider gpt6_xhigh_azure` and compare the `scores.csv` files in that
model's subdirectories instead.

For the report-guided GPT-6 networks, ChemOrigins recall and novelty in Figure 2 were computed from a
second version of the files, in which missing structure identifiers had been filled in. Score those
separately:

```bash
python pipeline.py validate \
    --input-dir data/reaction_networks_inchi_recovered \
    --output-dir results/validation_report_recovered
```

Use a different output directory for each set of networks. Finished reports are reused by filename, and
the two sets share filenames. [Provenance notes](data/README.md#provenance-notes) explains how the two
sets relate.

### 2. Rebuild the AI judge score tables

Work on a copy of the archived assessments:

```bash
mkdir -p results
cp -R data/AIJudge results/AIJudge
python AIJudge/claude_judge.py --tables-only --output-dir results/AIJudge
diff results/AIJudge/step_scores.csv data/AIJudge/step_scores.csv
diff results/AIJudge/network_scores.csv data/AIJudge/network_scores.csv
```

No output from `diff` means that the tables are identical.

### 3. Replay the reference audit

The audit checks whether the works cited in the Deep Research reports can be found in Crossref, Europe
PMC and DataCite. Archived responses allow it to run offline:

```bash
python -m reference_audit.run --offline --output results/reference_audit
cmp results/reference_audit/references.jsonl reference_audit/results/references.jsonl
cmp results/reference_audit/summary.csv reference_audit/results/summary.csv
```

See [`reference_audit/README.md`](reference_audit/README.md) for the method and its limits.

### 4. Inspect the figure source data

[`data/Figure2_3/`](data/Figure2_3) contains the tables behind Figures 2 and 3. The
[data guide](data/README.md#from-the-paper-to-the-files) lists the files behind the other figures and
the expert evaluation. Plotting scripts are not included.

## Generate new networks

These steps call paid model APIs.

### 1. Run SynthNet and the Critic

```bash
python pipeline.py generate \
    --provider gpt6_xhigh_azure \
    --molecules L-Alanine,Glycine \
    --configs no_research,deep_research_gpt6,deep_research_claudeopus5.5
```

Networks are written to `outputs/<provider>/`. Completed runs are skipped, so you can repeat the
command after an interruption. A single run can take from minutes to more than an hour, depending on
the model. Run `python pipeline.py generate --help` for all options, and see
[`scripts/run_model.sh`](scripts/run_model.sh) for an unattended batch run.

Check your sign-in before a long run. Failed calls are retried with long waits. If every call fails,
the run is saved with an empty network and later treated as complete; delete that file before you
try again.

| `--configs` | Name in the paper | Context supplied to the agents |
| --- | --- | --- |
| `no_research` | No Report | None |
| `deep_research_gpt6` | Report supplied (ChatGPT) | `data/reports/deep_research_GPT6/` |
| `deep_research_claudeopus5.5` | Report supplied (Claude) | `data/reports/deep_research_ClaudeOpus5.5/` |
| `perfect_rag` | Not used in the paper | `data/reports/perfect_rag/` |

The fourth configuration in the paper, Single-prompt, was run by hand with the prompts in
[`prompts/single_prompt.md`](prompts/single_prompt.md).

**New targets.** Reports are included for the 20 canonical amino acids. For another molecule, run the
Deep Research prompt in [`docs/prompts.html`](docs/prompts.html) with a service of your choice and paste
the answer into [`QuickStart.ipynb`](QuickStart.ipynb). To use it with `pipeline.py`, save it as
`<Molecule>-Run1.txt` in one of the report directories, and remove it before you replay the reference
audit, which reads every report there. The `no_research` configuration needs no report.

### 2. Standardize structure identifiers

```bash
python pipeline.py inchi --provider gpt6_xhigh_azure
```

This replaces model-written InChI strings with PubChem records and writes the result to
`outputs_inchi_corrected/<provider>/`. It needs internet access but no key.

### 3. Compare with ChemOrigins

```bash
python pipeline.py validate --provider gpt6_xhigh_azure
```

Reports are written to `validation_report/<provider>/`. This stage covers the eight benchmark amino
acids, which have reference networks in `validator/`. `python pipeline.py all` runs all three stages.

### 4. Score reactions with the AI judge

```bash
python AIJudge/prepare_networks.py \
    --input-dir outputs_inchi_corrected --output-dir results/synth_nets

python AIJudge/claude_judge.py \
    --input-dir results/synth_nets --output-dir results/judgments \
    --models gpt6_xhigh_azure --molecules L-Alanine Glycine --configs B C D --dry-run
```

The dry run counts input tokens and estimates their cost. Remove `--dry-run` to start judging. Always
pass `--input-dir`; without it, the judge scores the archived networks again. The configuration letters
and the spending limit are explained in [`AIJudge/README.md`](AIJudge/README.md).

## Settings used in the paper

| Setting | Value | Option |
| --- | --- | --- |
| Confidence threshold | 0.9 | `--confidence-threshold` |
| Maximum iterations | 3 | `--max-retries` (total number of iterations) |
| Requested pathways | 10 | `--num-pathways` |
| Synthesis runs per combination | 1 | `--runs` |
| Reasoning effort, GPT-5.4 and GPT-6 | Extra high | Set by the provider |
| Reaction similarity | DRFP, radius 3, 2,048 bits, Tanimoto, without stereochemistry | Fixed |
| AI judge | Claude Opus 5, medium effort, three assessments per network | Defaults in `AIJudge/claude_judge.py` |

The first four values are the defaults.

## Reproducibility notes

- **Model output varies.** New runs will not reproduce the archived networks exactly. Use the files in
  `data/` to check published values.
- **Choose the right network file.** The paper analyzes the last iteration, which is the file with the
  highest `_attemptN` suffix. The file without a suffix is the iteration with the highest Critic
  confidence.
- **One report per target and source.** Only `Run1` reports are included. With `--runs 2` or higher,
  report-guided configurations skip the additional runs.
- **PubChem changes over time.** A new `inchi` run can return different records. The archived networks
  have already been through this stage.
- **Small rounding differences.** Recall can differ by 0.0001 between Python versions before and after
  3.12.
- **Former name.** Urey was previously called ASTRA. The old name remains in the preprint and in some
  archived files.

## Citation

If you use this code or data, please cite the paper:

```bibtex
@unpublished{saeedi2026urey,
  title  = {Urey: A multi-agent {AI} system for reconstructing prebiotic reaction networks},
  author = {Saeedi, Daniel and Jogalekar, Ashutosh and Pokhrel, Nihit and Gao, Leijia and
            Wen, Charley and Bruce, Elizabeth and Aponte, Jos{\'e} C. and Stockton, Amanda and
            Aghazadeh, Amirali},
  note   = {Manuscript},
  year   = {2026}
}
```

An earlier version is available as a preprint under the system's former name:

```bibtex
@misc{saeedi2026autonomous,
  title        = {Autonomous Multi-Agent Reconstruction of Prebiotic Reaction Networks Reveals
                  Organizational Features of Amino Acid Synthesis},
  author       = {Saeedi, Daniel and Pokhrel, Nihit and Gao, Leijia and Wen, Charley and
                  Bruce, Elizabeth and Aponte, Jos{\'e} C. and Stockton, Amanda and
                  Aghazadeh, Amirali},
  year         = {2026},
  howpublished = {ChemRxiv},
  doi          = {10.26434/chemrxiv.15005927/v1}
}
```

If you use the reference networks in `validator/`, please also cite
[ChemOrigins](validator/README.md#attribution).

## License

- **Code:** [MIT License](LICENSE).
- **Data created by the authors, in `data/`:** [CC BY 4.0](data/LICENSE).
- **Third-party material:** the ChemOrigins modules in `validator/` and the ChemOrigins records reproduced
  in `data/`, the API records in `reference_audit/evidence/`, and quoted literature are not covered by these licenses and remain
  subject to their owners' terms.

The laboratory protocol drafts are unvalidated model output. Do not use them without expert review and
a safety assessment.

## Authors and contact

Daniel Saeedi<sup>1</sup>, Ashutosh Jogalekar<sup>2</sup>, Nihit Pokhrel<sup>2</sup>,
Leijia Gao<sup>2</sup>, Charley Wen<sup>2</sup>, Elizabeth Bruce<sup>2</sup>,
José C. Aponte<sup>3</sup>, Amanda Stockton<sup>4</sup>, Amirali Aghazadeh<sup>1,*</sup>

<sup>1</sup> School of Electrical and Computer Engineering, Georgia Institute of Technology<br>
<sup>2</sup> Microsoft Discovery<br>
<sup>3</sup> Astrochemistry Laboratory, NASA Goddard Space Flight Center<br>
<sup>4</sup> School of Chemistry and Biochemistry, Georgia Institute of Technology

<sup>*</sup> Corresponding author: [amiralia@gatech.edu](mailto:amiralia@gatech.edu)

For questions about the code or data, please open an issue on
[GitHub](https://github.com/amirgroup-codes/urey/issues).
