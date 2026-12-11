# Experimental Protocol Drafting Task: Methionine (racemic) — Pathway P2

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Methionine (racemic)** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P2
- **Name:** Discharge acrolein route with supplied methanethiol
- **Description:** A reducing discharge supplies HCN and acrolein, while methanethiol is supplied directly. Capture into cooler water allows methional formation and Strecker chemistry. This combination most closely parallels the methanethiol-fed Van Trump-Miller framework, although the resolved intermediates and proposed hydrolysis conditions were not all validated in one environmental sequence.
- **Critic confidence for this pathway:** 0.85
- **Key intermediates:** hydrogen cyanide (HCN), acrolein (C3H4O), methional (C4H8OS), methionine aminonitrile (C5H10N2S), methioninamide (C5H12N2OS)

Reaction sequence:

1. `rxn_001` **Discharge-driven hydrogen cyanide supply** [Surface]: methane (CH4) + ammonia (NH3) → hydrogen cyanide (HCN) + hydrogen (H2)
2. `rxn_003` **Discharge-associated acrolein generation** [Surface]: methane (CH4) + water (H2O) → acrolein (C3H4O) + hydrogen (H2)
3. `rxn_008` **Methanethiol conjugate addition to acrolein** [Surface]: acrolein (C3H4O) + methyl mercaptan (CH4S) → methional (C4H8OS)
4. `rxn_009` **Methional-ammonia imine formation** [Surface]: methional (C4H8OS) + ammonia (NH3) → methional-derived imine (C4H9NS) + water (H2O)
5. `rxn_010` **Cyanide capture of the methional-derived imine** [Surface]: methional-derived imine (C4H9NS) + hydrogen cyanide (HCN) → methionine aminonitrile (C5H10N2S)
6. `rxn_011` **Methionine aminonitrile hydration to methioninamide** [Surface]: methionine aminonitrile (C5H10N2S) + water (H2O) → methioninamide (C5H12N2OS)
7. `rxn_012` **Methioninamide hydrolysis to racemic methionine** [Surface]: methioninamide (C5H12N2OS) + water (H2O) → methionine (C5H11NO2S) + ammonia (NH3)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_002 | methane | methane | CH4 | starting | — | `InChI=1S/CH4/h1H4` |
| mol_003 | ammonia | azane | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_004 | hydrogen cyanide | hydrogen cyanide | HCN | intermediate | Surface | `InChI=1S/CHN/c1-2/h1H` |
| mol_008 | hydrogen | dihydrogen | H2 | starting | — | `InChI=1S/H2/h1H` |
| mol_001 | water | oxidane | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_011 | acrolein | prop-2-enal | C3H4O | hub_intermediate | Surface | `InChI=1S/C3H4O/c1-2-3-4/h2-3H,1H2` |
| mol_012 | methyl mercaptan | methanethiol | CH4S | starting | — | `InChI=1S/CH4S/c1-2/h2H,1H3` |
| mol_013 | methional | 3-(methylsulfanyl)propanal | C4H8OS | intermediate | Surface | `InChI=1S/C4H8OS/c1-6-4-2-3-5/h3H,2,4H2,1H3` |
| mol_014 | methional-derived imine | 3-(methylsulfanyl)propan-1-imine | C4H9NS | intermediate | Surface | `—` |
| mol_015 | methionine aminonitrile | 2-amino-4-(methylsulfanyl)butanenitrile | C5H10N2S | intermediate | Surface | `—` |
| mol_016 | methioninamide | 2-amino-4-(methylsulfanyl)butanamide | C5H12N2OS | intermediate | Surface | `InChI=1S/C5H12N2OS/c1-9-3-2-4(6)5(7)8/h4H,2-3,6H2,1H3,(H2,7,8)` |
| mol_017 | methionine | 2-amino-4-(methylsulfanyl)butanoic acid | C5H11NO2S | target | Surface | `InChI=1S/C5H11NO2S/c1-9-3-2-4(6)5(7)8/h4H,2-3,6H2,1H3,(H,7,8)` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Discharge-driven hydrogen cyanide supply

