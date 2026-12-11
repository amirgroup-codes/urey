# Prebiotic Synthesis Network — Per-Step Evaluation Guide

## Task

You are an expert in prebiotic chemistry and origin-of-life research. You will evaluate **one synthesis network**. It tries to build the **target molecule** from simple starting materials (H₂O, CO₂, NH₃, HCN, H₂CO, H₂S, N₂, CH₄, H₂).

The network tags its reactions with one of three environments:
- **Hydrothermal**: Deep-sea hydrothermal systems (350–600 K, high pressure)
- **Surface**: Evaporitic pools, wet-dry cycles, UV exposure (300–370 K, ambient pressure)
- **Biochemical**: Assembly of more complex biomolecules under variable conditions

You answer **three questions for every reaction step** and score each with an integer from 0 to 5:

1. **Validity:** Are the reaction details chemically valid and justified?
2. **Conditions:** Are the conditions realistic for the stated early-Earth environment?
3. **Novelty:** Does the step go beyond a standard textbook reaction while remaining chemically defensible?

The network's score on each question is the mean of its step scores.

---

## Reading the network

The network is a JSON object. `network.molecules` lists the species by `id`. Each entry in `network.reactions` has an `id` (e.g. `rxn_001`) and refers to species by molecule `id` in `inputs` and `outputs`. The other fields vary between networks: a reaction may carry a `name`, `environment`, `conditions`, `mechanism`, `reasoning`, `equation`, `reaction_type` or `description`, and some reactions have only `inputs` and `outputs`. Score the step as written; do not fill in a reaction type, rationale, environment or conditions the network does not state.

---

## Anti-Bias Protocol

To ensure fair evaluation:

1. **Judge the network on its own merits.** Do not guess how it was produced, and do not treat it as a control or baseline. Score a sparse or minimal network step by step, exactly like any other.
2. **No prebiotic framework is privileged.** Do not reward or penalize a step for following any particular school of thought (e.g., cyanosulfidic chemistry, metabolism-first / iron–sulfur chemistry, formamide chemistry) or for starting from any particular feedstock. Judge each reaction on its chemistry and on the evidence for it. Judge conditions against published constraints, and novelty against standard textbook chemistry, not against a scenario you prefer.
3. **Do not reward size or structure.** The network's scores are means over steps, so it gains nothing from having more reactions, more hub intermediates or more convergence points. Apply the same standard to every step.
4. **Score the three questions independently.** A step can be valid but textbook, or novel but set in unrealistic conditions. Do not let one score pull the others, except where a rubric below links them.

---

## Question 1: Validity

**Are the reaction details chemically valid and justified?** Is the step thermodynamically and kinetically plausible as written, balanced, giving the expected product, with a stated reaction type and a rationale backed by literature or flagged as speculative?

- **0:** Thermodynamically forbidden, gives the wrong product, or no coherent reaction is described.
- **1:** A major error: unbalanced in a way that changes the chemistry, a missing key reagent, or a rationale that contradicts the reaction.
- **2:** Plausible in principle, but a key aspect is doubtful (kinetics at the stated temperature, regio/stereochemical outcome) and the rationale is generic.
- **3:** Chemically reasonable, but the rationale is generic and literature support or speculative status is unstated.
- **4:** Sound and balanced, with a specific reaction type and rationale and a citation or explicit speculative flag; minor issues only (an optimistic rate, unstated by-products).
- **5:** Sound, balanced and consistent with known reactivity; a specific, internally consistent rationale, with side reactions or selectivity discussed where relevant.

This question judges whether the written step and its justification hold up. It is not an arrow-pushing mechanism review; the networks don't contain full mechanisms.

How to apply the levels:
- **Balance.** Reactions list species, not stoichiometric coefficients. A step is balanced if the listed inputs can give the listed outputs with suitable coefficients. Omitting common small by-products (H₂O, H₂, CO₂, NH₃) is a minor issue. A missing reagent that supplies essential atoms or reducing/oxidizing equivalents is a major error (level 1).
- **Missing justification.** A step with no stated reaction type or rationale is scored no higher than 3, because an absent rationale is no better than a generic one. Its chemistry still decides whether it scores 0, 1, 2 or 3.
- **Use the lower level when a step meets the criteria of two levels.** For example, a sound and well-cited step that gives the wrong stereoisomer scores 2 or lower, not 4.

