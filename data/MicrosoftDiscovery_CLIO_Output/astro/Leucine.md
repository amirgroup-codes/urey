# Experimental Protocol Drafting Task: Leucine — Pathway P5

## A. Overview

- Target: leucine (racemic).
- Pathway: one step. Supplied α-ketoisocaproate undergoes Pd/C-catalysed hydrogenative reductive amination:
  $$\text{C}_6\text{H}_{10}\text{O}_3 + \text{NH}_3 + \text{H}_2 \rightarrow \text{C}_6\text{H}_{13}\text{NO}_2 + \text{H}_2\text{O}$$
  (written in the task with $\text{NH}_4\text{HCO}_3$ as the ammonia source, releasing $\text{CO}_2$).
- Expected outcome: with Pd, Kaur et al. (2024) report **52–88% combined amino-acid + hydroxy-acid yield across substrates, with >5:1 amino-acid selectivity in almost all cases**. The leucine-specific yield is in their Fig. 2 (image) and was not extracted.
- Status: a laboratory benchmark. A natural Pd-on-carbon catalyst is not claimed.

## B. Protocol

### Step 1 — Pd/C reductive amination of α-ketoisocaproate
- Reagents and materials: sodium α-ketoisocaproate (CAS 4502-00-5); $\text{NH}_4\text{HCO}_3$; $\text{H}_2$; Pd/C at **1 mol% Pd (32 ppm relative to substrate)**. The source characterised its Pd catalyst as a mixture of Pd/C and PdO/C.
- Exact quantities: **30 mM ketoacid, $\text{NH}_4\text{HCO}_3$ 5 equiv (150 mM)**. Volume **1 mL** **[EXTRAPOLATED]** from the paper's 1 mL pyruvate screen.
- Conditions: **5 bar $\text{H}_2$, pH 8, 22 °C, 72 h**, anoxic aqueous suspension.
- Alternative reductant (confirmed): **sodium formate, 5 equiv, without $\text{H}_2$**. With Pd this gave similar yields and selectivity.
- Equipment: pressure reactor rated for $\text{H}_2$, stirring.
- Procedure: charge catalyst and solution; purge and pressurise with $\text{H}_2$; stir 72 h at 22 °C; vent; filter.
- Analytical characterisation: quantitative $^1$H NMR with dimethyl sulfone internal standard (source method); LC-MS against authentic leucine and 2-hydroxyisocaproic acid.
- Expected yield: see Section A; leucine-specific value **not confirmed**.
- Safety: $\text{H}_2$ under pressure; Pd/C can ignite solvent vapours when dry.
- Citation: Kaur et al. 2024, https://doi.org/10.1016/j.chempr.2024.02.001.

## C. Consolidated materials and equipment list
- Reagents: α-ketoisocaproate, $\text{NH}_4\text{HCO}_3$, $\text{H}_2$ or sodium formate, Pd/C.
- Equipment: $\text{H}_2$ pressure reactor, NMR, LC-MS.

## D. Controls
- No catalyst (no reduction in the source).
- No $\text{H}_2$ / no formate.
- Ni/$\text{SiO}_2$–$\text{Al}_2\text{O}_3$ (10 mol%) and Aletai meteorite as less selective, more geologically relevant comparisons.
- Quantify 2-hydroxyisocaproic acid (`rxn_014`); authentic leucine standard; $^{15}\text{N}$-ammonium **[EXTRAPOLATED]**.

## E. Gaps and uncertainties
- No demonstrated natural Pd/C assemblage with this loading and activity.
- The ketoacid is supplied.
- The leucine-specific conversion and amino/hydroxy ratio were not read from the paper; do not report the cross-substrate range as a leucine value.

---
Source network basis: [../knowledge/task_prompts/Leucine.md](../knowledge/task_prompts/Leucine.md) (pathway P5, critic confidence 0.95).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/leucine_sources.md](../knowledge/molecule_bibliographies/leucine_sources.md) lists the **55** records (OpenAlex + Europe PMC) whose title or abstract mentions leucine together with an origin-of-life term. That is fewer than 100.
- Kaur et al. 2024, *Chem* 10:1528–1540, https://doi.org/10.1016/j.chempr.2024.02.001 — **checked against open-access full text**. Confirmed: α-ketoisocaproate in the panel; Pd/C 1 mol% (32 ppm); 30 mM; $\text{NH}_4\text{HCO}_3$ 5 equiv; 5 bar $\text{H}_2$; pH 8; 22 °C; 72 h; Pd 52–88% combined, >5:1 in almost all cases; formate alternative. **Not confirmed:** the leucine-specific yield (Fig. 2 image).
