# Experimental Protocol Drafting Task: Tyrosine, stereochemically unspecified; racemic production expected — Pathway P1

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Tyrosine, stereochemically unspecified; racemic production expected** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P1
- **Name:** Supplied aromatic keto acid with fresh FeS
- **Description:** The strongest experimentally supported terminal route: supplied 4-hydroxyphenylpyruvate undergoes FeS-mediated reductive amination. Aromatic precursor formation, sustained mineral reactivity, and natural accumulation remain outside the demonstrated sequence.
- **Critic confidence for this pathway:** 0.89
- **Key intermediates:** 4-Hydroxyphenylpyruvic acid (C9H8O4)

Reaction sequence:

1. `rxn_001` **Fresh-FeS-mediated reductive amination of 4-hydroxyphenylpyruvate** [Surface]: 4-Hydroxyphenylpyruvic acid (C9H8O4) + Ammonia (NH3) + Freshly precipitated ferrous sulfide (FeS) + Proton equivalent (H+) → Tyrosine (C9H11NO3) + Water (H2O) + Pyrite (FeS2) + Ferrous ion (Fe+2)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_001 | 4-Hydroxyphenylpyruvic acid | 3-(4-hydroxyphenyl)-2-oxopropanoic acid | C9H8O4 | starting | — | `InChI=1S/C9H8O4/c10-7-3-1-6(2-4-7)5-8(11)9(12)13/h1-4,10H,5H2,(H,12,13)` |
| mol_003 | Ammonia | azane | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_006 | Freshly precipitated ferrous sulfide | iron(II) sulfide | FeS | starting | — | `InChI=1S/Fe.S` |
| mol_007 | Proton equivalent | hydron | H+ | starting | — | `InChI=1S/p+1` |
| mol_021 | Tyrosine | 2-amino-3-(4-hydroxyphenyl)propanoic acid | C9H11NO3 | target | Surface | `InChI=1S/C9H11NO3/c10-8(9(12)13)5-6-1-3-7(11)4-2-6/h1-4,8,11H,5,10H2,(H,12,13)` |
| mol_005 | Water | oxidane | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_009 | Pyrite | iron(II) disulfide | FeS2 | intermediate | Surface | `InChI=1S/Fe.2S` |
| mol_008 | Ferrous ion | iron(2+) | Fe+2 | intermediate | Surface | `InChI=1S/Fe/q+2` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Fresh-FeS-mediated reductive amination of 4-hydroxyphenylpyruvate

- **Inputs:** 4-Hydroxyphenylpyruvic acid (C9H8O4), Ammonia (NH3), Freshly precipitated ferrous sulfide (FeS), Proton equivalent (H+)
- **Outputs:** Tyrosine (C9H11NO3), Water (H2O), Pyrite (FeS2), Ferrous ion (Fe+2)
- **Environment:** Surface
- **Agents / energy sources:** ['Freshly precipitated FeS, consumed as a mineral reductant rather than treated as a regenerated catalyst']
- **Temperature:** 348 K
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Experimental benchmark: 10 mM aromatic keto acid, nominally 0.2 M freshly precipitated FeS, 1.5 M total ammonia/ammonium, pH approximately 9.1, and 17 h under deoxygenated conditions. Avoid excess dissolved sulfide and additional salinity. Proton equivalents are supplied by buffer equilibria, not by making the reactor acidic. Proposed environmental implementation is a shaded geothermal pool or pore, followed by cooling to 300–310 K within 60 s; natural precursor concentrations and transfer survival are unestablished.
- **Mechanism:** Ammonia adds to the keto group, followed by imine formation and two-electron reduction. A balanced pyrite-forming redox closure is: keto acid + NH3 + 2 FeS + 2 H+ -> tyrosine + H2O + FeS2 + Fe2+. This closure includes reductant-derived coproducts rather than hiding electron supply in the agents field.
- **Reasoning / literature basis:** Huber and Wächtershäuser (2003) directly support tyrosine formation from supplied 4-hydroxyphenylpyruvate, including approximately 58 mol% under one reported standard FeS condition. The stated redox closure is a formal pyrite-forming accounting model, not proof that these were the exclusively measured mineral endpoints. Iron remains formally Fe(II) in pyrite; disulfide formation must not be described simply as Fe(II)-to-Fe(III) oxidation. Dissolved Fe2+ may subsequently complex or precipitate, which is outside this synthesis graph. The unresolved limitation is the aromatic precursor supply. Cooling and loss measurements are required rather than assuming accumulation from a favorable endpoint yield; Aubrey, Cleaves and Bada (2009) motivate that caution but do not supply degradation constants for this 348 K system.
- **RDKit balance check:** balanceable; coefficients: 1 4-Hydroxyphenylpyruvic acid (C9H8O4), 1 Ammonia (NH3), 2 Freshly precipitated ferrous sulfide (FeS), 2 Proton equivalent (H+), 1 Tyrosine (C9H11NO3), 1 Water (H2O), 1 Pyrite (FeS2), 1 Ferrous ion (Fe+2)
  - element delta: {'H': -1, 'Fe': -1, 'S': -1}
- **Critic score for this reaction:** 0.95

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.95
- Pathway coherence: 0.98
- Environmental progression: 0.79
- Target achievement: 0.96
- Overall confidence: 0.89

**Feedback:** The strongest pathway. Huber and Wächtershäuser (2003) directly support tyrosine formation from supplied 4-hydroxyphenylpyruvate using fresh FeS. The deterministic check establishes conservation with two FeS and two proton equivalents. The proton bookkeeping does not require acidic operating conditions. However, the network does not specify reaction-specific operating conditions, concentrations or mineral replenishment; the literature's successful conditions cannot automatically be assigned to an unspecified surface setting.

**Critic suggestions:**
- Explicitly cite and specify the demonstrated operating window, including approximately 348 K, pH 9.1, 17 hours, substrate concentration and reagent loadings.
- Demonstrate fresh FeS availability and activity under the proposed ionic strength, sulfide concentration and redox conditions.
- Measure tyrosine recovery through the proposed cooling and storage stages.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Cleaves and Bada (2009)**
  - Context from our literature review: "**Aubrey, Cleaves and Bada in Origins of Life and Evolution of Biospheres in 2009** showed that even under deliberately favorable high-concentration conditions, only small amounts of amino acids accumulated at about **125–175 °C**, yields declined drastically when precursor concentrations were reduced tenfold, and prolonged heating caused substantial amino-acid decomposition."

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Tyrosine_20261106_114247_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
