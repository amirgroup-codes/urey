#!/usr/bin/env python3
"""
Claude Opus 5 LLM Judge for prebiotic synthesis networks: three questions per reaction.

Each API call judges ONE network (one model, molecule and config). For every reaction
step the judge answers three questions, each scored 0-5 with the rubrics in
judge_prompt_claude_steps.md:
    validity    "Are the reaction details chemically valid and justified?"
    conditions  "Are the conditions realistic for the stated early-Earth environment?"
    novelty     "Does the step go beyond a standard textbook reaction while remaining
                 chemically defensible?"
A network's score on each question is the mean of its step scores.

For each model directory in synth_nets/, sends each config's network separately to
Claude Opus 5 (adaptive thinking, medium effort) and saves the evaluation as markdown.
Runs RUNS_PER_COMBO times per network. The judge is blind to the config letter (the
"config" field is stripped from the network JSON). A judgment that does not score every
reaction exactly once on all three questions is rejected and retried.

Config letters (see prepare_networks.py):
    A = Naive, B = no_research, C = deep_research_claudeopus5.5, D = deep_research_gpt6
--configs selects which of them to judge (e.g. C D for the deep-research-only molecules).

Outputs go to {output-dir}/{model}/{Molecule}-config{X}-Run{n}.md (default: AIJudge/judgments/;
the released judgments are in data/AIJudge/). Existing judgments are skipped. Every call's
token usage and cost is appended to usage.jsonl there; the run stops once that log's
cumulative cost reaches --budget. After the run, step_scores.csv (one row per reaction) and
network_scores.csv (one row per judgment, mean of each question) are rebuilt from all saved
judgments in the output directory; --tables-only does just that step, without an API key.
"""
import argparse
import csv
import json
import os
import re
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────
SCRIPT_DIR = Path(__file__).parent
SYNTH_NETS_DIR = SCRIPT_DIR / "synth_nets"  # default for --input-dir
JUDGE_PROMPT_PATH = SCRIPT_DIR / "judge_prompt_claude_steps.md"
OUTPUT_BASE = SCRIPT_DIR / "judgments"
CONFIG_ENV = SCRIPT_DIR.parent / "config.env"

# ── Config ─────────────────────────────────────────────────────────────
CONFIG_LETTERS = ["A", "B", "C", "D"]
RUNS_PER_COMBO = 3
MODEL_NAME = "claude-opus-5"
EFFORT = "medium"
MAX_TOKENS = 64000
MAX_ATTEMPTS = 3  # per run, covers refusals / truncation / incomplete scores / transient errors
QUESTIONS = ("validity", "conditions", "novelty")  # score columns, in the prompt's table order

MODELS = ["gpt41_direct_azure", "gpt5.4_xhigh_azure", "gpt6_xhigh_azure"]
TARGET_MOLECULES = [
    "Arginine",
    "Glutamate",
    "Glycine",
    "Histidine",
    "L-Alanine",
    "L-Proline",
    "Serine",
    "Threonine",
    "Valine",
]

# Claude Opus 5 pricing, $ per 1M tokens. All cache writes use the 1h TTL (2x input).
PRICE_INPUT = 5.00
PRICE_OUTPUT = 25.00
PRICE_CACHE_WRITE_1H = 10.00
PRICE_CACHE_READ = 0.50

_cost_lock = threading.Lock()
_spent = 0.0


def molecule_to_filename(molecule: str) -> str:
    """Convert display name to filename stem (e.g. 'L-Alanine' -> 'L_Alanine', 'Aspartic Acid' -> 'Aspartic_Acid')."""
    return molecule.replace("-", "_").replace(" ", "_")


def load_network(model_dir: Path, molecule: str, letter: str) -> dict | None:
    """The config's network JSON with its 'config' label removed (the judge is blind to it),
    or None if this model has no such config for the molecule."""
    path = model_dir / f"{molecule_to_filename(molecule)}_config_{letter}.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    data.pop("config", None)
    return data


def build_user_prompt(molecule: str, network: dict) -> str:
    """The user message: target molecule and the one network to judge."""
    network_json = json.dumps(network, indent=2, ensure_ascii=False)
    return f"# Target Molecule: {molecule}\n\n## Synthesis Network\n\n```json\n{network_json}\n```\n"


