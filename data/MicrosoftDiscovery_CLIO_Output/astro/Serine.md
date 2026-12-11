# Experimental Protocol Drafting Task: Serine, without stereochemical selection — Pathway P1

## A. Overview

- Target: serine without stereochemical selection.
- Pathway: formaldehyde and HCN generate glycolonitrile; thiophosphate photochemistry and HCN capture give the serine aminonitrile; hydrolysis then yields serine.
- Expected outcome: a plausible route that is well supported at the aminonitrile stage, but the workspace explicitly notes that the reported approximately 16% yield is for aminonitrile formation, not for free-serine isolation.
- Yield statement: the literature support is strongest at the serine aminonitrile stage, while the final free-serine yield remains a conditional hydrolysis step.

## B. Protocol

### Step 1 — formation of glycolonitrile from formaldehyde and HCN
- Reagents and materials: formaldehyde (CAS 50-00-0), HCN or cyanide source, water, mild basic solution.
- Exact quantities: working formaldehyde plus cyanide under a pH-controlled aqueous system; exact values are not provided in the task beyond the high-level route description.
- Conditions: mild aqueous conditions, 20–40 °C, 1 atm, controlled pH.
- Equipment: sealed glass reactor or flow setup.
- Procedure:
  1. Charge formaldehyde and HCN in water.
  2. Keep the solution at the target pH and temperature.
  3. Monitor formation of glycolonitrile and unreacted HCN.
- Workup: transfer the glycolonitrile-containing stream to the thiophosphate stage without long delay.
- Analytical characterization: HPLC/LC-MS or GC-MS; monitor glycolonitrile and formaldehyde consumption.
- Safety: formaldehyde is hazardous; HCN is extremely toxic.
- Citations: the task notes the route is supported by the thiophosphate/HCN serine-aminonitrile module and a supplied HCN reservoir, but exact amounts are not fully itemized in the workspace.

### Step 2 — thiophosphate photoreduction and HCN capture to serine aminonitrile
- Reagents and materials: glycolonitrile, HCN, thiophosphate source (inorganic thiophosphate), water, UV source.
- Exact quantities: 20 mM glycolonitrile, 20 mM HCN, thiophosphate ($\text{PSO}_3^{3-}$) as reductant; 1 h irradiation at 254 nm (low-pressure Hg lamps; reactor ~40 °C). No ammonia is added: the nitrogen comes from HCN (Ritson & Sutherland 2023).
- Conditions: aqueous photochemistry with controlled thiophosphate, 1 atm, mild-to-moderate temperature; UV source used in the experimental literature for photochemical activation.
- Equipment: quartz photoreactor with UV lamp and gas-tight vessel.
- Procedure:
  1. Combine glycolonitrile, cyanide reservoir and thiophosphate in water.
  2. Irradiate under controlled UV conditions.
  3. Monitor serine aminonitrile formation and phosphate/sulfur byproducts.
- Workup: carry the aminonitrile product directly to hydrolysis.
- Analytical characterization: LC-MS/HPLC and NMR; compare aminonitrile retention time against authentic reference where available.
- Expected yield/conversion: ~16% serine nitrile (crude ¹H NMR) after 1 h, alongside glycolaldehyde (~4%), its cyanohydrin (~24%) and lactonitrile (~3%). This is the aminonitrile, not free serine.
- Safety: HCN, thiophosphate, UV exposure, and sealed systems require strict handling controls.
- Citations: Ritson & Sutherland 2023, *Nat. Chem.* 15:1470–1477.

### Step 3 — hydrolysis of serine aminonitrile to serine
- Reagents and materials: serine aminonitrile, water, acid source, mild hydrolysis conditions.
- Exact quantities: use a separate hydrolysis stage following aminonitrile synthesis; the workspace does not provide a fully optimized acid strength and duration.
- Conditions: mild to moderate acid, aqueous, 20–80 °C depending on the chosen hydrolysis screen, hours to days.
- Equipment: acid-resistant reaction vessel with pH control.
- Procedure:
  1. Transfer serine aminonitrile to the acidic hydrolysis reaction.
  2. Retain the product under controlled pH and monitor nitrile depletion.
  3. Quench and quantify serine formation.
- Workup: isolate serine by HPLC or amino-acid analysis if necessary.
- Analytical characterization: LC-MS/HPLC for serine and residual aminonitrile; compare against standard.
- Expected yield/conversion: the task explicitly notes that the reported 16% pertains to aminonitrile rather than free serine, so free-serine production is not yet treated as a validated isolated yield.
- Safety: acid plus cyanide residues demand containment and neutralization planning.
- Citations: serine task network; remaining conditions are treated as screening values or [EXTRAPOLATED].

## C. Consolidated materials and equipment list
- Reagents: formaldehyde, HCN or cyanide, glycolonitrile, thiophosphate source, water, acid.
- Equipment: quartz photoreactor, sealed reaction vessels, HPLC/LC-MS, NMR.

## D. Controls
- No-UV control.
- No-thiophosphate control.
- Authentic serine standard.
- Optional 13C or 15N labelling for mechanistic confirmation.

## E. Gaps and uncertainties
- The strongest measured yield in the task is for the aminonitrile intermediate, not free serine.
- Hydrolysis conditions remain an explicit open issue in the route notes.
- The narrative requires distinguishing the route’s mechanistic plausibility from a fully demonstrated free-serine isolation.

---
Source network basis in workspace: Serine task file and its cited thiophosphate/HCN route notes.

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/serine_sources.md](../knowledge/molecule_bibliographies/serine_sources.md) lists the **85** records (OpenAlex + Europe PMC) whose title or abstract mentions serine together with an origin-of-life term. That is fewer than 100.
- Ritson & Sutherland 2023, *Nat. Chem.* 15:1470–1477, https://doi.org/10.1038/s41557-023-01251-9 — **checked against open-access full text**. Confirmed: thiophosphate photoreduction of glycolonitrile (20 mM) with HCN (20 mM) gives serine nitrile in ~16% after 1 h, with HCN as the only nitrogen source. Step 2 now uses these conditions. The paper does not report hydrolysis to free serine, so Step 3 remains unvalidated.