- **Inputs:** methane (CH4), ammonia (NH3)
- **Outputs:** hydrogen cyanide (HCN), hydrogen (H2)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-330 K bulk gas and receiving water; transient discharge channels are much hotter
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** False
- **Other conditions:** Electrical discharge in a locally reducing, anoxic methane/ammonia-containing gas mixture over water; prompt dissolution into a cooler receiving solution. Bulk temperatures are environmental model values, not plasma temperatures.
- **Mechanism:** Energetic fragmentation and carbon-nitrogen radical chemistry produce HCN. This is a lumped net transformation; hydrogen represents a redox coproduct rather than a measured HCN-specific yield.
- **Reasoning / literature basis:** HCN production is part of the established reducing-atmosphere discharge framework underlying methional Strecker chemistry (Van Trump and Miller, 1972; Parker et al., 2011). The reaction node resolves only the cyanide-supply component of a much larger product mixture. A methane/ammonia-rich global atmosphere is not assumed: localized reducing plumes are the conditional setting. HCN volatilization, photolysis, polymerization, and capture efficiency remain significant integration constraints.
- **RDKit balance check:** balanceable; coefficients: 1 methane (CH4), 1 ammonia (NH3), 1 hydrogen cyanide (HCN), 3 hydrogen (H2)
  - element delta: {'H': 4}
- **Critic score for this reaction:** 0.92

### Step 2 — `rxn_003`: Discharge-associated acrolein generation

- **Inputs:** methane (CH4), water (H2O)
- **Outputs:** acrolein (C3H4O), hydrogen (H2)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-330 K bulk gas and condensate; transient discharge channels are much hotter
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** False
- **Other conditions:** Electrical discharge through a water-vapor-containing reducing plume. Ammonia and reduced sulfur may coexist in the experimental gas mixture, although they are not stoichiometric reactants in this resolved carbonyl-forming flux. Capture acrolein in cool water.
- **Mechanism:** A multistep radical and carbonyl-forming discharge subnetwork assembles a C3 unsaturated aldehyde from reduced carbon and water-derived oxygen. Hydrogen closes the formal net redox balance; the microscopic sequence is unresolved.
- **Reasoning / literature basis:** Acrolein was detected in the methionine-producing discharge framework (Van Trump and Miller, 1972), subsequently discussed mechanistically by Parker et al. (2011). These observations support acrolein availability in the complete gas mixture, not a selective two-reactant methane-to-acrolein synthesis. This explicitly lumped node must therefore not be interpreted as an experimentally isolated elementary reaction or assigned a quantitative yield.
- **RDKit balance check:** balanceable; coefficients: 3 methane (CH4), 1 water (H2O), 1 acrolein (C3H4O), 5 hydrogen (H2)
  - element delta: {'C': -2}
- **Critic score for this reaction:** 0.86

### Step 3 — `rxn_008`: Methanethiol conjugate addition to acrolein

- **Inputs:** acrolein (C3H4O), methyl mercaptan (CH4S)
- **Outputs:** methional (C4H8OS)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-330 K
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Approximately pH 7.5-9 in an anoxic receiving solution. Rapid contact of acrolein with trapped methanethiol is required. Mineral-covered pores or deeper water provide UV attenuation without assuming an ozone layer.
- **Mechanism:** Methanethiol, through its thiolate fraction, adds to the beta carbon of acrolein. Proton transfer furnishes 3-(methylsulfanyl)propanal while retaining the aldehyde group.
- **Reasoning / literature basis:** This sulfur-defining Michael addition is central to the Van Trump and Miller (1972) mechanism and the interpretation of sulfur-amino-acid products by Parker et al. (2011). No special mineral or engineered amine catalyst is required by the proposed prebiotic route. Its integrated yield at realistic concentrations remains uncertain because thiol volatilization, acrolein polymerization, and competing nucleophiles can prevent productive capture.
- **RDKit balance check:** balanced_as_written; coefficients: 1 acrolein (C3H4O), 1 methyl mercaptan (CH4S), 1 methional (C4H8OS)
- **Critic score for this reaction:** 0.95

### Step 4 — `rxn_009`: Methional-ammonia imine formation

