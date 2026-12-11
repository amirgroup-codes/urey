# Experimental Protocol Drafting Task: Lysine — Pathway P1

## A. Overview

- Target: lysine (tentative analytical endpoint).
- Pathway: one empirical step. Electrical discharge through $\text{CH}_4$/$\text{NH}_3$/$\text{N}_2$ over $\text{NH}_4\text{Cl}$-buffered water in a borosilicate flask. The formal equation in the task is atom-balanced bookkeeping, not a measured reaction.
- Expected outcome: lysine is among the GC-MS-identified products in Criado-Reyes et al. (2021). In the buffered borosilicate run, **total amino acids were 159.45 µg per mg of crude product** (Table 1). The lysine-specific abundance was not extracted (Supplementary Table S2).
- **Correction:** the task notes give lysine as "approximately 10.86 µg per mg crude". In the paper's main Table 1, 10.86 is the *aromatic miscellanea* value for the Teflon + borosilicate-pieces buffered run, not lysine. The lysine figure is unconfirmed and probably misattributed.

## B. Protocol

### Step 1 — buffered discharge in a borosilicate reactor
- Reagents and materials: $\text{CH}_4$, $\text{NH}_3$, $\text{N}_2$ (high purity); $\text{NH}_4\text{Cl}$; Milli-Q water.
- Exact quantities (published): **3 L borosilicate (Duran) flask containing 200 mL water** with **0.05 M $\text{NH}_4\text{Cl}$ buffer at pH 8.7**; gas phase **$\text{NH}_3$ 200 ± 20 mbar, $\text{CH}_4$ 200 ± 20 mbar, $\text{N}_2$ 100 ± 20 mbar**, plus ~24 mbar water vapour.
- Conditions (published): **room temperature**; spark between **tungsten electrodes** driven by a **Tesla coil at 30 kV**; sparking in the gas phase above the water. Discharge duration is in the source's SI #1 and was not extracted; use **7 days** **[EXTRAPOLATED]** with intermediate sampling until confirmed.
- Equipment: single 3 L borosilicate flask with tungsten electrodes; Tesla coil; vacuum/gas manifold. Comparison reactor: 1.5 L Teflon flask.
- Procedure:
  1. Fill the flask with 200 mL buffered water; evacuate.
  2. Admit $\text{NH}_3$, $\text{CH}_4$ and $\text{N}_2$ to the stated partial pressures.
  3. Run the discharge at room temperature. A thin brown organic film forms on the glass above the water level within a few hours.
  4. Collect the aqueous phase; lyophilise.
- Workup and storage: lyophilise and analyse immediately; samples stored at −80 °C for 1–2 weeks matched fresh ones.
- Analytical characterisation: GC-MS (source method), confirming identity by co-injection with authentic standards when library similarity is <98%. Add orthogonal LC-MS/MS of lysine against an authentic standard **[EXTRAPOLATED]**.
- Expected yield: see Section A.
- Safety: high-voltage discharge in a flammable $\text{CH}_4$ mixture; ammonia; evacuated glassware (implosion shield).

## C. Consolidated materials and equipment list
- Reagents: $\text{CH}_4$, $\text{NH}_3$, $\text{N}_2$, $\text{NH}_4\text{Cl}$, water.
- Equipment: 3 L borosilicate flask, 1.5 L Teflon flask, borosilicate pieces (17 g), tungsten electrodes, Tesla coil (30 kV), vacuum manifold, lyophiliser, GC-MS, LC-MS/MS.

## D. Controls (published unless marked)
- Teflon reactor, buffered and unbuffered (unbuffered starts at pH ~11.1 and drifts down ~2 units).
- Teflon reactor with 17 g borosilicate pieces submerged.
- No-discharge blank **[EXTRAPOLATED]**.
- Authentic lysine standard; $^{13}\text{CH}_4$ and $^{15}\text{NH}_3$ labelling **[EXTRAPOLATED]** to confirm the lysine assignment is not contamination.

## E. Gaps and uncertainties
- The lysine-specific abundance, discharge duration and spark parameters beyond 30 kV were not extracted.
- The lysine identification is GC-MS-based and should be confirmed orthogonally.
- The strongly reducing gas mix and a natural interface equivalent to laboratory borosilicate are not established.
- Silicon-containing organic films formed; the authors attribute incomplete mass balance to organosilicon compounds.

---
Source network basis: [../knowledge/task_prompts/Lysine.md](../knowledge/task_prompts/Lysine.md) (pathway P1, critic confidence 0.78).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/lysine_sources.md](../knowledge/molecule_bibliographies/lysine_sources.md) lists the **57** records (OpenAlex + Europe PMC) whose title or abstract mentions lysine together with an origin-of-life term. That is fewer than 100.
- Criado-Reyes, Bizzarri, García-Ruiz, Saladino & Di Mauro 2021, "The role of borosilicate glass in Miller-Urey experiment", *Sci. Rep.* 11:21009, https://doi.org/10.1038/s41598-021-00235-4 — **checked against open-access full text**. Confirmed: lysine among identified products; gas partial pressures; 0.05 M $\text{NH}_4\text{Cl}$ at pH 8.7; room temperature; 3 L Duran flask with 200 mL water; tungsten electrodes; 30 kV Tesla coil; reactor controls; GC-MS with co-injection. **Not confirmed and likely misattributed:** "10.86 µg lysine per mg crude" (see Section A).