def output_path(out_base: Path, model_name: str, molecule: str, letter: str, run_num: int) -> Path:
    return out_base / model_name / f"{molecule}-config{letter}-Run{run_num}.md"


# "| rxn_004 | 4 | 3 | 1 | ... |" rows, one score per question, tolerating ` and ** around values
STEP_ROW_RE = re.compile(r"^\|\s*[`*]*(rxn_\w+)[`*]*\s*\|" + r"\s*[`*]*\s*(\d+)\s*[`*]*\s*\|" * len(QUESTIONS), re.M)
OUTPUT_NAME_RE = re.compile(r"(.+)-config([A-D])-Run(\d+)")

StepScores = tuple[str, tuple[int, ...]]  # (reaction id, one score per question)


def parse_step_scores(text: str) -> list[StepScores]:
    """[(reaction id, (validity, conditions, novelty)), ...] from the judge's step table."""
    return [(rid, tuple(map(int, scores))) for rid, *scores in STEP_ROW_RE.findall(text)]


def score_problems(rows: list[StepScores], expected_ids: list[str]) -> list[str]:
    """Why a judgment is unusable: a reaction not scored exactly once, or a score outside 0-5."""
    if not rows:
        return ["no step scores"]
    scored = [rid for rid, _ in rows]
    checks = (
        ("missing", [rid for rid in expected_ids if rid not in scored]),
        ("unknown", sorted({rid for rid in scored if rid not in expected_ids})),
        ("duplicated", sorted({rid for rid in scored if scored.count(rid) > 1})),
        ("out of range", [f"{rid}={'/'.join(map(str, s))}" for rid, s in rows
                          if not all(0 <= x <= 5 for x in s)]),
    )
    return [f"{label} {', '.join(items)}" for label, items in checks if items]


def build_request(system_prompt: str, user_prompt: str) -> dict:
    """Request params with two 1h cache breakpoints: the system prompt (shared by every
    call) and the network (shared by the runs of one config)."""
    return dict(
        model=MODEL_NAME,
        max_tokens=MAX_TOKENS,
        thinking={"type": "adaptive"},
        output_config={"effort": EFFORT},
        system=[{
            "type": "text",
            "text": system_prompt,
            "cache_control": {"type": "ephemeral", "ttl": "1h"},
        }],
        messages=[{
            "role": "user",
            "content": [{
                "type": "text",
                "text": user_prompt,
                "cache_control": {"type": "ephemeral", "ttl": "1h"},
            }],
        }],
    )


def usage_cost(usage) -> float:
    return (
        usage.input_tokens * PRICE_INPUT
        + (usage.cache_creation_input_tokens or 0) * PRICE_CACHE_WRITE_1H
        + (usage.cache_read_input_tokens or 0) * PRICE_CACHE_READ
        + usage.output_tokens * PRICE_OUTPUT
    ) / 1e6


def load_spent(usage_log: Path) -> float:
    if not usage_log.exists():
        return 0.0
    return sum(json.loads(line)["cost_usd"] for line in usage_log.read_text().splitlines() if line.strip())


def call_claude(client, request: dict):
    """Stream the request and return the final message."""
    with client.messages.stream(**request) as stream:
        return stream.get_final_message()


