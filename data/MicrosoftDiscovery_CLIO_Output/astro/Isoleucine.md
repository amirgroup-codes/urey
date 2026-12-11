# Experimental Protocol Drafting Task: Isoleucine — Pathway P7

## A. Overview

- Target: isoleucine (stereochemistry unresolved).
- Pathway: one step. Supplied α-keto-β-methylvaleric acid undergoes $\text{H}_2$-driven reductive amination over powdered Aletai iron meteorite:
  $$\text{C}_6\text{H}_{10}\text{O}_3 + \text{NH}_3 + \text{H}_2 \rightarrow \text{C}_6\text{H}_{13}\text{NO}_2 + \text{H}_2\text{O}$$
- Expected outcome: a mixture of isoleucine and the competing hydroxy acid (2-hydroxy-3-methylvaleric acid). For Ni and meteorite catalysts, Kaur et al. (2024) report **6–84% combined amino-acid + hydroxy-acid yield across substrates, in a roughly equal amino/hydroxy ratio**. The isoleucine-specific value is in their Fig. 2 (image) and was not extracted.
- The meteorite acts catalytically: with meteorite catalysts, no products formed without $\text{H}_2$ (shown in the alanine screen).

## B. Protocol

### Step 1 — $\text{H}_2$-driven reductive amination on powdered Aletai meteorite
- Reagents and materials: α-keto-β-methylvaleric acid (sodium salt); $\text{NH}_4\text{HCO}_3$ (CAS 1066-33-7); $\text{H}_2$ (≥99.999%); Aletai iron meteorite ground to a micro-powder and characterised by EDX. Reported composition of the 3 mg powder: **Ni 18 mol%, Co 0.01 mol%, Ir and Rh at ppb levels, balance Fe**.
- Exact quantities: **30 mM ketoacid**, **$\text{NH}_4\text{HCO}_3$ 5 equiv (150 mM)**, **3 mg meteorite powder (576 ppm Ni relative to substrate)**. Reaction volume: **1 mL** **[EXTRAPOLATED]** from the 1 mL used in the same paper's pyruvate screen (the substrate-panel volume was not extracted).
- Conditions: **5 bar $\text{H}_2$, pH 8, 22 °C, 72 h**, aqueous.
- Equipment: pressure reactor or autoclave insert rated for 5 bar $\text{H}_2$, with stirring.
- Procedure:
  1. Weigh meteorite powder into the reactor insert.
  2. Add the ketoacid and $\text{NH}_4\text{HCO}_3$ solution; check pH ≈ 8.
  3. Seal, purge with $\text{H}_2$, pressurise to 5 bar.
  4. Stir at 22 °C for 72 h; vent and filter off the solid.
- Analytical characterisation: quantitative $^1$H NMR with dimethyl sulfone as internal standard (the method used in the source). Use chiral/diastereomer-resolving LC-MS against authentic L-isoleucine, D-isoleucine and L/D-alloisoleucine, because reducing a ketoacid that already has a β-stereocentre gives isoleucine and alloisoleucine diastereomers.
- Expected yield: see Section A; isoleucine-specific value **not confirmed**.
- Safety: pressurised $\text{H}_2$ (flammable); fine metal powder.
- Citation: Kaur et al. 2024, https://doi.org/10.1016/j.chempr.2024.02.001.

## C. Consolidated materials and equipment list
- Reagents: α-keto-β-methylvaleric acid, $\text{NH}_4\text{HCO}_3$, $\text{H}_2$, Aletai meteorite powder; comparison catalysts Ni/$\text{SiO}_2$–$\text{Al}_2\text{O}_3$ (10 mol% Ni) and Pd/C (1 mol% Pd).
- Equipment: 5 bar $\text{H}_2$ reactor, EDX for catalyst composition, NMR, chiral LC-MS.

## D. Controls
- No $\text{H}_2$ (the source found no products without $\text{H}_2$ using meteorites).
- No catalyst (no reduction products in the source).
- Ni/$\text{SiO}_2$–$\text{Al}_2\text{O}_3$ and Pd/C side reactions (`rxn_007`, `rxn_008`) as benchmarks; Pd gives >5:1 amino/hydroxy selectivity in almost all cases.
- Quantify the hydroxy acid; authentic isoleucine/alloisoleucine standards; $^{15}\text{N}$-ammonium **[EXTRAPOLATED]**.

## E. Gaps and uncertainties
- The ketoacid is supplied; no prebiotic source is established in this pathway.
- Externally supplied, confined $\text{H}_2$ at 5 bar is required.
- Meteorite surface ageing, accessible surface area and the natural loading are untested.
- The isoleucine-specific yield and amino/hydroxy ratio were not read from the paper.

---
Source network basis: [../knowledge/task_prompts/Isoleucine.md](../knowledge/task_prompts/Isoleucine.md) (pathway P7, critic confidence 0.91).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/isoleucine_sources.md](../knowledge/molecule_bibliographies/isoleucine_sources.md) lists the **34** records (OpenAlex + Europe PMC) whose title or abstract mentions isoleucine together with an origin-of-life term. That is fewer than 100.
- Kaur et al. 2024, *Chem* 10:1528–1540, https://doi.org/10.1016/j.chempr.2024.02.001 — **checked against open-access full text**. Confirmed: α-keto-β-methylvalerate is in the tested panel; 30 mM substrate, $\text{NH}_4\text{HCO}_3$ 5 equiv, 5 bar $\text{H}_2$, pH 8, 22 °C, 72 h; Aletai powder 3 mg (18 mol% Ni, 576 ppm); Ni/meteorite give a roughly equal amino/hydroxy ratio; no products without $\text{H}_2$ in the meteorite alanine screen. **Not confirmed:** the isoleucine-specific yield (Fig. 2 image).
