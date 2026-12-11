# Experimental Protocol Drafting Task: Phenylalanine — Pathway P8

## A. Overview

- Target: DL-phenylalanine.
- Pathway (two steps):
  1. `rxn_008` Fresh FeS precipitation: $\text{Fe}^{2+} + \text{H}_2\text{S} \rightarrow \text{FeS} + 2\,\text{H}^+$.
  2. `rxn_009` Reductive amination of supplied phenylpyruvate by fresh FeS. Formal balanced bookkeeping (not a measured product assignment):
     $$\text{C}_9\text{H}_8\text{O}_3 + \text{NH}_3 + 2\,\text{FeS} + 3\,\text{H}_2\text{O} \rightarrow \text{C}_9\text{H}_{11}\text{NO}_2 + 2\,\text{FeO(OH)} + 2\,\text{H}_2\text{S}$$
- Expected outcome (from the task notes, **not verified here**): up to ~53 mol% phenylalanine with fresh FeS at pH 9.2, 75 °C, 17 h, and ~49 mol% with ammonium bicarbonate near pH 9.3 (Huber & Wächtershäuser 2003).

## B. Protocol

### Step 1 — fresh FeS precipitation (`rxn_008`)
- Reagents and materials: $\text{FeSO}_4\cdot 7\text{H}_2\text{O}$ or $\text{FeCl}_2$; $\text{Na}_2\text{S}\cdot 9\text{H}_2\text{O}$; deoxygenated water; buffer.
- Exact quantities: **all [EXTRAPOLATED]** (proposed in the task as a screen, not taken from a publication): 1–10 mM $\text{Fe}^{2+}$; approximately stoichiometric total sulfide; pH 8.5–9.3; precipitation time screened 1–60 min; use the wet precipitate within 1 h.
- Conditions: 300–310 K **[EXTRAPOLATED]**; ~1 atm; strictly anoxic (glovebox or Schlenk line).
- Procedure: add sulfide to the stirred $\text{Fe}^{2+}$ solution; let the precipitate form; decant or centrifuge anoxically; use wet. **Do not dry or age** — the task notes that aged or dried FeS gave poor reproducibility.
- Characterisation: XRD/Raman for mackinawite versus greigite/pyrite; BET surface area; Fe(II)/total Fe titration.
- Safety: $\text{H}_2\text{S}$ release on acidification of sulfide.

### Step 2 — reductive amination of phenylpyruvate (`rxn_009`)
- Reagents and materials: phenylpyruvic acid (sodium salt); ammonium salt ($\text{NH}_4\text{Cl}$ or $\text{NH}_4\text{HCO}_3$); fresh wet FeS from Step 1.
- Benchmark conditions (task notes, **not verified here**): **pH 9.2–9.3, 75 °C (348 K), 17 h**, ~1 atm, anoxic.
- Loadings: **[EXTRAPOLATED]** screen proposed in the task: 0.1–1 mM phenylpyruvate, 10–100 mM total ammonia/ammonium, 5–20 mol Fe per mol substrate. The original publication's loadings must be obtained from the paper before claiming a reproduction.
- Equipment: sealed glass vials or ampoules in a heating block, prepared in a glovebox.
- Procedure: add substrate and ammonium buffer to the wet FeS; seal; heat 17 h; cool; centrifuge; filter.
- Analytical characterisation: LC-MS or derivatised GC-MS against authentic phenylalanine and phenyllactic acid (the expected carbonyl-reduction by-product **[EXTRAPOLATED]**); chiral analysis to confirm racemate. Characterise the spent solid (XRD/Mössbauer) instead of assuming FeO(OH).
- Safety: sulfide at 75 °C in sealed vessels; $\text{H}_2\text{S}$ on opening.

## C. Consolidated materials and equipment list
- Reagents: Fe(II) salt, $\text{Na}_2\text{S}$, phenylpyruvate, ammonium salt, buffer.
- Equipment: glovebox, sealed vials, 75 °C heating block, centrifuge, XRD/Raman, LC-MS.

## D. Controls
- No FeS; aged/dried FeS; no ammonium.
- Authentic phenylalanine standard; $^{15}\text{N}$-ammonium **[EXTRAPOLATED]**.
- Iron and sulfur mass balance to test the formal FeO(OH) bookkeeping.

## E. Gaps and uncertainties
- **The key yields and conditions (53 mol%, 49 mol%, pH 9.2–9.3, 75 °C, 17 h) could not be checked**: the source has no indexed abstract and its full text was not accessible.
- Phenylpyruvate is supplied. Keefe et al. (1995) found that $\text{CO}_2$ + FeS + $\text{H}_2\text{S}$ gave no amino acids, and that the system did not produce amino acids from carboxylic acids by reductive amination and carboxylation. This limits any extension to an autonomous FeS network but does not contradict amination of a supplied keto acid.
- The iron/sulfur products are unmeasured; FeO(OH) is bookkeeping only.

---
Source network basis: [../knowledge/task_prompts/Phenylalanine.md](../knowledge/task_prompts/Phenylalanine.md) (pathway P8, critic confidence 0.88).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/phenylalanine_sources.md](../knowledge/molecule_bibliographies/phenylalanine_sources.md) lists the **54** records (OpenAlex + Europe PMC) whose title or abstract mentions phenylalanine together with an origin-of-life term. That is fewer than 100.
- Huber & Wächtershäuser 2003, "Primordial reductive amination revisited", *Tetrahedron Lett.* 44:1695–1697, https://doi.org/10.1016/s0040-4039(02)02863-0 — **existence confirmed (Crossref); content not checked** (not in Europe PMC, no abstract). All Step 2 numbers depend on this paper.
- Keefe, Miller, McDonald & Bada 1995, *PNAS* 92:11904–11906, https://doi.org/10.1073/pnas.92.25.11904 — **confirmed at abstract level** (no amino acids, purines or pyrimidines from $\text{CO}_2$ with FeS/$\text{H}_2\text{S}$).
- Related, not checked: Hafenbradl, Keller, Wächtershäuser & Stetter 1995, *Tetrahedron Lett.* 36:5179–5182, https://doi.org/10.1016/0040-4039(95)01008-6 (reductive amination of α-oxo acids coupled to pyrite formation).
