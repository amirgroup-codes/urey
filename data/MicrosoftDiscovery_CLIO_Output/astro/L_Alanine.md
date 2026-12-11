# Experimental Protocol Drafting Task: L-Alanine — Pathway P1

## A. Overview

- Target: L-alanine.
- Pathway: local or episodic reduced-atmosphere discharge produces HCN and acetaldehyde; Strecker chemistry gives both alaninonitrile enantiomers; hydrolysis of the S-alaninonitrile component yields L-alanine.
- Expected outcome: a mixed product pool containing L-alanine and D-alanine, with no intrinsic chiral enrichment beyond the specified precursor component.
- Yield statement: the workspace identifies the route as the strongest supported pathway, but it specifically warns that the atmospheric gas composition and capture conditions are not globally persistent and remain an environmental uncertainty.

## B. Protocol

### Step 1 — local atmospheric discharge to HCN and carbonyl compounds
- Reagents and materials: CH4, NH3, H2, water vapor, electrical discharge apparatus, gas-handling and condensation train.
- Exact quantities: local CH4/NH3/H2/water-vapor mixtures with repeated discharge and aqueous condensation; exact ratios are not fixed in the workspace beyond the conceptual atmospheric scenario.
- Conditions: 300–340 K bulk gas and receiving water; discharge channels are much hotter; 1 atm gas phase; repeated gas-liquid circulation over days.
- Equipment: spark-discharge reactor, condensing trap, receiving water column.
- Procedure:
  1. Charge a reduced gas mixture into the discharge vessel.
  2. Pulse the discharge while recirculating gas through an aqueous condensate reservoir.
  3. Capture the condensate and analyze for HCN, acetaldehyde and formaldehyde.
- Workup: carry the condensate directly into the Strecker stage; isolate only if necessary.
- Analytical characterization: HCN assay, aldehyde analysis by GC-MS or derivatization, mass balance for CH4/NH3 conversion.
- Expected yield/conversion: qualitative atmospheric production; the task states the chemistry is robust but the local gas mixture is contested.
- Safety: highly toxic HCN, flammable CH4/H2, electrical hazards; perform in a dedicated facility with gas detection.
- Citations: Miller (1955, 1957) and Johnson et al. (2008) for discharge chemistry. Trail et al. (2011) is a **constraint, not support**: zircon cerium data indicate Hadean magmas were about as oxidized as today's, so outgassing would not have produced a reducing atmosphere. That is why this step is limited to local or episodic reduced-gas sources, such as the volcanic-lightning setting proposed by Johnson et al. (2008).

### Step 2 — acetaldehyde Strecker reaction to alaninonitrile enantiomers
- Reagents and materials: acetaldehyde, NH3, HCN, water, reaction vessel.
- Exact quantities: stoichiometric working ratio approximately 2 acetaldehyde : 2 NH3 : 2 HCN -> S-alaninonitrile + R-alaninonitrile + 2 H2O; working aqueous pH 8.5–10.0.
- Conditions: 300–330 K, 1 atm, mild stirring, dark or indirect light, aqueous solution.
- Equipment: sealed reactor or mixing vessel; pH probe.
- Procedure:
  1. Dissolve or generate acetaldehyde in water.
  2. Add NH3 to maintain pH 8.5–10.0.
  3. Add cyanide or HCN under controlled conditions.
  4. Allow Strecker addition to proceed and monitor the mixture.
- Workup: carry the crude alaninonitrile pool directly to hydrolysis without separating enantiomeric components.
- Analytical characterization: GC-MS/LC-MS for nitrile detection; chiral analysis if enantiomeric separation is possible.
- Expected yield/conversion: strong mechanistic support, but the task emphasizes the product pool is unresolved rather than isolated as pure L-alanine.
- Safety: HCN and acetaldehyde are hazardous; NH3 is corrosive; manage vapor control and emergency procedures.
- Citations: Miller (1957); the task explicitly says the chosen pH/temperature window is a plausible integration scenario rather than a single reported optimum.

