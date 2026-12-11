# Experimental Protocol Drafting Task: Threonine — Pathway P4

## A. Overview

- Target: threonine and allothreonine.
- Pathway: HCN oligomerization to aminomalononitrile, C-C addition to acetaldehyde, hydrolysis and decarboxylation to threonine/allothreonine.
- Expected outcome: a route with a plausible chemistry connection, strongest in the mechanistic literature around aminomalononitrile and acetaldehyde, but the workspace highlights unresolved points around trimer accumulation and acid hydrolysis timing.
- Yield statement: the task cites the Thanassi reaction as the primary experimental support, but it does not present a fully quantified isolated yield for the natural environmental version of the sequence.

## B. Protocol

### Step 1 — HCN oligomerization to aminomalononitrile
- Reagents and materials: HCN or cyanide source, water, mildly alkaline medium.
- Exact quantities: HCN concentration is treated as a concentrated cyanide source; the task specifically notes that concentration is not assumed to be an ambient ocean condition.
- Conditions: concentrated HCN/cyanide in mildly alkaline water, pH ~8–10, 300–330 K, 1 atm.
- Equipment: sealed glass vessel or pressure-compatible reactor.
- Procedure:
  1. Prepare a concentrated cyanide solution under mildly alkaline conditions.
  2. Hold under controlled concentration to favor trimer formation.
  3. Monitor aminomalononitrile formation and competing oligomers.
- Workup: carry the crude aminomalononitrile solution to the acetaldehyde step without isolating all side products.
- Analytical characterization: LC-MS/HPLC to identify aminomalononitrile and competing HCN oligomers.
- Expected yield/conversion: not fully quantified in the workspace; the route is accepted as plausible but not directly environmentalized.
- Safety: HCN and cyanide are severely hazardous; work only with strict controls and cyanide emergency plans.
- Citations: Lowe et al. (1963), Toner and Catling (2019), Thanassi (1975). Storage and concentration remain a major environmental uncertainty in the task.

### Step 2 — aminomalononitrile C-C addition to acetaldehyde
- Reagents and materials: aminomalononitrile, acetaldehyde, water.
- Exact quantities: approximately 1:1 stoichiometric relation, near-neutral aqueous conditions; concentrations moderate and chosen to limit competing HCN oligomerization.
- Conditions: 300–320 K, 1 atm, near-neutral or mildly buffered pH, mild stirring.
- Equipment: sealed reaction vessel.
- Procedure:
  1. Charge aminomalononitrile and acetaldehyde in water.
  2. Maintain near-neutral aqueous conditions.
  3. Monitor the C-C addition adduct.
- Workup: proceed directly to hydrolysis without isolating every intermediate.
- Analytical characterization: LC-MS/HPLC and NMR; confirm the adduct and distinguish it from starting materials.
- Expected yield/conversion: supported by Thanassi (1975), who identified and quantified threonine and allo-threonine after acid hydrolysis of aminomalononitrile–aldehyde adducts formed under mild temperature and pH; the task notes it is a mechanistic adduct rather than an independently isolated product under a full environmental scenario.
- Safety: acetaldehyde is flammable and irritant; cyanide-bearing solutions require strict containment.
- Citations: Thanassi (1975); Kuroda (2023); Kuroda & Kobayashi (2024).

### Step 3 — hydrolysis and decarboxylation to threonine/allothreonine
- Reagents and materials: aminomalononitrile-acetaldehyde adduct, water, acid source.
- Exact quantities: acid strength and residence time are the critical unresolved variables; the task identifies the hydrolysis interval and acid strength as requiring explicit definition.
- Conditions: pH ~1–3, 330–370 K, 1 atm, staged hydrolysis/decarboxylation.
- Equipment: acid-resistant reactor with pH monitoring.
- Procedure:
  1. Move the adduct to a hydrolysis stage at controlled acid concentration.
  2. Track nitrile hydrolysis and loss of CO2.
  3. Quantify threonine and allothreonine and compare each to the authentic standard.
- Workup: isolate or quantify threonine/allothreonine in the final product pool.
- Analytical characterization: HPLC/LC-MS and chiral analysis; quantify threonine and allothreonine stereoisomers.
- Expected yield/conversion: supported at the reaction-connectivity level, but exact hydrolysis kinetics and final isolated yield remain unresolved unless further data are added.
- Safety: heated acid plus cyanide-containing intermediates require strict controls.
- Citations: Thanassi (1975), Toner and Catling (2019). Acid timing and concentration are explicitly flagged as unresolved in the task.

## C. Consolidated materials and equipment list
- Reagents: HCN/cyanide, ammonia if used, acetaldehyde, acid, water.
- Equipment: closed cyanide-safe reactor, acid-resistant hydrolysis vessel, HPLC/LC-MS, chiral analysis.

## D. Controls
- No-cyanide control.
- No-acid control for hydrolysis.
- Authentic standards: threonine and allothreonine.
- Optional isotope labeling with 15N or 13C if needed for mechanistic tracing.

## E. Gaps and uncertainties
- The workspace flags aminomalononitrile accumulation and acid hydrolysis conditions as unresolved steps.
- The route is chemically coherent but not fully quantified as a natural environmental process.
- The final product mixture requires chromatographic separation and stereochemical analysis to distinguish threonine from allothreonine.

---
Source network basis in workspace: Threonine task file and Thanassi, Lowe, Toner and Catling, and Kuroda references.

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/threonine_sources.md](../knowledge/molecule_bibliographies/threonine_sources.md) lists the **24** records (OpenAlex + Europe PMC) whose title or abstract mentions threonine together with an origin-of-life term. That is far fewer than 100, and few of them address threonine synthesis.
- Thanassi 1975, *J. Mol. Evol.* 7:65–73, https://doi.org/10.1007/bf01732180 — **confirmed at abstract level**: aminomalononitrile reacts with aldehydes under mild conditions, and acid hydrolysis yields threonine and allo-threonine (among other amino acids). This is the core support for Steps 2–3.
- Lowe, Rees & Markham 1963, *Nature* 199:219–222, https://doi.org/10.1038/199219a0 — confirmed to exist (amino acids from ammonium cyanide); no abstract is indexed.
- Toner & Catling 2019, *Geochim. Cosmochim. Acta* 260:124–132, https://doi.org/10.1016/j.gca.2019.06.031 — confirmed (concentrated cyanide in alkaline lakes).
- **Corrected:** "Kuroda et al. (2020)" could not be found in Europe PMC or Crossref. The matching work by this author is Kuroda 2023, *Nat. Prod. Commun.* 18, https://doi.org/10.1177/1934578x231175261 ("A Plausible Entry to 20 Proteinogenic Amino Acids via Aminomalononitrile Derivatives"), with a follow-up by Kuroda & Kobayashi 2024, *Molecules* 29:4403, https://doi.org/10.3390/molecules29184403. According to its abstract, the 2024 paper proposes synthesis scenarios rather than reporting new threonine yields; the content of the 2023 paper was not checked. Step 3 no longer cites Kuroda.
