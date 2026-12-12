# Single-prompt baseline

The Single-prompt configuration (label `Naive`, judge letter `A`) is a baseline without multi-agent
generation or refinement. It imitates a chemist asking a chat assistant for a pathway in plain
language. It was run by hand, so the repository contains no script for it. The resulting networks are
stored as `data/reaction_networks/<model>/network_<Molecule>_Naive_run1_attempt1.json`.

The two prompts below are transcribed from Supplementary Section S2 of the paper. Replace
`[Target Molecule]` with the target name. The supplementary text describes the procedure in the
ChatGPT interface with web search enabled.

The agent prompts are in [`config/prompts.py`](../config/prompts.py); a browsable version is in
[`docs/prompts.html`](../docs/prompts.html).

## Prompt 1: generate a pathway

```text
Generate a prebiotic synthesis pathway for [Target Molecule]. Start from simple molecules available on early Earth and show me the step-by-step reactions to make [Target Molecule]. Also create a visualization for the pathway.
```

## Prompt 2: convert the answer to JSON

The doubled braces appear in the published prompt and are kept as printed.

```text
You MUST output a JSON object with this structure. You are free to add other details from your synthesis network that you created in your visualization.
json
{{
"target_molecule": "<name of target>",
"network": {
"molecules": [
{{
    "id": "mol_001",
    "formula": "<chemical formula>",
    "iupac_name": "<IUPAC name>",
    "common_name": "<common name or null>",
    "inchi": "<InChI string or null>",
}}
],
"reactions": [
{{
    "id": "rxn_001",
    "inputs": ["mol_001", "mol_002"],
    "outputs": ["mol_003"]
}}
]
}
}}
```