- **Inputs:** methional (C4H8OS), ammonia (NH3)
- **Outputs:** methional-derived imine (C4H9NS), water (H2O)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-330 K
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Approximately pH 8-9 with appreciable dissolved ammonia. The imine is a transient equilibrium species and is captured by cyanide in the same receiving solution; isolation or complete drying is not assumed.
- **Mechanism:** Ammonia adds to methional to form a carbinolamine, followed by reversible dehydration to an imine or its protonated form.
- **Reasoning / literature basis:** Methional-to-methionine Strecker conversion was established by Barger and Coyne (1928). Resolving its imine stage follows standard Strecker chemistry, but the supplied prebiotic studies do not independently quantify this intermediate. Water disfavors imine accumulation, so productive cyanide trapping is essential. The stated pool conditions are a proposed integration window rather than a demonstrated reproduction of the historical synthesis.
- **RDKit balance check:** balanced_as_written; coefficients: 1 methional (C4H8OS), 1 ammonia (NH3), 1 methional-derived imine (C4H9NS), 1 water (H2O)
- **Critic score for this reaction:** 0.9

### Step 5 — `rxn_010`: Cyanide capture of the methional-derived imine

- **Inputs:** methional-derived imine (C4H9NS), hydrogen cyanide (HCN)
- **Outputs:** methionine aminonitrile (C5H10N2S)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-330 K
- **Pressure:** Approximately 1 atm
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Approximately pH 8-9.2; HCN/CN- and ammonia/ammonium speciation are determined by pH. Retain volatile HCN and avoid exposing the accumulating organic intermediates to sustained unattenuated UV.
- **Mechanism:** Cyanide attacks the planar imine or iminium carbon, followed by proton transfer to produce the alpha-aminonitrile. Without chiral control, both configurations form.
- **Reasoning / literature basis:** Barger and Coyne (1928) established the methional-based Strecker transformation, and racemic methionine in sulfur-rich discharge residues is consistent with nonselective abiotic stereocenter formation (Parker et al., 2011). Cyanohydrin formation, imine hydrolysis, and cyanide loss compete with this step. These studies support the reaction family, not a measured yield for the particular environmental window specified here.
- **RDKit balance check:** balanced_as_written; coefficients: 1 methional-derived imine (C4H9NS), 1 hydrogen cyanide (HCN), 1 methionine aminonitrile (C5H10N2S)
- **Critic score for this reaction:** 0.93

### Step 6 — `rxn_011`: Methionine aminonitrile hydration to methioninamide

- **Inputs:** methionine aminonitrile (C5H10N2S), water (H2O)
- **Outputs:** methioninamide (C5H12N2OS)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium ions from anoxic volcanic acidity']
- **Temperature:** 350-370 K; proposed surface hydrolysis window
- **Pressure:** Approximately 1 atm
- **Catalyst:** Acid catalysis
- **Aqueous:** True
- **Other conditions:** A separate acidic stage, approximately pH 1-2, after cyanide incorporation. Sustained water contact is required; complete drying is counterproductive. Residence time and selectivity must be measured rather than assumed.
- **Mechanism:** Nitrile protonation promotes water addition and proton-transfer rearrangements, producing the corresponding primary amide while retaining the carbon skeleton.
- **Reasoning / literature basis:** Hydrolysis of methional-derived Strecker precursors is supported by the synthetic access demonstrated by Barger and Coyne (1928). The amide is the standard mechanistic intermediate of nitrile hydrolysis, not an independently established product of the cited prebiotic experiments. Hydrolysis at at most 370 K under naturally sustained acidity is an explicitly speculative integration step and a major kinetic bottleneck; precursor decomposition or reversal may compete.
- **RDKit balance check:** balanced_as_written; coefficients: 1 methionine aminonitrile (C5H10N2S), 1 water (H2O), 1 methioninamide (C5H12N2OS)
- **Critic score for this reaction:** 0.66

### Step 7 — `rxn_012`: Methioninamide hydrolysis to racemic methionine

