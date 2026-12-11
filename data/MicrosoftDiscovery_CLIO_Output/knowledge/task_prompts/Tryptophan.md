# Experimental Protocol Drafting Task: Tryptophan — Pathway P1

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Tryptophan** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P1
- **Name:** Simple-feedstock electrical-discharge endpoint
- **Description:** The only pathway here with supplied direct laboratory evidence of tryptophan detection from simple feed gases. Its reaction node is an observed overall endpoint, not a resolved elementary synthesis. Absolute yield and product-specific mechanistic closure remain unavailable.
- **Critic confidence for this pathway:** 0.81
- **Key intermediates:** —

Reaction sequence:

1. `rxn_001` **Observed discharge-to-tryptophan endpoint, mechanistically unresolved** [Surface]: methane (CH4) + ammonia (H3N) + hydrogen (H2) + water (H2O) → tryptophan (C11H12N2O2) + hydrogen (H2)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_001 | methane | methane | CH4 | starting | — | `InChI=1S/CH4/h1H4` |
| mol_002 | ammonia | ammonia | H3N | starting | — | `InChI=1S/H3N/h1H3` |
| mol_003 | hydrogen | dihydrogen | H2 | starting | — | `InChI=1S/H2/h1H` |
| mol_004 | water | water | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_023 | tryptophan | 2-amino-3-(1H-indol-3-yl)propanoic acid | C11H12N2O2 | target | — | `InChI=1S/C11H12N2O2/c12-9(11(14)15)5-7-6-13-10-4-2-1-3-8(7)10/h1-4,6,9,13H,5,12H2,(H,14,15)` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Observed discharge-to-tryptophan endpoint, mechanistically unresolved

- **Inputs:** methane (CH4), ammonia (H3N), hydrogen (H2), water (H2O)
- **Outputs:** tryptophan (C11H12N2O2), hydrogen (H2)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 353 K water reservoir; discharge-channel temperatures are much higher and are not bulk solution temperatures
- **Pressure:** Closed gas apparatus; exact operating pressure is not established by the supplied account
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Reported experiment: continuous electrical discharge for 3 or 7 days, with methane and ammonia replenished twice daily. An environmental analogue requires transient reducing gases, product collection, and opaque shielding of the receiving solution. Tungsten electrodes are apparatus, not an established selective catalyst.
- **Mechanism:** Unresolved multireaction discharge and aqueous network. The formal identity 11 CH4 + 2 NH3 + 2 H2O -> C11H12N2O2 + 21 H2 balances the trace target but is not a measured reaction equation. Hydrogen is also a supplied atmosphere component, explaining its presence on both sides. Numerous coproducts are outside this target-focused graph.
- **Reasoning / literature basis:** Jiang et al. (2014) detected tryptophan from CH4/NH3/H2/H2O discharge chemistry, but did not establish its precursor sequence, absolute yield, or a closed carbon balance. Their 4.3 mg figure concerned separately added commercial tryptophan, not discharge yield. Miller (1957) supports general aqueous Strecker chemistry, not a demonstrated Trp-specific mechanism. Atmospheric persistence remains conditional on replenishment and reducing episodes (Kasting, 1982; Hashimoto et al., 2007).
- **RDKit balance check:** balanceable; coefficients: 11 methane (CH4), 2 ammonia (H3N), 22 hydrogen (H2), 2 water (H2O), 1 tryptophan (C11H12N2O2)
  - element delta: {'C': -10, 'H': -3, 'N': -1, 'O': -1}
- **Critic score for this reaction:** 0.84

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.84
- Pathway coherence: 0.75
- Environmental progression: 0.73
- Target achievement: 0.9
- Overall confidence: 0.81

**Feedback:** Jiang et al. (2014) supports actual analytical detection of tryptophan from the listed discharge feedstocks. Appropriately, rxn_001 is presented as an empirical endpoint rather than a demonstrated elementary reaction. Its unresolved mechanism limits mechanistic closure, while absent absolute yield and selectivity measurements limit confidence in productive accumulation. Discharge energy and protected aqueous collection are plausible, but operating conditions and preservation efficiencies are not specified in the submitted network.

**Reactions flagged as problematic:** `rxn_001`

**Critic suggestions:**
- Attach the Jiang et al. citation directly to rxn_001 and specify the experimentally supported water temperature, discharge duration, gas replenishment and collection conditions.
- Retain the empirical-endpoint designation and prioritize isotope tracing, full-process blanks, calibrated tryptophan yields and formation-versus-destruction time courses.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Jiang et al. (2014)**
  - Context from our literature review: "The strongest direct laboratory evidence for formation from simple gases is the reducing-atmosphere spark-discharge experiment of **Jiang et al. (2014, *Scientific Reports*)**, which detected tryptophan among a broad suite of amino acids by sensitive LC–MS/MS. The strongest terrestrial geochemical evidence is the detection by **Ménez et al. (2018, *Nature*)** of tryptophan-associated signatures inside Fe-rich saponite in Atlantis Massif serpentinite, accompanied by a proposed clay-catalyzed indole–pyruvate route."
  - Context from our literature review: "**Jiang, Dziedzic, Spáčil, Zhao, Nilsson, Ilag and Córdova (2014, *Scientific Reports* 4, 6769)** repeated a Miller-type electrical-discharge experiment with a highly reducing mixture of **CH₄ + NH₃ + H₂ + H₂O**."
- **Hashimoto et al. (2007)**
  - Context from our literature review: "On the other hand, **Hashimoto, Abe and Sugita (2007, *Journal of Geophysical Research: Planets*)** calculated that late-accretion impact degassing could transiently produce a strongly reducing H₂- and/or CH₄-rich atmosphere."

## 7. Required output

Return a protocol document with the following structure.

**A. Overview:** the target, the pathway steps, the overall expected outcome, and the cited yield for each step.

**B. For each step, in order:**
1. Reagents and materials: chemical names, CAS numbers, purity or grade, and how any mineral or catalyst is prepared and characterised (phase, particle size, surface area).
2. Exact quantities: mass or volume, mmol, concentrations (M or mM), stoichiometric ratios, solvent volume, and pH with the buffer system.
3. Conditions: temperature, pressure, atmosphere (e.g. anoxic or N₂ glovebox, degassed water), time, and stirring. Where relevant, also the UV source, wavelength, photon flux or dose, and the wet–dry or freeze–thaw cycle parameters.
4. Equipment: the reactor or vessel type (quartz cuvette, sealed ampoule, hydrothermal autoclave, flow cell, etc.).
5. Procedure: numbered, unambiguous steps, including the order of addition and any quench.
6. Workup and isolation, or carry-forward into the next step (state whether the crude mixture is used directly).
7. Analytical characterisation: the methods (¹H/¹³C NMR, LC-MS, HPLC, GC-MS after derivatisation, chiral analysis), expected signals or retention times where the literature reports them, the internal standards, and how intermediates are told apart from the target.
8. Expected yield or conversion, with its source.
9. Safety: e.g. HCN or cyanide salts, NH₃, H₂S, formaldehyde, pressurised vessels and UV exposure.
10. Citations: a DOI or URL for every parameter. Mark any parameter not taken from the literature as **[EXTRAPOLATED]**.

**C. Consolidated materials and equipment list** for the whole pathway.

**D. Controls:** blanks, isotopic labelling (e.g. ¹³C/¹⁵N-HCN), and a commercial authentic standard of the target.

**E. Gaps and uncertainties:** every step or parameter without direct experimental precedent, and the critic's concerns that remain unresolved.

---
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Tryptophan_20261106_102301_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