def judge_network(client, system_prompt, in_base, out_base, model_name, molecule, letter, runs, budget):
    """Run all judge runs for one network sequentially so later runs hit the cache."""
    import anthropic  # here, not at module level, so --tables-only works without the SDK
    global _spent
    network = load_network(in_base / model_name, molecule, letter)
    label = f"[{model_name}] {molecule} config {letter}"
    if network is None:
        print(f"  {label}: no network file, skipping")
        return
    expected_ids = [r["id"] for r in network["network"]["reactions"]]
    request = build_request(system_prompt, build_user_prompt(molecule, network))

    for run_num in range(1, runs + 1):
        out_path = output_path(out_base, model_name, molecule, letter, run_num)
        if out_path.exists():
            print(f"  {label} Run{run_num}: already exists, skipping")
            continue
        out_path.parent.mkdir(parents=True, exist_ok=True)

        for attempt in range(1, MAX_ATTEMPTS + 1):
            with _cost_lock:
                if _spent >= budget:
                    print(f"  {label} Run{run_num}: budget ${budget:.2f} reached, stopping")
                    return
            tag = f"{label} Run{run_num} (attempt {attempt})"
            try:
                response = call_claude(client, request)
            except anthropic.APIStatusError as e:
                print(f"  {tag}: API error {e.status_code}: {e.message}")
                time.sleep(30 * attempt)
                continue
            except anthropic.APIConnectionError as e:
                print(f"  {tag}: connection error: {e}")
                time.sleep(30 * attempt)
                continue

            u = response.usage
            cost = usage_cost(u)
            with _cost_lock:
                _spent += cost
                spent_now = _spent
                with (out_base / "usage.jsonl").open("a") as f:
                    f.write(json.dumps({
                        "time": datetime.now().isoformat(timespec="seconds"),
                        "model_dir": model_name, "molecule": molecule, "config": letter, "run": run_num,
                        "attempt": attempt, "stop_reason": response.stop_reason,
                        "message_id": response.id,
                        "input_tokens": u.input_tokens,
                        "cache_creation_input_tokens": u.cache_creation_input_tokens,
                        "cache_read_input_tokens": u.cache_read_input_tokens,
                        "output_tokens": u.output_tokens,
                        "cost_usd": round(cost, 4),
                    }) + "\n")

            if response.stop_reason != "end_turn":
                detail = ""
                if response.stop_reason == "refusal" and response.stop_details:
                    detail = f" ({response.stop_details.category}: {response.stop_details.explanation})"
                print(f"  {tag}: stop_reason={response.stop_reason}{detail}, retrying")
                continue

            text = "".join(b.text for b in response.content if b.type == "text")
            problems = score_problems(parse_step_scores(text), expected_ids)
            if problems:
                # Keep the paid-for text for inspection; .txt so it never counts as a judgment
                out_path.with_suffix(f".rejected{attempt}.txt").write_text(text)
                print(f"  {tag}: incomplete step scores ({'; '.join(problems)}), retrying")
                continue
            out_path.write_text(text)
            print(f"  {tag}: done ({len(expected_ids)} steps, in={u.input_tokens} "
                  f"cw={u.cache_creation_input_tokens} cr={u.cache_read_input_tokens} "
                  f"out={u.output_tokens}, ${cost:.3f}, total ${spent_now:.2f})")
            break
        else:
            print(f"  {label} Run{run_num}: FAILED after {MAX_ATTEMPTS} attempts")


def write_score_tables(out_base: Path):
    """Rebuild step_scores.csv and network_scores.csv from every saved judgment and
    print the mean network score per (model, config) for each question."""
    step_rows, network_rows = [], []
    for path in sorted(out_base.glob("*/*-config?-Run*.md")):
        molecule, letter, run = OUTPUT_NAME_RE.fullmatch(path.stem).groups()
        rows = parse_step_scores(path.read_text())
        if not rows:
            continue
        for rid, scores in rows:
            step_rows.append([path.parent.name, molecule, run, letter, rid, *scores])
        means = [round(statistics.mean(s[q] for _, s in rows), 4) for q in range(len(QUESTIONS))]
        network_rows.append([path.parent.name, molecule, run, letter, len(rows), *means])
    if not network_rows:
        return
    for out, header, rows in (
        (out_base / "step_scores.csv",
         ["model_dir", "molecule", "run", "config", "reaction_id", *QUESTIONS], step_rows),
        (out_base / "network_scores.csv",
         ["model_dir", "molecule", "run", "config", "n_steps", *(f"mean_{q}" for q in QUESTIONS)], network_rows),
    ):
        with out.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    by_cell: dict[tuple[str, str], list[list[float]]] = {}
    for model_dir, _, _, letter, _, *means in network_rows:
        by_cell.setdefault((model_dir, letter), []).append(means)
    print(f"\nMean network scores (0-5), averaged over molecules and runs; tables in {out_base}:")
    for (model_dir, letter), networks in sorted(by_cell.items()):
        cols = "  ".join(f"{q} {statistics.mean(n[i] for n in networks):.2f}" for i, q in enumerate(QUESTIONS))
        print(f"  {model_dir:22s} Config {letter}: {cols}  (n={len(networks)} networks)")