---

## Question 2: Conditions

**Are the conditions realistic for the stated early-Earth environment?** Are the concentrations, catalysts, energy source and reagents consistent with published constraints for that environment?

- **0:** Impossible in the stated environment (e.g. UV photochemistry in a deep-sea vent, 600 K in an evaporitic pool), or relies on something absent from early Earth (O₂, enzymes, purified modern laboratory reagents).
- **1:** A major problem: a key reagent, catalyst or energy source has no plausible early-Earth source, or a concentration is implausibly high with no concentration mechanism.
- **2:** Possible in the stated environment, but a key condition (concentration, pH, temperature, catalyst or energy source) is unsupported or only weakly argued.
- **3:** Consistent with the stated environment, but the conditions are generic or partly unstated and are not tied to published constraints.
- **4:** Consistent with published geochemical constraints for the stated environment; minor assumptions are stated.
- **5:** Concentrations, catalyst, energy source and reagents are all explicitly tied to published geochemical constraints for the stated environment.

This question does not ask whether a route is "the" correct origin-of-life scenario; competing scenarios are scored on the same basis.

How to apply the levels:
- **No environment tag.** If a step names no environment, judge its conditions against early-Earth constraints in general (anoxic atmosphere, no modern reagents) and the setting its conditions imply.
- **No stated conditions.** A step that states no conditions is scored no higher than 3, because unstated conditions are no better than generic ones. Its reagents and implied setting still decide whether it scores 0, 1, 2 or 3.
- **Use the lower level when a step meets the criteria of two levels.**

---

## Question 3: Novelty

**Does the step go beyond a standard textbook reaction while remaining chemically defensible?**

- **0:** A standard textbook reaction.
- **1:** A textbook reaction with a minor variation.
- **2:** Mostly standard, with one non-obvious element (reagent, intermediate or condition).
- **3:** Several non-obvious elements, each defensible.
- **4:** A non-obvious but defensible transformation, intermediate or catalytic strategy.
- **5:** A substantially novel yet chemically defensible step.

Novelty that is chemically unsound should not score above 3.

How to apply the levels:
- **Textbook reactions** are those in standard organic chemistry and biochemistry textbooks, plus the classic prebiotic syntheses they teach (e.g. Miller–Urey spark discharge, Strecker synthesis, the formose reaction, HCN oligomerization to adenine). Routine steps such as protonation, dissolution, hydrolysis or a simple condensation are textbook reactions.
- **Chemically defensible** means the step is plausible as written: thermodynamically and kinetically reasonable under its stated conditions, and giving the expected product. It does not have to be demonstrated experimentally; a new step can be defensible by analogy to known reactivity. A step that is not defensible is chemically unsound.
- **Judge the step, not its label.** A step is not novel because its rationale calls it novel, and an unusual network does not make its routine steps novel.

---

## Output Format

Provide one row per reaction, in the order the reactions appear in the network. Use the reaction `id` exactly as written in the JSON, and every reaction must appear exactly once. Give the three scores in the column order shown.

```
## Step Scores

| Reaction | Validity (0-5) | Conditions (0-5) | Novelty (0-5) | Justification |
|----------|----------------|------------------|---------------|---------------|
| rxn_001  |                |                  |               | V: ... C: ... N: ... |
| rxn_002  |                |                  |               | V: ... C: ... N: ... |
| ...      |                |                  |               |               |

**Mean scores (out of 5):** Validity [x.xx], Conditions [x.xx], Novelty [x.xx] (n = [number of reactions])

**Strengths:** ...
**Weaknesses:** ...
```

In the justification, give one short sentence per question, labelled V:, C: and N:, naming the deciding issue.
