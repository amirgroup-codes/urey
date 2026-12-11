# Experimental Protocol Drafting Task: Glutamate, represented as stereochemically unspecified glutamic acid — Pathway P1

## A. Overview

- Target: glutamic acid / glutamate.
- Pathway: hydrogen-driven construction of alpha-ketoglutarate from oxaloacetate and glyoxylate (oxaloacetate partly decarboxylates to pyruvate under the reaction conditions), followed by Ni-catalyzed reductive amination to glutamate.
- Expected outcome: a mild aqueous H2/Ni route that is mechanistically compatible with the cited literature; the strongest support is for the ketoacid-to-glutamate transformation under defined conditions, but the task notes that complete selective glutamate accumulation remains unresolved.
- Yield statement: Kaur et al. (2024) provide the key experimental reference for a 30 mM ketoacid benchmark under 5 bar H2, pH 8, 22 °C, and 72 h. The workspace does not claim a complete isolated glutamate yield for the combined pyruvate/glyoxylate network.

## B. Protocol

### Step 1 — hydrogen-driven C5 ketoacid construction from oxaloacetate and glyoxylate
- Reagents and materials: oxaloacetic acid (CAS 328-42-7), glyoxylic acid (CAS 298-12-4), sodium bicarbonate, H2 gas, Ni/SiO2–Al2O3 catalyst (10 mol% Ni), deoxygenated water.
- Exact quantities: 60 mM oxaloacetate, 120 mM glyoxylate, 10 equiv bicarbonate, 10 mol% Ni, 5 bar H2, pH 8, 22 °C, 72 h (Kaur et al. 2024, Fig. 4). The earlier task values (30 mM pyruvate + 30 mM glyoxylate) did not match the cited experiment and have been replaced.
- Conditions: anoxic, mild aqueous conditions, pressurized H2, with stirring and no additional reductant.
- Equipment: pressurized stainless-steel or glass-lined reactor with H2 headspace and pressure control.
- Procedure:
  1. Charge deoxygenated water under inert atmosphere.
  2. Add oxaloacetate and glyoxylate to the specified concentrations.
  3. Add Ni on silica-alumina catalyst and charge H2 to 5 bar.
  4. Maintain pH 8 and 22 °C for 72 h.
  5. Sample and quantify alpha-ketoglutarate formation.
- Workup: carry the crude ketoacid mixture forward to reductive amination without isolation if the next step is run immediately.
- Analytical characterization: HPLC/LC-MS for alpha-ketoglutarate; monitor pyruvate and glyoxylate depletion and hydroxyacid byproducts.
- Expected yield/conversion: without ammonia, Kaur et al. (2024) report nine oxaloacetate-derived products (including alpha-ketoglutarate) in ~62% combined yield with Ni; with ammonium bicarbonate present, products of interest fall to ~37%. Carbon flux into alpha-ketoglutarate specifically remains unresolved.
- Safety: H2 is flammable and pressurized; pyruvate and glyoxylate are reactive carbonyl species; use pressure vessel and inert atmosphere.
- Citations: Kaur et al., 2024, Chem; Mayer and Moran, 2022, Angewandte Chemie International Edition. Benchmark values are treated as literature-derived operating conditions.

### Step 2 — Ni-catalyzed hydrogen reductive amination to glutamate
- Reagents and materials: alpha-ketoglutarate intermediate, ammonia or ammonium bicarbonate, H2 gas, Ni catalyst, deoxygenated water.
- Exact quantities: 30 mM alpha-ketoglutarate, 6–150 mM ammonium source as reported in the cited substrate panel, 5 bar H2, pH 8.0, 22 °C, 72 h.
- Conditions: anoxic, mild aqueous, pressurized H2, mild agitation.
- Equipment: high-pressure reactor with H2 and pH monitoring.
- Procedure:
  1. Charge alpha-ketoglutarate to the reactor under anoxic conditions.
  2. Add ammonium source to maintain pH 8.
  3. Add Ni catalyst and charge H2 to 5 bar.
  4. Maintain 22 °C for 72 h.
  5. Sample for glutamate and competing hydroxyacid.
- Workup: either isolate glutamate by ion exchange or directly quantify it by HPLC/LC-MS.
- Analytical characterization: HPLC/LC-MS or amino-acid analysis for glutamate; compare to authentic standard; monitor hydroxyacid side products.
- Expected yield/conversion: direct support exists for the transformation, but the task text states that selectivity and complete route yield remain conditional. The broader network is considered the most supported integrated route, not a fully closed geochemical synthesis.
- Safety: H2 and pressurized equipment require strict controls; ammonia is corrosive and hazardous.
- Citations: Kaur et al., 2024, Chem; Mayer and Moran, 2022, Angewandte Chemie.

## C. Consolidated materials and equipment list
- Reagents: oxaloacetic acid, glyoxylic acid, sodium bicarbonate, NH3/NH4+ source, Ni catalyst, H2 gas, water.
- Equipment: high-pressure glass or stainless-steel reactor, H2 manifold, pH meter, LC-MS/HPLC, inert-gas line.

## D. Controls
- Blank: no-H2 control and no-Ni control.
- Competition check: quantify hydroxyacid formation as a byproduct.
- Authentic standard: glutamic acid and alpha-ketoglutarate standards.
- Optional isotopic control: 15N-ammonia to confirm amination incorporation.

## E. Gaps and uncertainties
- The critical unresolved issue is not atom balance—it is selective glutamate accumulation in the integrated network, especially because hydroxyacid formation competes with amination.
- The workspace explicitly notes that initial glyoxylate/pyruvate supply and carbon closure remain unproven for the full route.
- The exact catalyst support details and full quantitative carbon budget remain dependent on the literature summary rather than a full primary-source recipe.

---
Source network basis in workspace: Glutamate task file and the cited Kaur et al. and Mayer/Moran references.

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/glutamate_sources.md](../knowledge/molecule_bibliographies/glutamate_sources.md) lists the **67** records (OpenAlex + Europe PMC) whose title or abstract mentions glutamate/glutamic acid together with an origin-of-life term. That is fewer than 100.
- Kaur et al. 2024, *Chem* 10:1528–1540, https://doi.org/10.1016/j.chempr.2024.02.001 — **checked against open-access full text**.
  - Step 2 is confirmed: 30 mM alpha-ketoacid, $\text{NH}_4\text{HCO}_3$ (5 equiv), 5 bar $\text{H}_2$, pH 8, 22 °C, 72 h, over Ni/SiO2–Al2O3 (10 mol%), Pd/C (1 mol%) or powdered Aletai iron meteorite. Ni and meteorite give roughly equal amino-acid/hydroxy-acid ratios; Pd gives >5:1 in almost all cases. The glutamate-specific yield is in Fig. 2 (image) and was not extracted.
  - Step 1 was **corrected**: the reductive-aldol network starts from oxaloacetate + glyoxylate, not pyruvate + glyoxylate.
  - In the one-pot network with ammonia, glutamate was reported only with Ni, and the Fig. 3 caption notes it was not always detectable. This supports the caution in Section E.
- Mayer & Moran 2022, *Angew. Chem. Int. Ed.* 61:e202212237, https://doi.org/10.1002/anie.202212237 — confirmed to exist ("Quantifying Reductive Amination in Nonenzymatic Amino Acid Synthesis"); its content was not checked against specific protocol values.
