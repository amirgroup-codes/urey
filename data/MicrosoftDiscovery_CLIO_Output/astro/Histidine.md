# Experimental Protocol Drafting Task: Histidine — Pathway P1

## A. Overview

- Target: histidine.
- Pathway: D-erythrose and formamidine produce imidazole-4-acetaldehyde; the Strecker sequence with NH3 and HCN gives histidine aminonitrile; hydrolysis then yields histidine.
- Expected outcome: a plausible route from supplied precursor chemistry, with strongest support in the provided literature for the overall histidine-forming step from imidazole-4-acetaldehyde under controlled conditions.
- Yield statement: the task cites Shen et al. (1990) as supporting a 3.5% histidine yield relative to erythrose. That yield is for the overall route, not a fully environmental product-isolation calculation.

## B. Protocol

### Step 1 — formation of imidazole-4-acetaldehyde from D-erythrose and formamidine
- Reagents and materials: D-erythrose, formamidine or equivalent amidine source, water, mild heating or condenser.
- Exact quantities: the pathway notes the route as externally supplied precursor chemistry; the specific concentration and loading are not finalized in the workspace, so values are treated as a working screen rather than a direct literature recipe.
- Conditions: aqueous or buffered reaction, mild heating, pH-controlled conditions consistent with the cited Shen work.
- Equipment: reflux or sealed glass vessel with temperature control.
- Procedure:
  1. Dissolve D-erythrose in water.
  2. Add formamidine under controlled pH.
  3. Heat gently to promote cyclocondensation and aldehyde formation.
  4. Monitor formation of imidazole-4-acetaldehyde by HPLC/LC-MS.
- Workup: carry the aldehyde-containing reaction to subsequent Strecker chemistry without extensive purification if direct conversion is used.
- Analytical characterization: LC-MS, HPLC, NMR; compare imidazole-4-acetaldehyde retention time and mass signal against authentic materials.
- Expected yield/conversion: Shen et al. (1987) report a maximum of 1.6% imidazole-4-acetaldehyde based on erythrose from erythrose + formamidine; not a full environmental recipe.
- Safety: formamidine is hazardous; D-erythrose can undergo side reactions; work in a ventilated hood.
- Citations: Shen et al. (1987, 1990) as cited in the task; exact values remain [EXTRAPOLATED] where the workspace does not provide a numerical recipe.

### Step 2 — Strecker capture to histidine aminonitrile
- Reagents and materials: imidazole-4-acetaldehyde, NH3/NH4+, HCN or cyanide source, water.
- Exact quantities: 1:1:1 stoichiometric relation of aldehyde:NH3:HCN as a working approximation; exact concentration not fixed in the workspace and treated as a literature-informed screen.
- Conditions: aqueous solution at moderate pH near neutral to mildly basic, 20–35 °C, dark or low-light conditions, 1–24 h.
- Equipment: sealed glass or PTFE-lined reaction vessel.
- Procedure:
  1. Charge imidazole-4-acetaldehyde solution.
  2. Add ammonia and cyanide under controlled pH.
  3. Allow Strecker addition to proceed with gentle stirring.
  4. Monitor histidine aminonitrile formation and residual aldehyde.
- Workup: direct carry-forward to hydrolysis or isolate aminonitrile if separation is required.
- Analytical characterization: LC-MS, HPLC, NMR; distinguish aminonitrile from aldehyde and downstream hydrolysis products.
- Expected yield/conversion: mechanistically supported and literature-backed, but not an isolated end-to-end environmental protocol.
- Safety: HCN and ammonia are highly hazardous; cyanide protocols require strict containment and emergency response.
- Citations: Shen et al. (1987, 1990). Exact conditions are treated as [EXTRAPOLATED] except where the task specified the benchmark yield.

### Step 3 — hydrolysis of histidine aminonitrile to histidine
- Reagents and materials: histidine aminonitrile, water, hydronium/acidic medium.
- Exact quantities: staged acidic hydrolysis at mild temperature; the workspace explicitly notes that exact mild acidic conditions are not established in the source network.
- Conditions: presumably 20–80 °C and pH 1–3 depending on the acid source; avoid high-temperature hydrothermal destruction that can decompose histidine.
- Equipment: reaction vessel with pH monitoring and temperature control.
- Procedure:
  1. Transfer aminonitrile to acidic aqueous solution.
  2. Monitor nitrile consumption and histidine formation over time.
  3. Quench and cool after conversion reaches the target range.
- Workup: analyze via HPLC/LC-MS or amino-acid analysis; use authentic histidine standard if available.
- Analytical characterization: HPLC/LC-MS for histidine; monitor decomposition and side products.
- Expected yield/conversion: the cited overall yield is 3.5% relative to erythrose, but the workspace warns that the exact hydrolysis conditions are not independent from the precursor route.
- Safety: acid plus hydrogen-cyanide residue and heated solutions require control.
- Citations: Shen et al., 1987/1990; Ito et al., 2006, Organic Geochemistry. The thermal stability constraint is directly noted in the task file.

## C. Consolidated materials and equipment list
- Reagents: D-erythrose, formamidine, NH3/NH4+, cyanide or HCN, acidic hydrolysis medium, water.
- Equipment: sealed glass vessel, pH meter, LC-MS/HPLC, NMR, heating block or reactor.

## D. Controls
- No-cyanide control.
- No-acid control for hydrolysis.
- Authentic histidine standard.
- Optional 15N or 13C labelled precursors.

## E. Gaps and uncertainties
- The workspace explicitly says the precursor route is supported but the proposed hydrolysis conditions are not independently validated.
- Histidine yield is reported for the overall synthesis and not for an isolated environmental process.
- The task retains the external precursor availability caveat and warns against assuming a natural implementation without explicit kinetic data.

---
Source network basis in workspace: Histidine task file and Shen et al. plus Ito et al. references.

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/histidine_sources.md](../knowledge/molecule_bibliographies/histidine_sources.md) lists the **63** records (OpenAlex + Europe PMC) whose title or abstract mentions histidine together with an origin-of-life term. That is fewer than 100.
- Shen, Yang, Miller & Oró 1990, *J. Mol. Evol.* 31:167–174, https://doi.org/10.1007/bf02109492 — **confirmed at abstract level**: erythrose + formamidine, then Strecker synthesis by adding HCN and ammonia without isolating the aldehyde; histidine identified by LC-MS/MS; yield **3.5%** (His/erythrose). This matches Sections A and B.
- Shen et al. 1987, *Orig. Life Evol. Biosph.* 17:295–305, https://doi.org/10.1007/bf02386469 — confirmed; maximum 1.6% imidazole-4-acetaldehyde from erythrose (added to Step 1).
- Ito, Gupta, Masuda & Kawahata 2006, *Org. Geochem.* 37:177–188, https://doi.org/10.1016/j.orggeochem.2005.09.004 ("Thermal stability of amino acids in seafloor sediment in aqueous solution at high temperature") — confirmed to exist. Its histidine-specific thermal-stability data were **not** checked.