def main():
    global _spent
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--models", nargs="+", default=MODELS)
    parser.add_argument("--molecules", nargs="+", default=TARGET_MOLECULES)
    parser.add_argument("--configs", nargs="+", default=CONFIG_LETTERS, choices=CONFIG_LETTERS,
                        help="config letters to judge, one network per call (default: A B C D)")
    parser.add_argument("--runs", type=int, default=RUNS_PER_COMBO)
    parser.add_argument("--budget", type=float, default=50.0,
                        help="stop once this judge's cumulative cost (USD, from its usage.jsonl) reaches this")
    parser.add_argument("--workers", type=int, default=4, help="networks judged in parallel")
    parser.add_argument("--dry-run", action="store_true", help="count input tokens only (free), no generation")
    parser.add_argument("--input-dir", type=Path, default=SYNTH_NETS_DIR,
                        help="networks to judge, as written by prepare_networks.py (default: AIJudge/synth_nets)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_BASE,
                        help="where judgments, usage.jsonl and the score tables go (default: AIJudge/judgments)")
    parser.add_argument("--tables-only", action="store_true",
                        help="only rebuild the score tables from the judgments in --output-dir (no API key needed)")
    args = parser.parse_args()
    out_base = args.output_dir

    if args.tables_only:
        if not any(out_base.glob("*/*-config?-Run*.md")):
            parser.error(f"no judgments found in {out_base}")
        write_score_tables(out_base)
        return

    import anthropic
    from dotenv import load_dotenv

    # An ANTHROPIC_API_KEY already in the environment takes precedence over config.env
    load_dotenv(CONFIG_ENV)
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY not set (environment or config.env)")
    client = anthropic.Anthropic(max_retries=4)
    letters = sorted(set(args.configs))
    system_prompt = JUDGE_PROMPT_PATH.read_text()
    jobs = [(m, mol, letter) for m in args.models for mol in args.molecules for letter in letters]

    if args.dry_run:
        system_tokens = client.messages.count_tokens(
            model=MODEL_NAME, system=system_prompt,
            messages=[{"role": "user", "content": "x"}]).input_tokens
        total = n_networks = 0
        for model_name, molecule, letter in jobs:
            network = load_network(args.input_dir / model_name, molecule, letter)
            if network is None:
                print(f"  [{model_name}] {molecule} config {letter}: no network file, would skip")
                continue
            req = build_request(system_prompt, build_user_prompt(molecule, network))
            n = client.messages.count_tokens(model=req["model"], system=req["system"],
                                             messages=req["messages"]).input_tokens
            total += n
            n_networks += 1
            print(f"  [{model_name}] {molecule} config {letter}: {n} input tokens")
        # Each network: one cache write of its own tokens, runs-1 cache reads. The shared
        # system prompt is written about once and read on every other call.
        network_tokens = total - n_networks * system_tokens
        cached = (network_tokens * (PRICE_CACHE_WRITE_1H + (args.runs - 1) * PRICE_CACHE_READ)
                  + n_networks * args.runs * system_tokens * PRICE_CACHE_READ) / 1e6
        uncached = total * args.runs * PRICE_INPUT / 1e6
        print(f"\n{n_networks} networks, {total} input tokens per pass (system prompt {system_tokens}). "
              f"Input cost for {args.runs} runs: ~${cached:.2f} with caching (${uncached:.2f} without), "
              f"plus output tokens.")
        return

    out_base.mkdir(parents=True, exist_ok=True)
    _spent = load_spent(out_base / "usage.jsonl")
    print(f"Judge: {MODEL_NAME} effort={EFFORT}, configs {''.join(letters)}, {len(jobs)} networks x {args.runs} runs, "
          f"budget ${args.budget:.2f} (already spent ${_spent:.2f})")

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(judge_network, client, system_prompt, args.input_dir, out_base, m, mol, letter,
                               args.runs, args.budget)
                   for m, mol, letter in jobs]
        for fut in futures:
            fut.result()

    n_done = len(list(out_base.glob("*/*-config?-Run*.md")))
    print(f"\nDone: {n_done} evaluations in {out_base}, total spent ${_spent:.2f}")
    write_score_tables(out_base)


if __name__ == "__main__":
    main()
