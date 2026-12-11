# Experimental Protocol Drafting Task: Glutamine, stereochemistry unspecified — Pathway P5

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Glutamine, stereochemistry unspecified** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P5
- **Name:** Cyanosulfidic entry with alpha-first diamide formation
- **Description:** Conditional route that hydrates the alpha nitrile first and the terminal nitrile second, then attempts selective alpha-amide hydrolysis. It differs from P3 in the order of the first two hydrations, but shares the same unvalidated diamide-to-glutamine bottleneck.
- **Critic confidence for this pathway:** 0.57
- **Key intermediates:** Glutamine/glutamate aminodinitrile precursor (C5H7N3), 2-Amino-4-cyanobutanamide (C5H9N3O), Glutamic acid diamide (C5H11N3O2)

Reaction sequence:

1. `rxn_001` **Cyanoacetylene hydrocyanation: maleonitrile branch** [Surface]: Cyanoacetylene (C3HN) + Hydrogen cyanide (CHN) → Maleonitrile (C4H2N2)
2. `rxn_002` **Sulfide-driven photoreduction of maleonitrile** [Surface]: Maleonitrile (C4H2N2) + Hydrogen sulfide (H2S) → Succinonitrile (C4H4N2) + Elemental sulfur (S8)
3. `rxn_003` **Partial photoreduction and hydrolysis of succinonitrile** [Surface]: Succinonitrile (C4H4N2) + Hydrogen sulfide (H2S) + Water (H2O) → 3-Cyanopropanal (C4H5NO) + Ammonia (NH3) + Elemental sulfur (S8)
4. `rxn_006` **Cyanohydrin capture of 3-cyanopropanal** [Surface]: 3-Cyanopropanal (C4H5NO) + Hydrogen cyanide (CHN) → 3-Cyanopropanal cyanohydrin (C5H6N2O)
5. `rxn_007` **Strecker conversion to the five-carbon aminodinitrile** [Surface]: 3-Cyanopropanal cyanohydrin (C5H6N2O) + Ammonia (NH3) → Glutamine/glutamate aminodinitrile precursor (C5H7N3) + Water (H2O)
6. `rxn_008` **Candidate alpha-nitrile hydration** [Surface]: Glutamine/glutamate aminodinitrile precursor (C5H7N3) + Water (H2O) → 2-Amino-4-cyanobutanamide (C5H9N3O)
7. `rxn_013` **Candidate terminal-nitrile hydration of the alpha-carboxamide** [Surface]: 2-Amino-4-cyanobutanamide (C5H9N3O) + Water (H2O) → Glutamic acid diamide (C5H11N3O2)
8. `rxn_014` **Candidate selective alpha-amide hydrolysis of the diamide** [Surface]: Glutamic acid diamide (C5H11N3O2) + Water (H2O) → Glutamine (C5H10N2O3) + Ammonia (NH3)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_005 | Cyanoacetylene | Prop-2-ynenitrile | C3HN | starting | — | `InChI=1S/C3HN/c1-2-3-4/h1H` |
| mol_002 | Hydrogen cyanide | Hydrogen cyanide | CHN | starting | — | `InChI=1S/CHN/c1-2/h1H` |
| mol_006 | Maleonitrile | (2Z)-But-2-enedinitrile | C4H2N2 | intermediate | Surface | `InChI=1S/C4H2N2/c5-3-1-2-4-6/h1-2H/b2-1-` |
| mol_004 | Hydrogen sulfide | Sulfane | H2S | starting | — | `InChI=1S/H2S/h1H2` |
| mol_007 | Succinonitrile | Butanedinitrile | C4H4N2 | intermediate | Surface | `InChI=1S/C4H4N2/c5-3-1-2-4-6/h1-2H2` |
| mol_008 | Elemental sulfur | Cyclooctasulfur | S8 | intermediate | Surface | `InChI=1S/S8/c1-2-4-6-8-7-5-3-1` |
| mol_001 | Water | Water | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_012 | 3-Cyanopropanal | 4-Oxobutanenitrile | C4H5NO | hub_intermediate | Surface | `InChI=1S/C4H5NO/c5-3-1-2-4-6/h4H,1-2H2` |
| mol_003 | Ammonia | Azane | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_013 | 3-Cyanopropanal cyanohydrin | 2-Hydroxypentanedinitrile | C5H6N2O | hub_intermediate | Surface | `InChI=1S/C5H6N2O/c6-3-1-2-5(8)4-7/h5,8H,1-2H2` |
| mol_014 | Glutamine/glutamate aminodinitrile precursor | 2-Aminopentanedinitrile | C5H7N3 | hub_intermediate | Surface | `InChI=1S/C5H7N3/c6-3-1-2-5(8)4-7/h5H,1-2,8H2` |
| mol_015 | — | 2-Amino-4-cyanobutanamide | C5H9N3O | hub_intermediate | Surface | `InChI=1S/C5H9N3O/c6-3-1-2-4(7)5(8)9/h4H,1-2,7H2,(H2,8,9)` |
| mol_017 | Glutamic acid diamide | 2-Aminopentanediamide | C5H11N3O2 | hub_intermediate | Surface | `InChI=1S/C5H11N3O2/c6-3(5(8)10)1-2-4(7)9/h3H,1-2,6H2,(H2,7,9)(H2,8,10)` |
| mol_021 | Glutamine | 2-Amino-4-carbamoylbutanoic acid | C5H10N2O3 | target | Surface | `InChI=1S/C5H10N2O3/c6-3(5(9)10)1-2-4(7)8/h3H,1-2,6H2,(H2,7,8)(H,9,10)` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Cyanoacetylene hydrocyanation: maleonitrile branch

