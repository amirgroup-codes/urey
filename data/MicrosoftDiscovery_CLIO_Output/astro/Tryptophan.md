# Experimental Protocol Drafting Task: Tryptophan — Pathway P1

## A. Overview

- Target: tryptophan (trace analytical endpoint).
- Pathway: one empirical step. Continuous spark discharge through $\text{CH}_4$/$\text{NH}_3$/$\text{H}_2$ over heated water (Miller-type apparatus). The formal identity $11\,\text{CH}_4 + 2\,\text{NH}_3 + 2\,\text{H}_2\text{O} \rightarrow \text{C}_{11}\text{H}_{12}\text{N}_2\text{O}_2 + 21\,\text{H}_2$ balances atoms but is not a measured reaction.
- Expected outcome: Jiang et al. (2014) identified **15 natural + 2 non-natural amino acids (3-day run)** and **17 natural + 7 non-natural amino acids/amines (7-day run)** by LC-MS/MS after AQC derivatisation. Tryptophan is listed by the task as one of them; its detection is in the paper's Fig. 3 / Table S1 and was **not confirmed from the text**. No absolute yield is reported.
- The **4.3 mg** tryptophan figure in the paper is commercial racemic tryptophan used in a separate recrystallisation test, not a discharge yield (confirmed).

## B. Protocol

### Step 1 — spark discharge (Jiang et al. 2014 configuration)
- Reagents and materials: $\text{CH}_4$, $\text{NH}_3$, $\text{H}_2$; Milli-Q water.
- Exact quantities (published): bottom flask **250 mL containing 125 mL water heated to 80 °C (353 K)**; after evacuation, add $\text{CH}_4$, $\text{NH}_3$ and $\text{H}_2$ from **three separate 150 mL balloons**; refill **$\text{CH}_4$ and $\text{NH}_3$ every morning and night from 100 mL balloons** after evacuating.
- Conditions (published): spark between **two tungsten electrodes in a 250 mL top flask**, continuously for **3 or 7 days**. Voltage and operating pressure were not extracted **[EXTRAPOLATED: Tesla-coil discharge, closed system near 1 atm]**.
- Equipment: two-flask Miller apparatus with condenser loop; heating mantle; gas balloons; vacuum line.
- Procedure: fill and heat the water; evacuate; add gases; start discharge; replenish twice daily; after 3 or 7 days collect both the bottom-flask ("prebiotic") mixture and the top-flask discharge residue.
- Workup: analyse directly (source method).
- Analytical characterisation: AQC derivatisation, then UHPLC-MS/MS or HPLC-FD-MS/MS (source methods); LDI-TOF MS profiling. Add calibrated tryptophan quantification with an isotope-labelled internal standard **[EXTRAPOLATED]** to obtain the yield the source did not report.
- Safety: high-voltage discharge in flammable $\text{CH}_4$/$\text{H}_2$; ammonia; heated evacuated glassware.

## C. Consolidated materials and equipment list
- Reagents: $\text{CH}_4$, $\text{NH}_3$, $\text{H}_2$, water, AQC reagent.
- Equipment: Miller apparatus (250 mL flasks), tungsten electrodes, spark source, LC-MS/MS, LDI-TOF MS.

## D. Controls
- Full-process blank (apparatus, water, no discharge) **[EXTRAPOLATED]** — the paper shows a blank chromatogram only for alanine.
- $^{13}\text{CH}_4$ / $^{15}\text{NH}_3$ labelling **[EXTRAPOLATED]** to prove tryptophan is formed, not a contaminant.
- Authentic tryptophan standard; time course (day 1, 3, 7) to separate formation from destruction **[EXTRAPOLATED]**.

## E. Gaps and uncertainties
- Tryptophan detection itself was not confirmed from the text.
- No absolute yield, carbon balance or precursor sequence is established.
- A highly reducing $\text{CH}_4$/$\text{NH}_3$/$\text{H}_2$ atmosphere must be justified separately. Hashimoto et al. (2007) model formation of a reducing early atmosphere from CI-like material; its quantitative results were not checked.

---
Source network basis: [../knowledge/task_prompts/Tryptophan.md](../knowledge/task_prompts/Tryptophan.md) (pathway P1, critic confidence 0.81).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/tryptophan_sources.md](../knowledge/molecule_bibliographies/tryptophan_sources.md) lists the **45** records (OpenAlex + Europe PMC) whose title or abstract mentions tryptophan together with an origin-of-life term. That is fewer than 100.
- Jiang, Dziedzic, Spacil, Zhao, Nilsson, Ilag & Córdova 2014, "Abiotic synthesis of amino acids and self-crystallization under prebiotic conditions", *Sci. Rep.* 4:6769, https://doi.org/10.1038/srep06769 — **checked against open-access full text**. Confirmed: gas mixture; 80 °C water; 3 or 7 days; twice-daily replenishment; tungsten electrodes; amino-acid counts; 4.3 mg tryptophan was a recrystallisation standard. **Not confirmed:** tryptophan in the discharge products (figure/SI only).
- Hashimoto, Abe & Sugita 2007, "The chemical composition of the early terrestrial atmosphere: Formation of a reducing atmosphere from CI-like material", *J. Geophys. Res. Planets* 112, https://doi.org/10.1029/2006je002844 — **existence and title confirmed (Crossref)**; content not checked.
- Kasting (1982), Miller (1957) and Ménez et al. (2018), mentioned in the task notes, were not checked.
