# AI judge

`claude_judge.py` asks Claude Opus 5 (`claude-opus-5`, adaptive thinking, medium effort) to score every reaction in a generated network. Each API call judges one network and gives each reaction three integer scores from 0 to 5: validity, conditions and novelty. The prompt and rubrics are in `judge_prompt_claude_steps.md`. The judge is not shown the config letter. Each network is judged three times.

The judgments used in the paper are in `../data/AIJudge/`.

| Config | Label in network file names | Meaning |
|---|---|---|
| A | `Naive` | Single-prompt baseline |
| B | `no_research` | Urey without a research report |
| C | `deep_research_claudeopus5.5` | Urey with the Claude Opus 5.5 report |
| D | `deep_research_gpt6` | Urey with the GPT-6 report |

## Commands

Run these from the repository root. Judging needs `ANTHROPIC_API_KEY` (in the environment or `config.env`) and costs money; `prepare_networks.py` and `--tables-only` need neither a key nor the Anthropic SDK.

```bash
# Judge inputs: the last attempt of each network, without Critic metadata.
# synth_nets/ already holds this output, so the step is optional.
python AIJudge/prepare_networks.py                     # --input-dir, --output-dir to change folders

# Count input tokens and estimate the input cost (needs the key, generates nothing)
python AIJudge/claude_judge.py --dry-run

# Nine molecules x configs A-D x three models (the defaults)
python AIJudge/claude_judge.py --budget 100

# The other eleven amino acids, configs C and D, GPT-6 only
python AIJudge/claude_judge.py --models gpt6_xhigh_azure --configs C D --budget 100 \
  --molecules Asparagine Aspartate Cysteine Glutamine Isoleucine Leucine Lysine \
              Methionine Phenylalanine Tryptophan Tyrosine
```

To rebuild the released score tables offline, work on a copy, because the tables are written into `--output-dir`:

```bash
cp -R data/AIJudge /tmp/judge_check
python AIJudge/claude_judge.py --tables-only --output-dir /tmp/judge_check
cmp /tmp/judge_check/step_scores.csv data/AIJudge/step_scores.csv
cmp /tmp/judge_check/network_scores.csv data/AIJudge/network_scores.csv
```

To judge your own networks, write their inputs to a new folder and give the judge separate input and output folders. Otherwise it scores the archived networks in `synth_nets/`:

```bash
python AIJudge/prepare_networks.py --input-dir outputs_inchi_corrected --output-dir results/synth_nets
python AIJudge/claude_judge.py --input-dir results/synth_nets --output-dir results/judgments \
  --models gpt6_xhigh_azure --molecules L-Alanine Glycine --configs B C D --dry-run
```

Remove `--dry-run` to start judging.

Notes:

- New judgments go to `AIJudge/judgments/` (not tracked by git) unless `--output-dir` is given. Judgments already in that folder are skipped, so an interrupted run can be restarted.
- `--budget` (USD, default 50) is cumulative: the run stops once the costs logged in the output folder's `usage.jsonl` reach it. Both runs above share one log. Calls already in progress finish, so the total can end slightly above the limit.
- `--runs` (default 3) sets the judgments per network and `--workers` (default 4) the networks judged in parallel.
- A judgment that does not score every reaction exactly once is saved as `.rejected{n}.txt` and retried, up to three attempts.
- The judge is a language model, so new scores will not match the released ones exactly.

## Files

| Path | Contents |
|---|---|
| `synth_nets/{model}/{Molecule}_config_{X}.json` | Judge input: `target_molecule`, `network`, `config` (`config` is removed before the call) |
| `{output-dir}/{model}/{Molecule}-config{X}-Run{n}.md` | One judgment: a row per reaction with three scores and a justification, then strengths and weaknesses |
| `{output-dir}/step_scores.csv` | One row per reaction and judgment: `model_dir, molecule, run, config, reaction_id, validity, conditions, novelty` |
| `{output-dir}/network_scores.csv` | One row per judgment: `model_dir, molecule, run, config, n_steps, mean_validity, mean_conditions, mean_novelty` |
| `{output-dir}/usage.jsonl` | One line per API call: time, network, tokens and cost |
| `network_level_judge/` | An earlier network-level protocol, not the source of the paper's reaction-level scores; see its README |

Input files use underscores in molecule names (`L_Alanine`); judgment files and tables use hyphens (`L-Alanine`).