- **Inputs:** Cyanoacetylene (C3HN), Hydrogen cyanide (CHN)
- **Outputs:** Maleonitrile (C4H2N2)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300 K model condition; exact experimental temperature is not specified in the supplied synopsis
- **Pressure:** 1 bar
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Anoxic aqueous cyanide/ammonia chemistry. Proposed initial pH screen: 8-9.5. Cyanoacetylene must be supplied separately and captured before competing addition or polymerization; its concentration and delivery flux are unresolved boundary conditions.
- **Mechanism:** Net HCN addition across the activated carbon-carbon triple bond forms an unsaturated dinitrile. The graph follows the maleonitrile branch without asserting exclusive Z selectivity.
- **Reasoning / literature basis:** Patel et al. (2015), as summarized in the supplied research, support access to maleonitrile-containing C4 dinitrile products from cyanoacetylene and cyanide/ammonia chemistry. This node is a net product-channel representation, not a claim of a single elementary step or an isolated-product yield. Cyanoacetylene formation is outside the boundary: an oxygen-dependent oxidative coupling is not silently assumed.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Cyanoacetylene (C3HN), 1 Hydrogen cyanide (CHN), 1 Maleonitrile (C4H2N2)
- **Critic score for this reaction:** 0.85

### Step 2 — `rxn_002`: Sulfide-driven photoreduction of maleonitrile

- **Inputs:** Maleonitrile (C4H2N2), Hydrogen sulfide (H2S)
- **Outputs:** Succinonitrile (C4H4N2), Elemental sulfur (S8)
- **Environment:** Surface
- **Agents / energy sources:** ['Copper cyanide photoredox complexes']
- **Temperature:** 300 K proposed environmental implementation
- **Pressure:** 1 bar
- **Catalyst:** Cu(I)/Cu(II) photoredox system
- **Aqueous:** True
- **Other conditions:** Anoxic UV-exposed pool; proposed pH screen 7-9. Sulfide is a consumed electron donor, not merely a catalyst. The supplied synopsis does not specify catalyst loading, wavelength, photon dose, or residence time. Copper availability must be checked against sulfide precipitation and cyanide complexation.
- **Mechanism:** Photochemical electron and proton transfer reduces the alkene to succinonitrile. Oxidation of sulfide supplies reducing equivalents; elemental sulfur is the selected net redox endpoint.
- **Reasoning / literature basis:** Patel et al. (2015) report approximately 90% reduction of the unsaturated dinitrile under their experimental conditions. That reported yield is not assigned to the proposed environmental window. S8 requires proportional scaling of the inferred coefficients and introduces no conservation violation. Actual sulfur and copper speciation, UV attenuation, and competing photochemistry require measurement.
- **RDKit balance check:** balanceable; coefficients: 8 Maleonitrile (C4H2N2), 8 Hydrogen sulfide (H2S), 8 Succinonitrile (C4H4N2), 1 Elemental sulfur (S8)
  - element delta: {'S': -7}
