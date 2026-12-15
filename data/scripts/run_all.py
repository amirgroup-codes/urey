"""Run every analysis script, then draw the figures, and summarise the checks.

    python data/scripts/run_all.py [--output-dir DIR] [--skip-figures]

Each script writes its tables to the output directory (results/paper_numbers by
default) and verifies its own numbers against the manuscript. The exit status is
zero only when every check of every script passes.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import common as c

SCRIPTS = [
    ("figure2_metrics.py", "Figure 2 and Extended Data Fig. 3 values"),
    ("figure2_statistics.py", "Supplementary Tables 3b, 4 and the Results statistics"),
    ("reference_overlap.py", "Supplementary Tables 1, 2, 3a and 3b"),
    ("shared_reactants.py", "Figure 3 and Supplementary Table 5"),
    ("target_profiles.py", "Extended Data Figs. 6 and 7 values"),
    ("expert_comparison.py", "Extended Data Fig. 4 values"),
    ("critic_scores.py", "Supplementary Tables 7 and 18"),
    ("judge_repeatability.py", "Supplementary Table 19"),
    ("report_tokens.py", "Supplementary Table 17"),
]
SUMMARY = re.compile(r"(\d+)/(\d+) checks passed")


def run(script: str, arguments: list[str]) -> tuple[int, int, int]:
    """Run one script and return (passed, total, exit status)."""
    process = subprocess.run([sys.executable, str(Path(__file__).parent / script),
                              *arguments], capture_output=True, text=True)
    sys.stdout.write(process.stdout)
    sys.stderr.write(process.stderr)
    match = None
    for match in SUMMARY.finditer(process.stdout):
        pass
    if match is None:
        return 0, 0, process.returncode
    passed, total = (int(group) for group in match.groups())
    return passed, total, process.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument("--skip-figures", action="store_true",
                        help="only rebuild the numbers")
    arguments = parser.parse_args()
    output = c.output_dir(arguments.output_dir)
    passed = total = failed_scripts = 0
    summary = []
    for script, description in SCRIPTS:
        print(f"\n=== {script}: {description} ===", flush=True)
        script_passed, script_total, status = run(script, ["--output-dir", str(output)])
        passed += script_passed
        total += script_total
        failed_scripts += status != 0
        summary.append((script, script_passed, script_total, status))
    if not arguments.skip_figures:
        print("\n=== figures.py: Figures 2 and 3, Extended Data Figs. 3, 4, 6 and 7 ===",
              flush=True)
        _, _, status = run("figures.py", ["--output-dir", str(output)])
        failed_scripts += status != 0
        summary.append(("figures.py", 0, 0, status))

    print("\n" + "=" * 64)
    for script, script_passed, script_total, status in summary:
        checks = f"{script_passed}/{script_total} checks" if script_total else "figures"
        print(f"  {'ok  ' if status == 0 else 'FAIL'}  {script:<26} {checks}")
    print(f"\n{passed}/{total} checks passed in {len(summary)} scripts; "
          f"tables and figures are in {output}")
    return 1 if failed_scripts else 0


if __name__ == "__main__":
    raise SystemExit(main())
