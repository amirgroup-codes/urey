#!/usr/bin/env python3
"""
Prepare synthesis networks for claude_judge.py.

For each model folder in --input-dir (default: data/reaction_networks/),
selects the last attempt file per molecule+config combo,
strips evaluation metadata, adds a config letter (A-D), and saves to
{output-dir}/{model}/ (default: AIJudge/synth_nets/) with clean filenames.
"""
import argparse
import json
import re
from pathlib import Path
from collections import defaultdict

INPUT_DIR = Path(__file__).parent.parent / "data" / "reaction_networks"
OUTPUT_BASE = Path(__file__).parent / "synth_nets"

REMOVE_KEYS = {"evaluation", "success", "attempts", "notes"}

# Label -> config letter (A-D). Other labels (e.g. perfect_rag) are not judged and are skipped.
LABEL_TO_LETTER = {
    "Naive": "A",
    "no_research": "B",
    "deep_research_claudeopus5.5": "C",
    "deep_research_gpt6": "D",
}

# Pattern: network_{molecule}_[{YYYYMMDD_HHMMSS}_]{label}[_run{N}][_attempt{N}].json
FILE_RE = re.compile(
    r"^network_(.+?)_(?:\d{8}_\d{6}_)?"
    r"(Naive|no_research|perfect_rag|deep_research_[^_]+(?:_[^_]+)*?)"
    r"(?:_run\d+)?(?:_attempt(\d+))?\.json$"
)


def process_model_folder(model_dir: Path, output_dir: Path):
    """Process all network files in a single model folder."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # Group files by (molecule, label) -> list of (attempt_num, path)
    groups: dict[tuple[str, str], list[tuple[int, Path]]] = defaultdict(list)

    for f in sorted(model_dir.glob("*.json")):
        m = FILE_RE.match(f.name)
        if not m:
            print(f"  Skipping (no match): {f.name}")
            continue
        molecule, label, attempt_str = m.groups()
        attempt_num = int(attempt_str) if attempt_str else 0  # 0 = base file
        groups[(molecule, label)].append((attempt_num, f))

    processed = 0
    for (molecule, label), entries in sorted(groups.items()):
        letter = LABEL_TO_LETTER.get(label)
        if letter is None:
            print(f"  Skipping unknown label: {label}")
            continue

        # Pick highest attempt number (skip base file if attempts exist)
        attempts_only = [(n, p) for n, p in entries if n > 0]
        if attempts_only:
            _, best_file = max(attempts_only, key=lambda x: x[0])
        else:
            # Only base file exists — use it
            _, best_file = entries[0]

        data = json.loads(best_file.read_text())

        # Remove unwanted keys
        for key in REMOVE_KEYS:
            data.pop(key, None)

        # Add config field
        data["config"] = letter

        out_name = f"{molecule}_config_{letter}.json"
        out_path = output_dir / out_name
        out_path.write_text(json.dumps(data, indent=2))

        print(f"  {best_file.name} -> {out_name}")
        processed += 1

    return processed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input-dir", type=Path, default=INPUT_DIR,
                        help="folder with one subfolder of network_*.json files per model (default: data/reaction_networks)")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_BASE,
                        help="where to write {model}/{Molecule}_config_{X}.json (default: AIJudge/synth_nets)")
    args = parser.parse_args()

    total = 0
    for model_dir in sorted(args.input_dir.iterdir()):
        if not model_dir.is_dir():
            continue
        model_name = model_dir.name
        print(f"\n=== Processing model: {model_name} ===")
        output_dir = args.output_dir / model_name
        count = process_model_folder(model_dir, output_dir)
        print(f"  -> {count} files written to {output_dir}")
        total += count

    print(f"\nDone: {total} total files written to {args.output_dir}")


if __name__ == "__main__":
    main()
