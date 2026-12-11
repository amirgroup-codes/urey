# Experimental Protocol Drafting Task: L-Proline — Pathway P1

## A. Overview

- Target: L-proline.
- Pathway: acrylonitrile + NH3 -> beta-aminopropionitrile -> beta-aminopropionaldehyde -> aminoaldehyde cyanohydrin -> hydroxythioamide -> thiolactam -> proline aminonitrile -> acidic hydrolysis to proline.
- Expected outcome: a cyanosulfidic proline pathway that is mechanistically coherent and supported by the cited Patel et al. route through the proline aminonitrile stage; free proline recovery is chemically plausible but not directly measured in the source network.
- Yield statement: the task notes that the final sequence reaches approximately 32% conversion to the proline aminonitrile, but it does not claim a corresponding isolated free-proline yield.

## B. Protocol

### Step 1 — ammonia conjugate addition to acrylonitrile
- Reagents and materials: acrylonitrile, NH3, deoxygenated water, reactor.
- Exact quantities: 1:1 stoichiometric approximation, pH 7–9.0, concentration range 1–20 mM for reaction screening.
- Conditions: 20–35 °C, 1 atm, mild stirring, anoxic conditions.
- Equipment: sealed glass or pressure-safe ampoule.
- Procedure:
  1. Charge deoxygenated water and acrylonitrile.
  2. Add NH3 to maintain pH 7–9.
  3. Allow beta-aminopropionitrile to accumulate.
- Workup: transfer crude aminonitrile directly to the photoreduction step.
- Analytical characterization: LC-MS/HPLC to confirm beta-aminopropionitrile.
- Safety: acrylonitrile is toxic; NH3 is corrosive.
- Citations: Patel et al., 2015; the step is treated as a literature-supported precursor formation but not as a fully yielded environmental route on its own.

### Step 2 — sulfide-driven photoreduction to beta-aminopropionaldehyde
- Reagents and materials: beta-aminopropionitrile, H2S, Cu source, quartz photoreactor, water.
- Exact quantities: 1–20 mM aminonitrile, 5–100 mM sulfide, 10–100 μM Cu, pH 7–8.5; UV exposure in a surface-accessible range.
- Conditions: 20–40 °C, 1 atm, quartz reactor, 0.5–12 h irradiation.
- Procedure:
  1. Charge aminonitrile-sulfide-copper solution under anoxic conditions.
  2. Irradiate while monitoring aldehyde formation and sulfide consumption.
  3. Quench promptly and carry the aldehyde to the next capture step.
- Workup: direct carry-forward; avoid prolonged free aminoaldehyde storage.
- Analytical characterization: HPLC/LC-MS to track beta-aminopropionaldehyde.
- Safety: H2S is lethal; UV shielding and gas detection are mandatory.
- Citations: Patel et al., 2015; Ranjan et al., 2018. The exact Cu/sulfide dosing is flagged [EXTRAPOLATED] because the task identifies it as a proposed screen rather than a final validated recipe.

### Step 3 — cyanohydrin capture, thioamide formation, thiolactam cyclization, and proline aminonitrile formation
- Reagents and materials: beta-aminopropionaldehyde, HCN, H2S, water.
- Exact quantities: 1–20 mM aldehyde, cyanide/HCN in slight excess over the aldehyde, pH 6.5–8.0, sulfur addition according to the reaction notes.
- Conditions: 20–35 °C, dark or dim light, 1 atm, short reaction windows, immediate transfer to next stage.
- Equipment: sealed reactor and pH-controlled vessel.
- Procedure:
  1. Combine aminoaldehyde and cyanide under mild conditions to form the cyanohydrin.
  2. Add H2S to generate the hydroxythioamide.
  3. Cyclize to the thiolactam.
  4. Add HCN and sulfur to form the proline aminonitrile.
