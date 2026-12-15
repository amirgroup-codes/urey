# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Urey (formerly ASTRA) is a multi-agent system that reconstructs prebiotic reaction networks for a target
molecule. SynthNet proposes a complete multi-pathway network in one call, the Critic scores it, and the
feedback drives up to three iterations. Literature context comes from archived Deep Research reports.
Networks are compared with curated ChemOrigins reactions and scored per reaction by an AI judge.

The repository accompanies a paper. `data/` is the published archive: treat it as read-only. See
`README.md` for user instructions and `data/README.md` for file formats and provenance.

## Commands

Run everything from the repository root.

```bash
pip install -r requirements.txt
python -m pytest tests                                              # offline smoke tests
python -m unittest discover -s reference_audit -p 'test_*.py'       # reference audit tests

# Needs credentials
python pipeline.py generate --molecules L-Alanine --configs deep_research_gpt6 --provider gpt6_xhigh_azure
# Needs internet only
python pipeline.py inchi --provider gpt6_xhigh_azure
# Offline
python pipeline.py validate --provider gpt6_xhigh_azure
python pipeline.py validate --input-dir data/reaction_networks --output-dir results/validation_report
python AIJudge/claude_judge.py --tables-only --output-dir <copy of data/AIJudge>
python -m reference_audit.run --offline --output results/reference_audit
```

`pipeline.py` chains `outputs/{provider}/`, `outputs_inchi_corrected/{provider}/` and
`validation_report/{provider}/`. All stages skip completed work. These folders, `results/`, `logs/` and
`AIJudge/judgments/` are gitignored.

## Architecture

- **Generation**: `core/network_workflow.py`, `run_network_workflow()`. Loads the report, calls
  `SynthesisNetworkAgent`, then `CriticAgent`, and retries with feedback until the confidence reaches the
  threshold or `max_retries` (total iterations) is reached. `cmd_generate()` in `pipeline.py` and
  `QuickStart.ipynb` call it.
- **Balance check**: `core/balance_checker.py` supplies atom and charge balance results to the Critic.
- **Validation**: `agents/validators/` and `pipeline.py validate`. DRFP Tanimoto similarity with
  stereochemistry removed. Reference modules are in `validator/pbmdl-*-{Molecule}.json`.
- **AI judge**: `AIJudge/prepare_networks.py` writes judge inputs and `AIJudge/claude_judge.py` scores
  them. `AIJudge/network_level_judge/` is an earlier protocol.
- **Reference audit**: `reference_audit/`, standard library only.
- **Prompts**: all in `config/prompts.py`. They are published with the paper.
- **Data models**: `models/` (Pydantic v2).

## Model backends

`MODEL_PROVIDER` in `config.env`, or `--provider`, selects the client in
`config/azure_config.py:get_high_reasoning_client()`. The paper used `gpt6_xhigh_azure`,
`gpt5.4_xhigh_azure` and `gpt41_direct_azure`, all through `config/gpt6_agent_azure_config.py` with
Microsoft Entra sign-in. `config.env.example` documents every variable.

To add a provider: write a wrapper with an async `create()`, register it in
`get_high_reasoning_client()`, and add it to `PROVIDERS` and `print_provider_info()` in `pipeline.py`.

## Rules that are easy to break

- **Attempt files.** The file without an `_attempt` suffix is the highest-confidence iteration. The
  paper's analyses use the highest-numbered `_attemptN` file.
- **Do not edit prompt text** without a deliberate decision: the archived results depend on it.
- **Do not edit files in `data/reports/`**; `reference_audit` checks their hashes. Its report labels must
  stay `reports/...`, because they are hashed into the reference identifiers.
- **Validation cache.** `validate` reuses a finished report whose filename matches
  (`<network_stem>_validation.json` in the output directory), so give each set of networks its own
  `--output-dir`.
- **Names.** Hyphens and underscores are equivalent when files are looked up (`L-Alanine`, `L_Alanine`).
  `gpt-6-astra` is a model name, not the former project name.
- **SDK limits.** `openai` and `anthropic` have upper version bounds in `requirements.txt`, because newer
  major versions reject the timeout objects used in `config/`.
- **README files** describe how to reproduce the work. They do not report findings.
