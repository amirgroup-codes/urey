# ChemOrigins annotation snapshot

A frozen copy of the public ChemOrigins condition annotations, vendored so that the
ChemOrigins comparison in `data/scripts/reference_overlap.py` runs offline and returns the same
numbers as the paper.

| | |
| --- | --- |
| Source | <https://github.com/brunocuevas/chemorigins-data> |
| Commit | `a08a1bf72ef8ddd22ea0bb993bd75724fb27f769` (see `SNAPSHOT_COMMIT.txt`) |
| Retrieved | 2026-10-26, America/New_York |
| Licence | MIT, © 2025 brunocuevas (see `LICENSE`) |
| Contents | `conditions/`, 380 JSON annotation files, unmodified |

Nothing in this directory was edited. Each file keeps the name and the contents it has in the
source repository; only the `conditions/` directory of that repository is included.

`reference_overlap.py` reads every file in `conditions/`, keeps the records that carry a usable
reaction (357 of 380), and writes their identity to `reference_records.csv` in the output
directory, together with the nine curated reference modules in `data/validator/pbmdl-*.json`. The
checks printed by that script confirm the counts the paper reports.

Cite ChemOrigins when you use these annotations; the citation is in the manuscript's reference
list and in the source repository.
