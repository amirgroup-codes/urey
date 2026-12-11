# Experimental Protocol Drafting Task: Asparagine, stereochemically unspecified — Pathway P1

## A. Overview

- Target: asparagine (racemic), $\text{HOOC–CH(NH}_2\text{)–CH}_2\text{–CONH}_2$.
- Pathway (three steps; boundary feedstocks cyanoacetylene, HCN, $\text{NH}_3$, water):
  1. `rxn_004` $\text{HC}\equiv\text{C–CN} + \text{NH}_3 \rightarrow \text{H}_2\text{N–CH=CH–CN}$ (3-aminoacrylonitrile)
  2. `rxn_005` $\text{H}_2\text{N–CH=CH–CN} + \text{HCN} \rightarrow \text{NC–CH}_2\text{–CH(NH}_2\text{)–CN}$ (2-aminosuccinonitrile)
  3. `rxn_006` partial hydrolysis: $\text{C}_4\text{H}_5\text{N}_3 + 3\,\text{H}_2\text{O} \rightarrow \text{C}_4\text{H}_8\text{N}_2\text{O}_3 + \text{NH}_3$. The α-nitrile must go to the acid while the side-chain nitrile stops at the amide. **Note:** the task's reaction header shows one water; the balanced equation needs three.
- Expected outcome: Sanchez, Ferris & Orgel (1966) report that cyanoacetylene reacts with simple inorganic substances in water to give products including aspartic acid, asparagine and cytosine. The "~10%" scale attributed to Lemmon (1970) was not checked and is not an isolated asparagine yield.
- **All step conditions below are [EXTRAPOLATED] screening ranges proposed in the task**, not published optima.

## B. Protocol

### Step 1 — ammonia addition to cyanoacetylene (`rxn_004`)
- Reagents: cyanoacetylene (prepared and handled cold; not commercially routine), aqueous $\text{NH}_3$/$\text{NH}_4\text{Cl}$ buffer, deoxygenated water.
- Quantities and conditions **[EXTRAPOLATED]**: 1–50 mM cyanoacetylene; 10–200 mM total ammonia; pH 8.5–9.5; 300–320 K; ~1 bar; sealed, low-headspace, dark vials; sample from 1 h to 7 days.
- Analysis: $^1$H NMR and LC-MS for 3-aminoacrylonitrile (both alkene isomers); monitor cyanoacetylene loss and oligomers.
- Safety: cyanoacetylene is volatile, toxic and can polymerise exothermically; handle cold in a fume hood.

### Step 2 — HCN addition (`rxn_005`)
- Reagents: crude Step 1 mixture; NaCN/HCN.
- Quantities and conditions **[EXTRAPOLATED]**: 1–50 mM aminoacrylonitrile; 1–100 mM total cyanide; pH 8.0–9.5; 300–320 K; sealed; sample from 1 h to 7 days.
- Analysis: LC-MS/NMR for 2-aminosuccinonitrile; cyanide by ion-selective electrode or colorimetry; HCN oligomers.
- Safety: HCN/cyanide — cyanide-specific SOP, detector and antidote kit.

### Step 3 — partial hydrolysis to asparagine (`rxn_006`)
- Quantities and conditions **[EXTRAPOLATED]**: 1–20 mM aminodinitrile; pH 2.0–3.0 (HCl); 323–353 K; samples at 0.25, 1, 6, 24 and 72 h; log pH drift as ammonia is released; then cool to 300–310 K and adjust to pH 5.5–7.0 only if an asparagine maximum is seen.
- Analysis (time-resolved): dinitrile; **both monoamide regioisomers**; asparagine; aspartate; isoaspartate/succinimide. Use LC-MS/MS against authentic asparagine and the reversed monoamide (isoasparagine). Fit the provisional model $d[\text{D}]/dt = -k_f[\text{D}]$, $d[\text{Asn}]/dt = \phi k_f[\text{D}] - k_{loss}[\text{Asn}]$, measuring rather than assuming $k_f$, $\phi$ and $k_{loss}$.
- Safety: residual cyanide in acid releases HCN — strip cyanide (e.g. $\text{N}_2$ sparge into a caustic trap) before acidifying.

## C. Consolidated materials and equipment list
- Reagents: cyanoacetylene, $\text{NH}_3$/$\text{NH}_4\text{Cl}$, NaCN/HCN, HCl, deoxygenated water.
- Equipment: sealed vials, thermostatted blocks (300–353 K), pH meter, NMR, LC-MS/MS, caustic HCN scrubber.

## D. Controls
- No ammonia (Step 1); no cyanide (Step 2); no acid (Step 3).
- Spike authentic asparagine into Step 3 conditions to measure deamidation to aspartate (`rxn_012`).
- $^{15}\text{N}$-ammonia and $^{13}\text{C}$-cyanide **[EXTRAPOLATED]** to track which nitrogen ends up in the side-chain amide.

## E. Gaps and uncertainties
- No published optimum exists for any step; all values are screens.
- The decisive issue is regioselective hydrolysis (α-nitrile → acid, side-chain nitrile → amide) before asparagine deamidates to aspartate.
- Cyanoacetylene supply and co-location with HCN and $\text{NH}_3$ are boundary assumptions.
- Asparagine is labile in hot water (task notes, citing Glavin et al.); that statement was not checked.

---
Source network basis: [../knowledge/task_prompts/Asparagine.md](../knowledge/task_prompts/Asparagine.md) (pathway P1, critic confidence 0.87).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/asparagine_sources.md](../knowledge/molecule_bibliographies/asparagine_sources.md) lists the **12** records (OpenAlex + Europe PMC) whose title or abstract mentions asparagine together with an origin-of-life term. That is far fewer than 100.
- **Corrected citation:** the task index lists "Ferris and Orgel (1966)". The paper is Sanchez, Ferris & Orgel 1966, "Cyanoacetylene in prebiotic synthesis", *Science* 154:784–785, https://doi.org/10.1126/science.154.3750.784 — **confirmed at abstract level** (aspartic acid and asparagine among products). Step-level conditions were not available.
- Lemmon 1970, "Chemical evolution", *Chem. Rev.* 70:95–109, https://doi.org/10.1021/cr60263a003 — existence confirmed (Crossref); the ~10% figure not checked.
- "Glavin et al. (2024)": the closest match is Glavin et al., "Investigating the impact of x-ray computed tomography imaging on soluble organic matter in the Murchison meteorite", *Meteorit. Planet. Sci.* 59:105–133 (online Dec 2023, print Jan 2024), https://doi.org/10.1111/maps.14111. Its abstract does not mention asparagine, so the cited values (0.19 and 0.30 nmol g$^{-1}$) and the deamidation statement were **not confirmed** and the match is uncertain.
