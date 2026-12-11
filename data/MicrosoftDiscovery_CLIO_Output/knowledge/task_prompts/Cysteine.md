# Experimental Protocol Drafting Task: Cysteine — Pathway P10

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Cysteine** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P10
- **Name:** Reported trace-cysteine hydrothermal outlet
- **Description:** The mineral-buffered experiment of Hennet, Holm and Engel provides reported trace target evidence from a concentrated cyanide-ammonium-formaldehyde-sulfide inventory. This branch has the strongest direct free-target evidence in the supplied research, but its elementary mechanism, complete protocol and geochemical scalability remain unresolved.
- **Critic confidence for this pathway:** 0.75
- **Key intermediates:** —

Reaction sequence:

1. `rxn_016` **Mineral-buffered hydrothermal mixture with reported trace cysteine** [Hydrothermal]: Formaldehyde (CH2O) + Hydrogen cyanide (HCN) + Hydrogen sulfide (H2S) → Cysteine, stereochemistry unspecified (C3H7NO2S)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_027 | Formaldehyde | Methanal | CH2O | starting | — | `InChI=1S/CH2O/c1-2/h1H2` |
| mol_003 | Hydrogen cyanide | Hydrogen cyanide | HCN | starting | — | `InChI=1S/CHN/c1-2/h1H` |
| mol_005 | Hydrogen sulfide | Hydrogen sulfide | H2S | starting | — | `InChI=1S/H2S/h1H2` |
| mol_023 | Cysteine, stereochemistry unspecified | 2-Amino-3-sulfanylpropanoic acid | C3H7NO2S | target | — | `InChI=1S/C3H7NO2S/c4-2(1-7)3(5)6/h2,7H,1,4H2,(H,5,6)/t2-/m0/s1` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_016`: Mineral-buffered hydrothermal mixture with reported trace cysteine

- **Inputs:** Formaldehyde (CH2O), Hydrogen cyanide (HCN), Hydrogen sulfide (H2S)
- **Outputs:** Cysteine, stereochemistry unspecified (C3H7NO2S)
- **Environment:** Hydrothermal
- **Agents / energy sources:** ['Pyrite-pyrrhotite-magnetite assemblage: experimental redox-buffering and reactive mineral phases, not demonstrated cysteine-specific catalysts', 'TiO2 liner: experimental reactor-contact material', 'Small amount of Pt: experimental apparatus/redox component; no cysteine-specific catalytic mechanism established']
- **Temperature:** 423 K, corresponding to 150 degrees Celsius
- **Pressure:** Approximately 10 atm under a CO2/H2 gas phase
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Reported initial inventory: KCN 0.19 M, NH4Cl 0.23 M, formaldehyde 0.18 M and approximately 0.05 M Na2S in the sulfide-containing experiment. NH4Cl and the CO2/H2 gas phase are essential experimental context even though they are not assigned net consumption in the formal target projection. The supplied report does not provide run duration, pH, gas ratio, mineral loading or full analytical workup. Proposed replication sampling at 12, 24 and 72 h and rapid anoxic cooling are screening choices, not attributed historical methods. Exact replication requires the original experimental protocol.
- **Mechanism:** Empirical outlet from an unresolved, concentrated hydrothermal reaction mixture. The reference-species equation 2 formaldehyde + HCN + H2S -> cysteine is atom-balanced but does not establish a three-feedstock mechanism, isotope provenance or exclusive products. Aminonitrile formation, homologation and sulfur incorporation remain unresolved within this node.
- **Reasoning / literature basis:** Hennet, Holm and Engel (1992) reported cysteine only at trace/present levels under the specified mineral-buffered conditions, alongside much larger glycine yields. Trace formation is genuine target evidence and is not rejected merely for being low yield. However, the authors did not intend the approximately 0.1-0.2 M reagent inventories to represent ordinary natural hydrothermal fluids. The minerals cannot be described as proven cysteine catalysts. Missing duration, pH and analytical-workup information prevent an exact reproduction claim or a distinction between in-reactor free cysteine and any workup-dependent contribution. High-temperature destruction and sulfur sequestration require direct measurement; this result does not validate the selective hydrolysis steps in P1-P6.
- **RDKit balance check:** balanceable; coefficients: 2 Formaldehyde (CH2O), 1 Hydrogen cyanide (HCN), 1 Hydrogen sulfide (H2S), 1 Cysteine, stereochemistry unspecified (C3H7NO2S)
  - element delta: {'C': -1, 'O': -1, 'H': -2}
- **Critic score for this reaction:** 0.75

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.75
- Pathway coherence: 0.74
- Environmental progression: 0.67
- Target achievement: 0.82
- Overall confidence: 0.75

**Feedback:** Hennet, Holm and Engel (1992) provide the strongest direct free-target evidence among these pathways through their reported trace cysteine. Trace production counts positively; no minimum yield is required. However, the balanced three-feed projection does not establish a mechanism, atom provenance or independence from the other experimental mixture components. The original concentrated, mineral-buffered conditions must be specified, and mineral involvement should not be presented as demonstrated cysteine-specific catalysis.

**Reactions flagged as problematic:** `rxn_016`

**Critic suggestions:**
- Annotate the reported 150 degrees C and approximately 10 atm protocol, reagent concentrations, ammonium supply, CO2/H2 phase, mineral assemblage and TiO2/Pt apparatus components, distinguishing their roles.
- Replicate the trace result with blanks, isotope-labeled feedstocks and validated cysteine identification, measuring recovery after cooling as well as formation.
- Test whether the reported outcome persists when concentrations and mineral conditions are varied toward the proposed environmental setting.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Holm and Engel (1992)**
  - Context from our literature review: "Hennet, Holm and Engel (1992, *Naturwissenschaften*) tested amino-acid synthesis at **150 °C and 10 atm** using highly concentrated aqueous **KCN (0.19 M), NH₄Cl (0.23 M), formaldehyde (0.18 M)** and, in one experiment, **Na₂S (~0.05 M)** under a CO₂/H₂ gas phase."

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Cysteine_20261106_012244_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
