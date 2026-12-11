# Experimental Protocol Drafting Task: Isoleucine — Pathway P7

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Isoleucine** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P7
- **Name:** Supplied ketoacid with H2 and meteoritic metal
- **Description:** Experimentally supported natural-solid catalyst variant. Externally supplied H2 remains necessary, and the branched ketoacid remains a conditional feedstock.
- **Critic confidence for this pathway:** 0.91
- **Key intermediates:** Alpha-keto-beta-methylvaleric acid (C6H10O3)

Reaction sequence:

1. `rxn_009` **H2-driven reductive amination on meteoritic metal** [Biochemical]: Alpha-keto-beta-methylvaleric acid (C6H10O3) + Ammonia (NH3) + Hydrogen (H2) → Isoleucine, stereochemically unresolved (C6H13NO2) + Water (H2O)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_014 | Alpha-keto-beta-methylvaleric acid | 3-methyl-2-oxopentanoic acid | C6H10O3 | starting | — | `InChI=1S/C6H10O3/c1-3-4(2)5(7)6(8)9/h4H,3H2,1-2H3,(H,8,9)` |
| mol_002 | Ammonia | azane | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_007 | Hydrogen | dihydrogen | H2 | starting | — | `InChI=1S/H2/h1H` |
| mol_015 | Isoleucine, stereochemically unresolved | 2-amino-3-methylpentanoic acid | C6H13NO2 | target | — | `InChI=1S/C6H13NO2/c1-3-4(2)5(7)6(8)9/h4-5H,3,7H2,1-2H3,(H,8,9)` |
| mol_001 | Water | oxidane | H2O | starting | — | `InChI=1S/H2O/h1H2` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_009`: H2-driven reductive amination on meteoritic metal

- **Inputs:** Alpha-keto-beta-methylvaleric acid (C6H10O3), Ammonia (NH3), Hydrogen (H2)
- **Outputs:** Isoleucine, stereochemically unresolved (C6H13NO2), Water (H2O)
- **Environment:** Biochemical
- **Agents / energy sources:** ['Powdered Aletai iron meteorite containing reactive Fe-Ni metal']
- **Temperature:** 295 K
- **Pressure:** 5 bar H2
- **Catalyst:** Approximately 3 mg powdered Aletai iron meteorite in the reported assay
- **Aqueous:** True
- **Other conditions:** 30 mM alpha-ketoacid, 150 mM NH4HCO3, approximately pH 8, 72 h. The catalyst mass belongs to the reported assay and is not an environmental loading estimate. Fresh exposed meteoritic surfaces, confined H2 and restricted dilution are required in the candidate environmental analogue.
- **Mechanism:** Reactive meteoritic metal surfaces activate externally supplied H2 for reduction of an ammonia-derived imine/iminium intermediate.
- **Reasoning / literature basis:** Kaur et al. (2024) tested natural meteorite powder as an alternative to prepared heterogeneous catalysts and included the isoleucine ketoacid. Conservation witness: C6H10O3 + NH3 + H2 -> C6H13NO2 + H2O. Controls requiring H2 distinguish this catalytic route from assuming stoichiometric consumption of the meteoritic metal. Catalyst weathering, accessible surface area, hydroxyacid competition and ketoacid supply remain unresolved. It is an operational catalyst alternative to rxn_007 and rxn_008.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Alpha-keto-beta-methylvaleric acid (C6H10O3), 1 Ammonia (NH3), 1 Hydrogen (H2), 1 Isoleucine, stereochemically unresolved (C6H13NO2), 1 Water (H2O)
- **Critic score for this reaction:** 0.95

### Side reactions referenced above (context only, NOT protocol steps)

These competing or side reactions are mentioned in the text above. Do not write protocols for them, but plan controls and analytics to detect or suppress them.

- `rxn_007` **H2-driven reductive amination on supported nickel**: Alpha-keto-beta-methylvaleric acid (C6H10O3) + Ammonia (NH3) + Hydrogen (H2) → Isoleucine, stereochemically unresolved (C6H13NO2) + Water (H2O)
- `rxn_008` **H2-driven reductive amination on palladium**: Alpha-keto-beta-methylvaleric acid (C6H10O3) + Ammonia (NH3) + Hydrogen (H2) → Isoleucine, stereochemically unresolved (C6H13NO2) + Water (H2O)

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.95
- Pathway coherence: 0.95
- Environmental progression: 0.77
- Target achievement: 0.96
- Overall confidence: 0.91

**Feedback:** Kaur et al. (2024) directly tested the correct ketoacid with powdered Aletai meteorite under H2, providing target-specific evidence using a naturally sourced catalyst material. The balanced transformation is coherent from the declared starting inventory. This pathway has the strongest combined support here for a resolved terminal conversion and a tested natural catalyst, although that does not establish environmental substrate concentrations or sustained H2 availability. The meteorite acted catalytically under the reported conditions and should not be treated as a substitute for the H2 reductant.

**Critic suggestions:**
- Specify meteorite composition, particle size, loading, and the demonstrated aqueous H2/ammonium conditions.
- Describe a physical setting in which reactive meteoritic surfaces, the supplied ketoacid, and sufficient H2 coexist.
- Retain catalyst-free and H2-free controls and quantify competing hydroxy-acid formation.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Kaur et al. (2024)**
  - Context from our literature review: "**Harpreet Kaur, Sophia Rauscher, Emilie Werner, Youngdong Song, Jing Yi, Wahnyalo Kazöne, William Martin, Harun Tüysüz, and Joseph Moran, 2024, Chem**, showed that H2 drives nonenzymatic reductive amination of six biological α-ketoacids plus glyoxylate at room temperature in water."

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Isoleucine_20261106_035726_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