- **Critic score for this reaction:** 0.87

### Step 3 — `rxn_003`: Partial photoreduction and hydrolysis of succinonitrile

- **Inputs:** Succinonitrile (C4H4N2), Hydrogen sulfide (H2S), Water (H2O)
- **Outputs:** 3-Cyanopropanal (C4H5NO), Ammonia (NH3), Elemental sulfur (S8)
- **Environment:** Surface
- **Agents / energy sources:** ['Copper cyanide photoredox complexes']
- **Temperature:** 300 K proposed environmental implementation
- **Pressure:** 1 bar
- **Catalyst:** Cu(I)/Cu(II) photoredox system
- **Aqueous:** True
- **Other conditions:** Anoxic staged UV irradiation; proposed pH screen 7-9. Irradiation must be terminated or the product transferred when aldehyde production peaks. No defensible environmental stopping time follows from the supplied synopsis. Subsequent cyanide capture should occur before aldehyde loss.
- **Mechanism:** Reduction of one nitrile gives an imine-level intermediate; hydrolysis releases ammonia and forms 3-cyanopropanal while retaining the other nitrile.
- **Reasoning / literature basis:** Patel et al. (2015) support selective access to the semialdehyde, reported at approximately 89% under the study conditions. Ammonia and oxidized sulfur are included to make the modeled net reaction conserved. The sulfur endpoint is an idealized redox representation, not a measured sulfur mass balance. Overreduction, aldehyde reactions, and compatibility with residual copper/sulfide remain integration constraints.
- **RDKit balance check:** balanceable; coefficients: 8 Succinonitrile (C4H4N2), 8 Hydrogen sulfide (H2S), 8 Water (H2O), 8 3-Cyanopropanal (C4H5NO), 8 Ammonia (NH3), 1 Elemental sulfur (S8)
  - element delta: {'S': -7}
- **Critic score for this reaction:** 0.83

### Step 4 — `rxn_006`: Cyanohydrin capture of 3-cyanopropanal

- **Inputs:** 3-Cyanopropanal (C4H5NO), Hydrogen cyanide (CHN)
- **Outputs:** 3-Cyanopropanal cyanohydrin (C5H6N2O)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300 K model condition
- **Pressure:** 1 bar
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Cyanide-containing anoxic water. For the acrolein branch, pH 9.2 and the reported concentrated cyanide inventory apply to the coupled capture experiment. For the photochemical branch, separate reagent delivery is required; no equal concentration or yield is assumed.
- **Mechanism:** Cyanide adds to the aldehyde carbonyl and the alkoxide is protonated, creating the fifth carbon of the future amino acid.
- **Reasoning / literature basis:** Patel et al. (2015) report efficient cyanohydrin formation from the semialdehyde; Fernandez-Garcia et al. (2017) support the same structural intermediate through acrolein chemistry. The reaction is reversible. A high capture yield does not establish long-term precursor storage or selective subsequent nitrile hydrolysis.
- **RDKit balance check:** balanced_as_written; coefficients: 1 3-Cyanopropanal (C4H5NO), 1 Hydrogen cyanide (CHN), 1 3-Cyanopropanal cyanohydrin (C5H6N2O)
- **Critic score for this reaction:** 0.9

### Step 5 — `rxn_007`: Strecker conversion to the five-carbon aminodinitrile