### Step 3 — hydrolysis of S-alaninonitrile to L-alanine
- Reagents and materials: S-alaninonitrile, water, acid source (H+), hydronium reservoir.
- Exact quantities: high relative water excess; pH ~1–2; warm acidic compartment; residence time from several hours to days as a working screen.
- Conditions: 350–370 K, 1 atm, aqueous acidic conditions.
- Equipment: PTFE-lined or glass hydrothermal vessel with acid-resistant surfaces.
- Procedure:
  1. Transfer the S-alaninonitrile-containing fraction into an acidic aqueous compartment.
  2. Maintain pH 1–2 and temperature 350–370 K.
  3. Monitor conversion to L-alanine while tracking the D-alanine branch from the R-enantiomer.
- Workup: cool and analyze; if needed, use amino-acid derivatization for HPLC.
- Analytical characterization: amino-acid analysis, chiral HPLC, LC-MS, and NMR as needed; compare to authentic standards for L-alanine and D-alanine.
- Expected yield/conversion: chemically reasonable, but the task explicitly states that the product pool resolves to a mixture and that the process depends on hydrolysis conditions.
- Safety: acid solutions at elevated temperature and cyanide residues require strict control.
- Citations: Miller (1957), Johnson et al. (2008); hydrolysis values remain operational rather than final optimized numbers.

## C. Consolidated materials and equipment list
- Reagents: CH4, NH3, H2, HCN, acetaldehyde, water, acid source.
- Equipment: electrical discharge reactor, gas-handling train, condensation trap, sealed reaction vessel, PTFE-lined hydrothermal vessel, HPLC/GC-MS/chiral analysis equipment.

## D. Controls
- Blank: discharge without ammonia or without CH4 to verify atmospheric dependencies.
- No-acid control for hydrolysis.
- Authentic standards: L-alanine and D-alanine.
- Optional isotope controls: 15N-ammonia or 13C-acetaldehyde to track incorporation into the alanine skeleton.

## E. Gaps and uncertainties
- The task explicitly notes that a local or episodic reducing atmosphere is a plausible source, but not necessarily a persistent global condition.
- The hydrolysis step is implied by general Strecker chemistry, not independently optimized for actual environmental mixtures.
- No direct isolated L-alanine yield from a full atmospheric-wet chemistry sequence is claimed in the source network.

---
Source network basis in workspace: L-Alanine task file, Miller (1955, 1957), Johnson et al. (2008), and Trail et al. (2011).

## F. Source review (checked 2026-10-21)

- Literature search: [../knowledge/molecule_bibliographies/alanine_sources.md](../knowledge/molecule_bibliographies/alanine_sources.md) lists 100 of the **237** records (OpenAlex + Europe PMC) whose title or abstract mentions alanine together with an origin-of-life term.
- Miller 1955, *J. Am. Chem. Soc.* 77:2351–2361, https://doi.org/10.1021/ja01614a001 — confirmed to exist (Crossref).
- Miller 1957, *Biochim. Biophys. Acta* 23:480–489, https://doi.org/10.1016/0006-3002(57)90366-9 ("The mechanism of synthesis of amino acids by electric discharges") — confirmed to exist. There is also a 1957 *Ann. N.Y. Acad. Sci.* paper (69:260–275); the task notes do not say which one is meant. No abstracts are indexed, so specific values were not checked.
- Johnson et al. 2008, *Science* 322:404, https://doi.org/10.1126/science.1161527 — confirmed at abstract level: the volcanic spark-discharge apparatus produced a wider variety of amino acids, and reduced gases from eruptions with lightning could have accumulated products locally. This supports the "local/episodic" framing.
- Trail, Watson & Tailby 2011, *Nature* 480:79–82, https://doi.org/10.1038/nature10655 — **confirmed, but it argues against a reducing atmosphere**. The earlier text cited it as general support; it is now cited as a constraint in Step 1 and removed from Step 3.
