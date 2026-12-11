# Experimental Protocol Drafting Task: Aspartate, stereochemically unspecified — Pathway P1

## A. Overview

- Target: aspartate (racemic; no stereochemical control).
- Pathway: one step. Supplied oxaloacetate (OAA) and ammonia undergo reductive amination on FeS that was partially electroreduced to $\text{Fe}^0$ ("FeS_PERM"). The embedded $\text{Fe}^0$ is a consumed reductant, not a catalyst:
  $$\text{C}_4\text{H}_4\text{O}_5 + \text{NH}_3 + \text{Fe}^0 + \text{H}^+ \rightarrow \text{C}_4\text{H}_6\text{NO}_4^- + \text{Fe}^{2+} + \text{H}_2\text{O}$$
- Expected outcome: **64% aspartate from OAA** (Kitadai et al. 2019; yield relative to starting OAA). This is a laboratory precursor-conversion yield, not an environmental yield.
- The catalyst preparation (Step 0) is an addition required to make Step 1 work; it is the published preparation, not a new route step.

## B. Protocol

### Step 0 — preparation of FeS_PERM (required material preparation)
- Reagents and materials: laboratory-prepared FeS (mackinawite), carbon working electrode, Ag/AgCl reference electrode (saturated KCl), NaCl, $\text{CO}_2$ gas containing 4 ppm $\text{H}_2\text{S}$, multi-potentiostat.
- Conditions: FeS deposited on the carbon electrode; constant potential **−0.7 V vs SHE for 7 days** in **100 mM NaCl** saturated with **1 atm $\text{CO}_2$ containing 4 ppm $\text{H}_2\text{S}$**, **pH 6 ± 0.25**, **23–25 °C**. Start the $\text{CO}_2$/$\text{H}_2\text{S}$ flow at least 1 h before applying potential. Convert potentials with $E(\text{SHE}) = E(\text{Ag/AgCl}) + \text{offset}$ as in the source.
- Workup: dry under vacuum; store and handle anoxically.
- Characterisation: XRD. $\alpha$-Fe$^0$ (body-centred cubic) gives a peak at 2$\theta$ = 44.7°, growing at the expense of mackinawite; no $\text{Fe}^0$ signal is seen at −0.6 V.
- Note: about 50% of the FeS remained on the electrode after 7 days at −0.7 V (the rest floated off with gas bubbles). Weigh the recovered material.
- Citation: Kitadai et al. 2019, https://doi.org/10.1126/sciadv.aav7848.

### Step 1 — reductive amination of oxaloacetate on FeS_PERM
- Reagents and materials: FeS_PERM (Step 0); oxaloacetic acid (CAS 328-42-7); $\text{NH}_4\text{Cl}$ (CAS 12125-02-9); NaOH; deaerated water; $\text{N}_2$ (>99.99995%); glovebox with $\text{N}_2$/$\text{H}_2$ 96:4.
- Exact quantities (published): 30 mL serum bottle charged with **100 mg FeS_PERM**; add **0.75 mL of deaerated 1 M $\text{NH}_4\text{Cl}$ containing 10 mM oxaloacetic acid**, then **0.75 mL of deaerated 0.5 M NaOH**. Final 1.5 mL contains **5 mM OAA** and **0.5 M total ammonia/ammonium** at **pH 9.6**.
- Conditions: seal in the glovebox (butyl rubber stopper, aluminium crimp); flush headspace with $\text{N}_2$ at 50 mL min$^{-1}$ for 10 min; rotate at **60 rpm for 48 h at 23–25 °C**. **No applied potential** during this step.
- Procedure:
  1. Charge FeS_PERM into the bottle inside the glovebox and seal.
  2. Flush with $\text{N}_2$.
  3. Inject the $\text{NH}_4\text{Cl}$/OAA solution, then the NaOH solution.
  4. Rotate for 48 h.
  5. Filter through a 0.2 µm PTFE membrane, record pH, filter again before analysis.
- Analytical characterisation: quantify aspartate, malate, pyruvate and alanine against authentic standards (the specific instrument method is in the source's Methods/SI and was not extracted). Pyruvate and alanine track the competing decarboxylation (`rxn_014`).
- Expected yield: **64% aspartate** (Kitadai et al. 2019, Fig. 3/table S1).
- Safety: concentrated ammonia/NaOH; anoxic handling of pyrophoric-prone fine iron; electrochemical cell with $\text{H}_2\text{S}$-containing gas.
- Citation: Kitadai et al. 2019, https://doi.org/10.1126/sciadv.aav7848.

## C. Consolidated materials and equipment list
- Reagents: FeS, NaCl, $\text{CO}_2$/4 ppm $\text{H}_2\text{S}$ gas, oxaloacetic acid, $\text{NH}_4\text{Cl}$, NaOH, $\text{N}_2$, $\text{N}_2$/$\text{H}_2$ glovebox gas.
- Equipment: potentiostat, carbon electrode, Ag/AgCl reference, XRD, vacuum drying, 30 mL serum bottles with butyl stoppers, rotator, 0.2 µm PTFE filters, pH meter, HPLC or LC-MS.

## D. Controls (all used in the source unless marked)
- As-prepared (non-electroreduced) FeS.
- Commercial $\alpha$-$\text{Fe}^0$ (95–105 nm, 4–6 m$^2$ g$^{-1}$). With pure $\text{Fe}^0$, pyruvate and alanine formed in amounts comparable to aspartate, so selectivity was lower than with FeS_PERM.
- No solid reductant.
- Dissolved $\text{FeCl}_2$ (0.375 mL of 200 mM) and pure $\text{H}_2$ gas as alternative reductants.
- Authentic aspartate standard; $^{15}\text{N}$-$\text{NH}_4\text{Cl}$ labelling **[EXTRAPOLATED]** (not in the source) to confirm nitrogen incorporation.

## E. Gaps and uncertainties
- Natural generation of FeS_PERM requires a sustained potential of ≤ −0.7 V vs SHE; the authors argue this is reachable in $\text{H}_2$-rich alkaline vents (e.g. 100 °C, pH 10, 1 mmol kg$^{-1}$ $\text{H}_2$), but this was not demonstrated in situ.
- 0.5 M ammonia is far above plausible bulk-ocean levels.
- OAA decarboxylates with a half-life of hours, so its supply must be close in time and space to the FeS_PERM surface.
- FeS_PERM did **not** produce organics from $\text{CO}_2$ (≤100 °C, ≤7 days), so OAA must be supplied externally.

---
Source network basis: [../knowledge/task_prompts/Aspartate.md](../knowledge/task_prompts/Aspartate.md) (pathway P1, critic confidence 0.90).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/aspartate_sources.md](../knowledge/molecule_bibliographies/aspartate_sources.md) lists 100 of the **103** records (OpenAlex + Europe PMC) whose title or abstract mentions aspartate/aspartic acid together with an origin-of-life term.
- Kitadai, Nakamura, Yamamoto, Takai, Yoshida & Oono 2019, *Sci. Adv.* 5:eaav7848, https://doi.org/10.1126/sciadv.aav7848 — **checked against open-access full text**. Confirmed: 64% aspartate; 5 mM OAA; 0.5 M ammonia; pH 9.6; 48 h; 23–25 °C; FeS electroreduced at −0.7 V vs SHE for 7 days; no potential during the reaction; FeS_PERM much more effective than as-prepared FeS; no organics from $\text{CO}_2$. Added from the text: catalyst mass (100 mg), solution volumes, bottle size, rotation, electrolysis medium, and the control set.