- **Inputs:** 3-Cyanopropanal cyanohydrin (C5H6N2O), Ammonia (NH3)
- **Outputs:** Glutamine/glutamate aminodinitrile precursor (C5H7N3), Water (H2O)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-310 K proposed implementation
- **Pressure:** 1 bar
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Ammonia-rich anoxic solution; proposed pH screen 8-9.5. Cyanohydrin, aldehyde, imine, HCN, and cyanide equilibrate. Free-ammonia availability, volatile losses, and the required reaction time must be measured. This stage need not remain UV-exposed.
- **Mechanism:** Cyanohydrin dissociation permits aldehyde-imine equilibration; cyanide addition to the imine gives the alpha-aminonitrile. The net reaction is not direct displacement of hydroxide from a stable cyanohydrin.
- **Reasoning / literature basis:** Patel et al. (2015) and Fernandez-Garcia et al. (2017) support access to the common glutamine/glutamate aminodinitrile precursor. The approximately 70% figure summarized for the last two Patel transformations is not a free-glutamine yield. This is the strongest supported advanced endpoint in the conserved synthesis graph.
- **RDKit balance check:** balanced_as_written; coefficients: 1 3-Cyanopropanal cyanohydrin (C5H6N2O), 1 Ammonia (NH3), 1 Glutamine/glutamate aminodinitrile precursor (C5H7N3), 1 Water (H2O)
- **Critic score for this reaction:** 0.84

### Step 6 — `rxn_008`: Candidate alpha-nitrile hydration

- **Inputs:** Glutamine/glutamate aminodinitrile precursor (C5H7N3), Water (H2O)
- **Outputs:** 2-Amino-4-cyanobutanamide (C5H9N3O)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium ions for acid-catalyzed hydration']
- **Temperature:** 300-330 K proposed screening range; no productive window established
- **Pressure:** 1 bar
- **Catalyst:** Hydronium ions
- **Aqueous:** True
- **Other conditions:** Separate dark, anoxic acidic stage; proposed pH screen 2-4. Measure both nitrile positions, amide products, residual precursor, and decomposition over a time course. Do not assume that the alpha-amino group supplies adequate regioselectivity.
- **Mechanism:** Hydration of the nitrile adjacent to the amino-bearing carbon gives an alpha-carboxamide while the terminal nitrile remains intact.
- **Reasoning / literature basis:** SPECULATIVE for this substrate and selectivity. Patel et al. (2015) and Fernandez-Garcia et al. (2017) establish the precursor, not this selective conversion. General alpha-aminonitrile hydration chemistry motivates testing this branch, but does not establish preferential reaction, useful rate, or an isolable product distribution.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Glutamine/glutamate aminodinitrile precursor (C5H7N3), 1 Water (H2O), 1 2-Amino-4-cyanobutanamide (C5H9N3O)
- **Critic score for this reaction:** 0.62

### Step 7 — `rxn_013`: Candidate terminal-nitrile hydration of the alpha-carboxamide

- **Inputs:** 2-Amino-4-cyanobutanamide (C5H9N3O), Water (H2O)
- **Outputs:** Glutamic acid diamide (C5H11N3O2)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium ions for acid-catalyzed hydration']
- **Temperature:** 300-330 K proposed screen
- **Pressure:** 1 bar
- **Catalyst:** Hydronium ions
- **Aqueous:** True
- **Other conditions:** Dark anoxic acidic water; proposed pH screen 2-4. Competing alpha-amide hydrolysis would divert material toward mol_016; continued side-chain hydrolysis would also change the product inventory.
- **Mechanism:** Hydration of the residual terminal nitrile produces the same diamide reached by rxn_012, but through the opposite order of nitrile hydration.
- **Reasoning / literature basis:** SPECULATIVE kinetic branch. No supplied study demonstrates useful accumulation of this diamide through this ordering. Patel et al. (2015) and Fernandez-Garcia et al. (2017) support only the upstream precursor chemistry. The alternative ordering is structurally distinct but is not additional experimental validation.
- **RDKit balance check:** balanced_as_written; coefficients: 1 2-Amino-4-cyanobutanamide (C5H9N3O), 1 Water (H2O), 1 Glutamic acid diamide (C5H11N3O2)
- **Critic score for this reaction:** 0.55

