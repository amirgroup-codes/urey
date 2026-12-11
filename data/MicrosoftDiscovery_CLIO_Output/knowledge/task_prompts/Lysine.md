# Experimental Protocol Drafting Task: Lysine — Pathway P1

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Lysine** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P1
- **Name:** Buffered continuous-silicate discharge channel
- **Description:** Simple CH4/NH3/N2/H2O feeds enter the buffered borosilicate discharge experiment. Lysine is a tentative analytical endpoint. This is one measured reactor/pH channel within the discharge family.
- **Critic confidence for this pathway:** 0.78
- **Key intermediates:** —

Reaction sequence:

1. `rxn_001` **Buffered discharge chemistry at a continuous borosilicate interface** [Surface]: methane (CH4) + nitrogen (N2) + ammonia (NH3) + water (H2O) → lysine (C6H14N2O2) + nitrogen (N2) + hydrogen (H2)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_004 | methane | methane | CH4 | hub_intermediate | Hydrothermal | `InChI=1S/CH4/h1H4` |
| mol_005 | nitrogen | dinitrogen | N2 | starting | — | `InChI=1S/N2/c1-2` |
| mol_003 | ammonia | azane | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_006 | water | oxidane | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_008 | lysine | 2,6-diaminohexanoic acid | C6H14N2O2 | target | — | `InChI=1S/C6H14N2O2/c7-4-2-1-3-5(8)6(9)10/h5H,1-4,7-8H2,(H,9,10)` |
| mol_002 | hydrogen | dihydrogen | H2 | starting | — | `InChI=1S/H2/h1H` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Buffered discharge chemistry at a continuous borosilicate interface

- **Inputs:** methane (CH4), nitrogen (N2), ammonia (NH3), water (H2O)
- **Outputs:** lysine (C6H14N2O2), nitrogen (N2), hydrogen (H2)
- **Environment:** Surface
- **Agents / energy sources:** ['Borosilicate glass: experimentally tested silanol-bearing interface; not a demonstrated lysine-specific catalyst']
- **Temperature:** Approximately 295-300 K; room-temperature bulk solution, not discharge-channel temperature
- **Pressure:** Initial partial pressures approximately 0.20 bar CH4, 0.20 bar NH3 and 0.10 bar N2, plus water vapor
- **Catalyst:** Borosilicate interface; contributions from adsorption, silanol chemistry and leached trace components are unresolved
- **Aqueous:** True
- **Other conditions:** Gas-over-water electrical discharge; NH4Cl-buffered aqueous phase at pH 8.7. Buffer loading, dissolved precursor concentrations, voltage, current, electrode gap, waveform and exposure duration are not specified in the supplied findings and must be recovered before replication. No O2 feed. A natural analogue requires a transient, locally reducing gas supply and a suitable silicate interface; manufactured borosilicate itself is not assumed to have existed. Strong surface UV competes with NH3 persistence and product preservation; UV alone is not substituted for electrical discharge.
- **Mechanism:** Unresolved coupled radical, carbonyl, cyanide and nitrogen-incorporation chemistry produces a complex mixture containing a compound tentatively assigned as lysine. Surface adsorption can alter intermediate retention. No particular amino-aldehyde or aminonitrile is asserted to carry the lysine flux.
- **Reasoning / literature basis:** Criado-Reyes et al. (2021) reported a tentative lysine assignment of approximately 10.86 micrograms per milligram of crude product in buffered borosilicate experiments. This is a crude-normalized analytical abundance, not a feedstock conversion yield. The experiment supports a mixture-level edge, not an identified molecular sequence. Nitrogen-source contributions and lysine-correlated hydrogen production were not resolved. Independent isotope tracing and orthogonal product confirmation remain necessary. The strongly reducing gas composition and the natural occurrence of an equivalent reactive interface remain environmental limitations.
- **RDKit balance check:** balanceable; coefficients: 6 methane (CH4), 1 nitrogen (N2), 2 ammonia (NH3), 2 water (H2O), 1 lysine (C6H14N2O2), 10 hydrogen (H2)
  - element delta: {'C': -5, 'H': -7, 'N': -1, 'O': -1}
- **Critic score for this reaction:** 0.8

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.8
- Pathway coherence: 0.84
- Environmental progression: 0.75
- Target achievement: 0.73
- Overall confidence: 0.78

**Feedback:** Criado-Reyes et al. (2021) provide a closely matching buffered borosilicate discharge experiment at room temperature and pH 8.7. This supports an empirical feedstock-to-product edge, but the lysine identification remains tentative. The reaction is atom-balanceable; its inferred hydrogen coproduct is not a measured lysine-specific flux. A natural interface reproducing the laboratory glass chemistry and reducing gas composition is not established.

**Reactions flagged as problematic:** `rxn_001`

**Critic suggestions:**
- Attach the experimental citation and specify gas partial pressures, buffer composition, discharge exposure, temperature and recovery procedure.
- Confirm lysine with authentic standards, orthogonal LC-MS/MS and carbon/nitrogen isotope tracing; test relevant natural surfaces separately from laboratory borosilicate.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Criado-Reyes et al. (2021)**
  - Context from our literature review: "A substantially different result was published by Criado-Reyes, Bizzarri, García-Ruiz, Saladino, and Di Mauro (2021, *Scientific Reports*)."
  - Context from our literature review: "Yoshino et al.'s 1971 system and the 2021 Criado-Reyes et al. discharge experiment both fit this “distributed network” picture better than a clean linear synthesis. citeturn451619search0turn339352view2"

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Lysine_20261106_063326_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
