# ChemOrigins reference modules

The `pbmdl-*.json` files in this directory are curated reference networks from the ChemOrigins
database of experimentally supported prebiotic reactions. The `validate` stage of `pipeline.py`
compares generated reactions with them. They were not created by the Urey authors.

| File | Target | Used in the paper's benchmark |
| --- | --- | --- |
| `pbmdl-000001-L-Alanine.json` | L-Alanine | Yes |
| `pbmdl-000002-Serine.json` | Serine | Yes |
| `pbmdl-000003-Glycine.json` | Glycine | Yes |
| `pbmdl-000004-Glutamate.json` | Glutamate | Yes |
| `pbmdl-000005-L-Proline.json` | L-Proline | Yes |
| `pbmdl-000006-Arginine.json` | Arginine | Yes |
| `pbmdl-000007-Threonine.json` | Threonine | Yes |
| `pbmdl-000008-Valine.json` | Valine | Yes |
| `pbmdl-000010-Oxazole.json` | 2-Aminooxazole | No |

Each file holds one module with the keys `module` (identifier and description), `reactions` and
`img`. The reference file for a target is found by matching the name at the end of the filename.

## Attribution

Cite the original source when you use these files:

> Cuevas-Zuviria, B., Adam, Z., Cove, D. and Kacar, B. ChemOrigins: a community-curated database for
> origins-of-life chemistry. Interface Focus 15(5), 20250034 (2025).
> https://doi.org/10.1098/rsfs.2025.0034

The licenses of this repository do not cover these files. The terms set by the ChemOrigins project
apply. Database: https://chemorigins.bact.wisc.edu/