### Step 8 — `rxn_014`: Candidate selective alpha-amide hydrolysis of the diamide

- **Inputs:** Glutamic acid diamide (C5H11N3O2), Water (H2O)
- **Outputs:** Glutamine (C5H10N2O3), Ammonia (NH3)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium ions for acid-catalyzed amide hydrolysis']
- **Temperature:** 300-330 K exploratory screen; no selective operating window established
- **Pressure:** 1 bar
- **Catalyst:** Hydronium ions
- **Aqueous:** True
- **Other conditions:** Dark anoxic water; proposed pH screen 1-4. Determine hydrolysis at both amides, formation of either monoacid regioisomer, glutamate production, and cyclization. Heating to accelerate conversion cannot be assumed compatible with glutamine survival.
- **Mechanism:** Hydrolysis of the alpha carboxamide creates the amino-acid carboxyl group while the terminal carboxamide remains intact.
- **Reasoning / literature basis:** SPECULATIVE and a decisive unresolved bottleneck. Atom balance does not establish discrimination between the two primary amides. The supplied research explicitly identifies differential hydrolysis as unresolved; Patel et al. (2015) and Fernandez-Garcia et al. (2017) do not demonstrate this free-glutamine-forming step. No mineral, activating reagent, or numerical yield is assigned without evidence.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Glutamic acid diamide (C5H11N3O2), 1 Water (H2O), 1 Glutamine (C5H10N2O3), 1 Ammonia (NH3)
- **Critic score for this reaction:** 0.35

### Side reactions referenced above (context only, NOT protocol steps)

These competing or side reactions are mentioned in the text above. Do not write protocols for them, but plan controls and analytics to detect or suppress them.

- `rxn_012` **Candidate alpha-nitrile hydration of glutamine alpha-nitrile**: Glutamine alpha-nitrile (C5H9N3O) + Water (H2O) → Glutamic acid diamide (C5H11N3O2)
- `rxn_009` **Candidate alpha-carboxamide hydrolysis with terminal-nitrile retention**: 2-Amino-4-cyanobutanamide (C5H9N3O) + Water (H2O) → 2-Amino-4-cyanobutanoic acid (C5H8N2O2) + Ammonia (NH3)

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.63
- Pathway coherence: 0.73
- Environmental progression: 0.54
- Target achievement: 0.36
- Overall confidence: 0.57

**Feedback:** This is marginally the strongest experimental starting hypothesis among the submitted pathways, not a validated synthesis. Alpha-aminonitrile hydration is motivated by the supplied literature, and proceeding through the diamide avoids requiring alpha-amide hydrolysis while a terminal nitrile remains intact, as in rxn_009. Initial hydration mixtures could also contribute to diamide formation. Nevertheless, rxn_014 remains a decisive unsupported step: no demonstrated operating window or catalyst selectively converts the alpha-carboxamide to the acid while preserving the side-chain amide. The ranking is provisional pending comparative kinetic measurements.

**Reactions flagged as problematic:** `rxn_008`, `rxn_013`, `rxn_014`

**Critic suggestions:**
- Prioritize direct experiments on mol_017, measuring glutamine, glutamate, partially hydrolyzed isomers and cyclic products over time.
- Determine whether controlled nitrile hydration produces the diamide faster than competing amide hydrolysis under realistic aqueous conditions.
- Document reaction-specific literature support, photochemical conditions, catalyst availability and the physical implementation of any staged processing.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Patel et al. (2015)**
  - Context from our literature review: "The most detailed route to a glutamine/glutamate precursor comes from Bhavesh Patel, Claudia Percivalle, Dougal Ritson, Colm Duffy, and John Sutherland, “Common origins of RNA, protein and lipid precursors in a cyanosulfidic protometabolism,” *Nature Chemistry* (2015)."
- **Fernandez-Garcia et al. (2017)**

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Glutamine_20261106_024444_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