- Workup: carry forward to the acidic hydrolysis screen without isolating every intermediate.
- Analytical characterization: LC-MS, HPLC and NMR to distinguish cyclic thiolactam from aminonitrile and unreacted aldehyde.
- Expected yield/conversion: the workflow is mechanistically supported and the workspace cites about 32% conversion at the proline aminonitrile stage, but no direct free-proline yield is claimed.
- Safety: cyanide, H2S, and sulfur-containing reagents are hazardous; all work must be in a ventilated hood with gas monitoring.
- Citations: Patel et al., 2015.

### Step 4 — acidic hydrolysis to proline
- Reagents and materials: proline aminonitrile, water, acid source.
- Exact quantities: 0.1–10 mM aminonitrile, pH 0–1, residence time from 1 day to several weeks; the task explicitly calls this a proposed, unvalidated screen.
- Conditions: dark acidic geothermal-style compartment, 20–80 °C or near room temperature if the acid is gentle; this is a screening window rather than a demonstrated optimum.
- Equipment: acid-resistant vessel with pH control and monitoring.
- Procedure:
  1. Move the aminonitrile mixture to a separate acidic compartment.
  2. Maintain pH 0–1 and monitor conversion to amide and free proline.
  3. Sample throughout and determine the aminonitrile-to-proline conversion.
- Workup: isolate product by cation exchange or direct HPLC analysis.
- Analytical characterization: HPLC/LC-MS and chiral analysis for L- and D-proline; quantify amide decomposition and remaining aminonitrile.
- Expected yield/conversion: supported as a chemical continuation, but the task states acidic surface hydrolysis remains proposed rather than demonstrated under the specified environmental conditions.
- Safety: strongly acidic conditions plus cyanide residues and sulfur compounds require rigorous controls.
- Citations: Patel et al., 2015; the acid strength and time window are explicitly treated as modeled rather than final validated conditions.

## C. Consolidated materials and equipment list
- Reagents: acrylonitrile, NH3, H2S, Cu source, HCN, sulfide, water, acid, sulfur species.
- Equipment: quartz photoreactor, sealed chemical vessels, pH control station, LC-MS/HPLC, chiral analysis setup.

## D. Controls
- No-light control for the photoreduction stage.
- No-acid control for the hydrolysis stage.
- Authentic standards: L-proline, D-proline, and the aminonitrile precursor.
- Optional isotopic control: 15N-ammonia or 13C-labeled cyanide.

## E. Gaps and uncertainties
- The workspace repeatedly marks the final hydrolysis of the proline aminonitrile as proposed, not demonstrated.
- There is no direct free-proline recovery measurement in the source network, only conversion through the aminonitrile stage.
- Sulfur speciation, copper precipitation and competing oligomerization remain unresolved environmental obstacles. Ranjan et al. (2018) found that volcanic outgassing could supply prebiotically relevant SO$_2$-derived anions but not $\text{H}_2\text{S}$-derived anions, so the 5–100 mM sulfide window in Step 2 needs its own source justification.

---
Source network basis in workspace: L-Proline task file and Patel et al. (2015) route summary.

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/proline_sources.md](../knowledge/molecule_bibliographies/proline_sources.md) lists the **43** records (OpenAlex + Europe PMC) whose title or abstract mentions proline together with an origin-of-life term. That is fewer than 100, and most of them use proline as an organocatalyst rather than a synthesis target.
- Patel et al. 2015, *Nat. Chem.* 7:301–307, https://doi.org/10.1038/nchem.2202 — **confirmed at abstract level** (UV/$\text{H}_2\text{S}$/Cu reductive homologation of HCN gives amino-acid precursors). The full text was not machine-accessible, so the **~32% proline-aminonitrile figure and the step conditions were not checked**.
- Ranjan et al. 2018, *Astrobiology* 18:1023–1040, https://doi.org/10.1089/ast.2017.1770 — confirmed; it weakens the high-sulfide assumption (Section E).
