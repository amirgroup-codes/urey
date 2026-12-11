# Experimental Protocol Drafting Task: Cysteine, stereochemistry unspecified — Pathway P10

## A. Overview

- Target: cysteine (trace).
- Pathway: one empirical step. A concentrated cyanide–ammonium–formaldehyde–sulfide mixture is heated under a $\text{CO}_2$/$\text{H}_2$ gas phase with a pyrite–pyrrhotite–magnetite mineral assemblage. The formal projection
  $$2\,\text{CH}_2\text{O} + \text{HCN} + \text{H}_2\text{S} \rightarrow \text{C}_3\text{H}_7\text{NO}_2\text{S}$$
  is atom-balanced but is **not** a mechanism; it omits the essential $\text{NH}_4\text{Cl}$ and gas phase.
- Expected outcome (task notes, **not verified here**): cysteine only at trace levels, alongside much larger glycine yields (Hennet, Holm & Engel 1992).
- This document is a **replication screen**, not a reproduction: the task notes state that run duration, pH, gas ratio, mineral loading and analytical workup are not available from the supplied information.

## B. Protocol

### Step 1 — mineral-buffered hydrothermal reaction (`rxn_016`)
- Reagents and materials: KCN; $\text{NH}_4\text{Cl}$; formaldehyde (formalin, methanol-free if available); $\text{Na}_2\text{S}\cdot 9\text{H}_2\text{O}$; pyrite ($\text{FeS}_2$), pyrrhotite ($\text{Fe}_{1-x}\text{S}$) and magnetite ($\text{Fe}_3\text{O}_4$) powders; $\text{CO}_2$ and $\text{H}_2$ gases; small Pt piece (apparatus/redox component).
- Exact quantities (task notes, **not verified here**): **KCN 0.19 M, $\text{NH}_4\text{Cl}$ 0.23 M, formaldehyde 0.18 M, $\text{Na}_2\text{S}$ ≈ 0.05 M** (sulfide experiment).
- Conditions (task notes, **not verified here**): **423 K (150 °C), ~10 atm under $\text{CO}_2$/$\text{H}_2$**, aqueous.
- Unknown parameters, screened here **[EXTRAPOLATED]**: mineral loading (equal masses of the three minerals, ~1 g each per 20 mL); $\text{CO}_2$:$\text{H}_2$ 1:1; sampling at 12, 24 and 72 h (the task's proposed schedule); rapid anoxic cooling.
- Equipment: TiO$_2$-lined autoclave rated well above 10 atm at 150 °C, with a small Pt component (both from the task notes, not verified); gas manifold; sampling valve.
- Procedure:
  1. Load minerals and Pt into the liner in a glovebox.
  2. Add the degassed reagent solution (add KCN last, at alkaline pH).
  3. Seal; charge $\text{CO}_2$/$\text{H}_2$ to ~10 atm at temperature.
  4. Heat to 150 °C; sample at the planned times through the valve into chilled anoxic vials.
- Workup: split each sample. Analyse one aliquot directly (free cysteine). Acid-hydrolyse the other (6 M HCl, 100 °C, 24 h **[EXTRAPOLATED]**) to distinguish free cysteine from workup-released cysteine. Protect thiols by alkylating with iodoacetamide or N-ethylmaleimide before analysis **[EXTRAPOLATED]**.
- Analytical characterisation: LC-MS/MS of the thiol-alkylated derivative and of cystine (oxidised dimer) against authentic standards; chiral analysis; quantify glycine as the internal comparison.
- Safety: **high hazard.** 0.19 M cyanide with ammonium and sulfide at 150 °C under pressure releases HCN and $\text{H}_2\text{S}$ on venting. Use an HCN/$\text{H}_2\text{S}$-monitored enclosure, a cyanide antidote plan, and a pressure-rated vessel. Formaldehyde is a carcinogen.

## C. Consolidated materials and equipment list
- Reagents: KCN, $\text{NH}_4\text{Cl}$, formaldehyde, $\text{Na}_2\text{S}$, pyrite, pyrrhotite, magnetite, $\text{CO}_2$, $\text{H}_2$, Pt.
- Equipment: TiO$_2$-lined autoclave, gas manifold, glovebox, LC-MS/MS, HCN/$\text{H}_2\text{S}$ detectors.

## D. Controls
- Full-process blank (minerals + gases + water only) to rule out contamination.
- No sulfide; no minerals; no Pt; Teflon liner instead of TiO$_2$.
- $^{13}\text{C}$-formaldehyde, $^{13}\text{C}$/$^{15}\text{N}$-KCN and $^{34}\text{S}$-sulfide **[EXTRAPOLATED]** to establish atom provenance.
- Spike recovery: add authentic cysteine at t = 0 to measure destruction at 150 °C.

## E. Gaps and uncertainties
- **The key experimental values (concentrations, 150 °C, 10 atm, trace cysteine) could not be checked**: the paper has no indexed abstract and its full text was not accessible.
- Duration, pH, gas ratio, mineral loading and workup are unknown; an exact reproduction is not possible from the available information.
- The reagent concentrations (~0.1–0.2 M) were not intended to represent natural hydrothermal fluids.
- The minerals are not demonstrated cysteine catalysts.
- Aubrey et al. (2009) found that amino-acid synthesis at 125–175 °C falls by orders of magnitude with a 10-fold concentration drop and that products decompose within about a week (abstract-level).

---
Source network basis: [../knowledge/task_prompts/Cysteine.md](../knowledge/task_prompts/Cysteine.md) (pathway P10, critic confidence 0.75).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/cysteine_sources.md](../knowledge/molecule_bibliographies/cysteine_sources.md) lists the **81** records (OpenAlex + Europe PMC) whose title or abstract mentions cysteine together with an origin-of-life term. That is fewer than 100.
- **Corrected citation:** the task index lists "Holm and Engel (1992)". The paper described is Hennet, Holm & Engel 1992, "Abiotic synthesis of amino acids under hydrothermal conditions and the origin of life: a perpetual phenomenon?", *Naturwissenschaften* 79:361–365, https://doi.org/10.1007/bf01140180 — **existence confirmed (Europe PMC); content not checked** (no abstract indexed).
- Aubrey, Cleaves & Bada 2009, *Orig. Life Evol. Biosph.* 39:91–108, https://doi.org/10.1007/s11084-008-9153-2 — confirmed at abstract level (added as a constraint).