- **Inputs:** methioninamide (C5H12N2OS), water (H2O)
- **Outputs:** methionine (C5H11NO2S), ammonia (NH3)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium ions from anoxic volcanic acidity']
- **Temperature:** 350-370 K; proposed surface hydrolysis window
- **Pressure:** Approximately 1 atm
- **Catalyst:** Acid catalysis
- **Aqueous:** True
- **Other conditions:** Continue the aqueous acidic stage at approximately pH 1-2, then cool the product solution. Released ammonia is predominantly ammonium under these conditions. Methionine protonation states are represented by its neutral parent formula.
- **Mechanism:** Acid-catalyzed addition of water to the amide carbonyl and subsequent C-N bond cleavage yield the carboxylic acid and ammonia/ammonium. The pre-existing racemic alpha center is retained as an unresolved mixture.
- **Reasoning / literature basis:** Barger and Coyne (1928) established access to methionine through the methional Strecker route; Barger and Weichselbaum (1931) assessed the historical overall yield at approximately 6% based on methional. That result does not validate this proposed mild geochemical hydrolysis stage or provide its individual yield. Amide hydrolysis may be slow, and extended heating can undermine accumulation. The network therefore treats environmentally compatible completion and preservation of methionine as unresolved bottlenecks.
- **RDKit balance check:** balanced_as_written; coefficients: 1 methioninamide (C5H12N2OS), 1 water (H2O), 1 methionine (C5H11NO2S), 1 ammonia (NH3)
- **Critic score for this reaction:** 0.58

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.84
- Pathway coherence: 0.94
- Environmental progression: 0.79
- Target achievement: 0.82
- Overall confidence: 0.85

**Feedback:** This has a particularly close experimental analogue in the methanethiol-containing discharge experiments of Van Trump and Miller (1972). The balanced discharge equations are acceptable as declared lumped transformations, not selective elementary reactions. Historical methionine production supports the route family, but does not establish the unspecified mild hydrolysis schedule used to complete this particular network.

**Reactions flagged as problematic:** `rxn_011`, `rxn_012`

**Critic suggestions:**
- Specify a discharge-over-water setting, gas composition, energy input and aqueous capture efficiencies for acrolein and HCN.
- Separate evidence for methionine formation during environmental processing from any additional laboratory hydrolysis used for product analysis.
- Provide explicit hydrolysis conditions and time-resolved aminonitrile, amide and methionine measurements.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Parker et al. (2011)**
  - Context from our literature review: "Parker et al.'s 2011 reanalysis of Miller's older H₂S experiment reports a methionine abundance of about **3 × 10⁻³ mol relative to glycine = 1**, essentially reproducing Van Trump and Miller's relative abundance."
  - Context from our literature review: "The 1958 Miller experiment, rediscovered and analyzed by Eric T. Parker, H. James Cleaves, Michael P. Callahan, Jason P. Dworkin, Daniel P. Glavin, Antonio Lazcano and Jeffrey L. Bada in *Origins of Life and Evolution of Biospheres* in 2011, substantially strengthens this framework."
- **Trump and Miller (1972)**
  - Context from our literature review: "The strongest quantitative historical benchmark is from James E. Van Trump and Stanley L. Miller's 1972 *Science* paper, “Prebiotic synthesis of methionine.” They subjected CH₄, N₂, NH₃, H₂O and either H₂S or CH₃SH to electrical discharge and detected methionine, together with acrolein."
  - Context from our literature review: "The methionine-to-glycine molar ratio was about **3 × 10⁻³**, close to Van Trump and Miller's 1972 value."
- **Barger and Coyne (1928)**
  - Context from our literature review: "The ability of methional to produce methionine through Strecker chemistry was established chemically by George Barger and Frederick Philip Coyne in 1928 in the *Biochemical Journal*."
  - Context from our literature review: "**Barger & Coyne, 1928, *Biochemical Journal*.** They synthesized methionine by Strecker chemistry from 3-methylthiopropanal, cyanide and ammonia/ammonium reagents."
- **Barger and Weichselbaum (1931)**
  - Context from our literature review: "Their synthesis gave only about **6% methionine based on methional**, according to Barger and Weichselbaum's subsequent 1931 assessment, but it unambiguously established the structural transformation. citeturn707087search0turn707087search19"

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Methionine_20261106_074508_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
