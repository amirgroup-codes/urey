# Experimental Protocol Drafting Task: Glutamine — Pathway P5

## A. Overview

- Target: glutamine, $\text{H}_2\text{N–CO–CH}_2\text{CH}_2\text{–CH(NH}_2\text{)–COOH}$.
- Pathway (eight steps; critic confidence 0.57):
  1. `rxn_001` cyanoacetylene + HCN → maleonitrile
  2. `rxn_002` $\text{H}_2\text{S}$/Cu photoreduction → succinonitrile
  3. `rxn_003` partial photoreduction + hydrolysis → 3-cyanopropanal
  4. `rxn_006` HCN capture → 3-cyanopropanal cyanohydrin
  5. `rxn_007` Strecker → 2-aminoglutaronitrile (glutamine/glutamate aminodinitrile)
  6. `rxn_008` α-nitrile hydration → 2-amino-4-cyanobutanamide — **speculative**
  7. `rxn_013` side-chain nitrile hydration → glutamic acid diamide — **speculative**
  8. `rxn_014` selective α-amide hydrolysis → glutamine — **speculative; decisive unsupported step**
- Expected outcome: Steps 1–5 follow the cyanosulfidic chemistry of Patel et al. (2015), which reach the C5 aminodinitrile. The task cites ~90% (Step 2), ~89% (Step 3) and ~70% (Steps 4–5) from Patel et al.; **none of these were checked**. There is **no experimental precedent for Steps 6–8** and no free-glutamine yield.

## B. Protocol

### Steps 1–3 — cyanoacetylene to 3-cyanopropanal (`rxn_001`–`rxn_003`)
- Reagents: cyanoacetylene; HCN/NaCN; $\text{NH}_3$ buffer; NaSH/$\text{H}_2\text{S}$; CuCN (Cu(I)/Cu(II) photoredox).
- Conditions: all **[EXTRAPOLATED]** from the task — anoxic water, pH 8–9.5 (Step 1) and 7–9 (Steps 2–3), 300 K, 1 bar; UV irradiation at 254 nm in quartz for Steps 2–3 **[EXTRAPOLATED: the lamp used in related cyanosulfidic work]**. Copper loading, sulfide concentration, photon dose and stop time are **not specified** in the available sources; obtain them from Patel et al. (2015) SI before running.
- Procedure: hydrocyanate cyanoacetylene; irradiate with sulfide/Cu to succinonitrile; continue irradiation, sampling hourly **[EXTRAPOLATED]**, and stop when 3-cyanopropanal peaks.
- Analysis: $^1$H NMR/LC-MS for maleonitrile/fumaronitrile, succinonitrile, 3-cyanopropanal and over-reduction products; sulfide and Cu speciation.
- Safety: cyanoacetylene; HCN; $\text{H}_2\text{S}$; UV.

### Steps 4–5 — cyanohydrin and Strecker (`rxn_006`, `rxn_007`)
- Conditions **[EXTRAPOLATED]**: cyanide-containing anoxic water; pH 9.2 for capture (task value for the acrolein branch); then ammonia-rich solution at pH 8–9.5, 300–310 K, dark.
- Analysis: LC-MS/NMR for the cyanohydrin and the aminodinitrile; this is the most advanced supported intermediate.

### Steps 6–8 — hydration and selective hydrolysis (`rxn_008`, `rxn_013`, `rxn_014`)
- **No precedent.** Run as a kinetic study on the purified aminodinitrile (and, separately, on authentic glutamic acid diamide):
  - pH 1–4 (HCl), 300–330 K, dark, anoxic **[EXTRAPOLATED]**; sample over 0.25 h–14 days.
  - Quantify: aminodinitrile; both mono-amide/mono-nitrile isomers (including 2-amino-4-cyanobutanoic acid from `rxn_009`); glutamic acid diamide; **glutamine; isoglutamine** (the wrong monoamide); glutamate; **pyroglutamate** (glutamine cyclises readily, especially when heated in acid).
- Analysis: LC-MS/MS with authentic glutamine, isoglutamine, glutamate and pyroglutamate.

## C. Consolidated materials and equipment list
- Reagents: cyanoacetylene, HCN/NaCN, NaSH, CuCN, $\text{NH}_3$/$\text{NH}_4\text{Cl}$, HCl.
- Equipment: quartz photoreactor (254 nm), glovebox, thermostatted vials, LC-MS/MS, NMR, HCN/$\text{H}_2\text{S}$ monitoring.

## D. Controls
- No-light and no-Cu controls (Steps 2–3).
- Spike authentic glutamine into Step 8 conditions to measure loss to glutamate and pyroglutamate.
- $^{15}\text{N}$-ammonia **[EXTRAPOLATED]** to tell the α-amine from the side-chain amide nitrogen.

## E. Gaps and uncertainties
- **Steps 6–8 are unsupported**; there is no known condition that hydrolyses the α-amide selectively while preserving the side-chain amide.
- Glutamine cyclisation to pyroglutamate competes with any heating.
- Patel et al. (2015) step yields and conditions were not checked (full text inaccessible).
- Sulfide supply: Ranjan et al. (2018) found that volcanic outgassing supplies $\text{SO}_2$-derived anions more readily than $\text{H}_2\text{S}$-derived anions (see the Arginine report).

---
Source network basis: [../knowledge/task_prompts/Glutamine.md](../knowledge/task_prompts/Glutamine.md) (pathway P5, critic confidence 0.57).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/glutamine_sources.md](../knowledge/molecule_bibliographies/glutamine_sources.md) lists the **11** records (OpenAlex + Europe PMC) whose title or abstract mentions glutamine together with an origin-of-life term. That is far fewer than 100.
- Patel et al. 2015, *Nat. Chem.* 7:301–307, https://doi.org/10.1038/nchem.2202 — confirmed at abstract level (HCN reductive homologation with UV, $\text{H}_2\text{S}$ and Cu photoredox gives amino-acid precursors). Full text unavailable (HTTP 500 again on 2026-11-11), so the ~90%, ~89% and ~70% figures were **not checked**.
- Fernández-García, Grefenstette & Powner 2017, *Chem. Commun.* 53:4919–4921, https://doi.org/10.1039/c7cc02183f — **identified and confirmed at abstract level**: oxidation of acrolein gives glycidaldehyde (90%), and the authors demonstrate a link between Met, Glu and Gln and nucleotide synthesis. The task's claim that it supports the same cyanohydrin intermediate was not checked in detail.
