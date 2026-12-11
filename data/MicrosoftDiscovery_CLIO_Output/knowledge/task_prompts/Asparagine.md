# Experimental Protocol Drafting Task: Asparagine, without specified stereochemistry — Pathway P1

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Asparagine, without specified stereochemistry** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P1
- **Name:** Delivered nitriles through the aminodinitrile core
- **Description:** Boundary feedstocks are cyanoacetylene, HCN, ammonia and water. This is the most directly literature-anchored mechanistic family. The hydrolysis edge retains the experimentally supported aggregate transformation without inventing a proven sequence of positional hydrolysis intermediates. Product retention must be evaluated against rxn_012.
- **Critic confidence for this pathway:** 0.87
- **Key intermediates:** 3-Aminoacrylonitrile (C3H4N2), 2-Aminosuccinonitrile (C4H5N3)

Reaction sequence:

1. `rxn_004` **Ammonia addition to cyanoacetylene** [Surface]: Cyanoacetylene (C3HN) + Ammonia (NH3) → 3-Aminoacrylonitrile (C3H4N2)
2. `rxn_005` **HCN addition to the aminoacrylonitrile system** [Surface]: 3-Aminoacrylonitrile (C3H4N2) + HCN (CHN) → 2-Aminosuccinonitrile (C4H5N3)
3. `rxn_006` **Partial aminodinitrile hydrolysis to the correct Asn regioisomer** [Surface]: 2-Aminosuccinonitrile (C4H5N3) + Water (H2O) → Asparagine (C4H8N2O3) + Ammonia (NH3)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_004 | Cyanoacetylene | prop-2-ynenitrile | C3HN | hub_intermediate | Surface | `InChI=1S/C3HN/c1-2-3-4/h1H` |
| mol_002 | Ammonia | azane | NH3 | hub_intermediate | Surface | `InChI=1S/H3N/h1H3` |
| mol_005 | 3-Aminoacrylonitrile | 3-aminoprop-2-enenitrile | C3H4N2 | intermediate | Surface | `InChI=1S/C3H4N2/c4-2-1-3-5/h1-2H,4H2/b2-1+` |
| mol_003 | HCN | hydrogen cyanide | CHN | hub_intermediate | Surface | `InChI=1S/CHN/c1-2/h1H` |
| mol_006 | 2-Aminosuccinonitrile | 2-aminobutanedinitrile | C4H5N3 | intermediate | Surface | `InChI=1S/C4H5N3/c5-2-1-4(7)3-6/h4H,1,7H2` |
| mol_001 | Water | oxidane | H2O | starting | — | `InChI=1S/H2O/h1H2` |
| mol_007 | Asparagine | 2,4-diamino-4-oxobutanoic acid | C4H8N2O3 | target | Surface | `InChI=1S/C4H8N2O3/c5-2(4(8)9)1-3(6)7/h2H,1,5H2,(H2,6,7)(H,8,9)/t2-/m0/s1` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_004`: Ammonia addition to cyanoacetylene

- **Inputs:** Cyanoacetylene (C3HN), Ammonia (NH3)
- **Outputs:** 3-Aminoacrylonitrile (C3H4N2)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-320 K, proposed aqueous screening range
- **Pressure:** Approximately 1 bar
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Proposed initial conditions: pH 8.5-9.5, 1-50 mM cyanoacetylene and 10-200 mM total ammonia/ammonium; sample over 1 hour to 7 days. These concentrations, pH values and sampling times are experimental design ranges, not reported optimum conditions. Use low-gas-exchange, optically sheltered pores after atmospheric delivery; monitor volatilization and competing oligomerization.
- **Mechanism:** Atom balance: C3HN + NH3 -> C3H4N2. Nucleophilic ammonia addition to the activated alkyne, followed by proton transfer, gives NC-CH=CH-NH2. No specific alkene stereochemistry is asserted.
- **Reasoning / literature basis:** This addition is part of the cyanoacetylene/ammonia/HCN sequence proposed by Sanchez, Ferris and Orgel (1966) and summarized by Lemmon (1970). The supplied evidence supports the overall Asn-producing chemistry more strongly than the isolation, yield and kinetics of every intermediate. Ammonia is a reactant, not an added mineral catalyst. The proposed numerical window requires testing because dilute open water may lose the reagents faster than productive chemistry consumes them.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Cyanoacetylene (C3HN), 1 Ammonia (NH3), 1 3-Aminoacrylonitrile (C3H4N2)
- **Critic score for this reaction:** 0.92

### Step 2 — `rxn_005`: HCN addition to the aminoacrylonitrile system

- **Inputs:** 3-Aminoacrylonitrile (C3H4N2), HCN (CHN)
- **Outputs:** 2-Aminosuccinonitrile (C4H5N3)
- **Environment:** Surface
- **Agents / energy sources:** —
- **Temperature:** 300-320 K, proposed aqueous screening range
- **Pressure:** Approximately 1 bar
- **Catalyst:** —
- **Aqueous:** True
- **Other conditions:** Proposed initial pH 8.0-9.5 with 1-50 mM aminoacrylonitrile and 1-100 mM total HCN/cyanide; sample over 1 hour to 7 days. These are unvalidated screening conditions. Retain the solution in sheltered low-gas-exchange pores and quantify cyanide loss and oligomer formation. No enantioselective agent is assumed.
- **Mechanism:** Atom balance: C3H4N2 + HCN -> C4H5N3. Enamine-imine interconversion permits cyanide addition to an imine/iminium-like carbon and proton transfer, giving NC-CH2-CH(NH2)-CN. The chiral center is formed without a demonstrated stereochemical preference.
- **Reasoning / literature basis:** The aminodinitrile is the proposed recognizable precursor in the Sanchez, Ferris and Orgel (1966) sequence as discussed by Lemmon (1970). The cited evidence does not establish an independently optimized rate law or stereoselective synthesis for this edge. Co-location of HCN with the aminoacrylonitrile and competition from HCN oligomer chemistry are substantive requirements, not consequences of assigning both reactions to Surface.
- **RDKit balance check:** balanced_as_written; coefficients: 1 3-Aminoacrylonitrile (C3H4N2), 1 HCN (CHN), 1 2-Aminosuccinonitrile (C4H5N3)
- **Critic score for this reaction:** 0.88

### Step 3 — `rxn_006`: Partial aminodinitrile hydrolysis to the correct Asn regioisomer

- **Inputs:** 2-Aminosuccinonitrile (C4H5N3), Water (H2O)
- **Outputs:** Asparagine (C4H8N2O3), Ammonia (NH3)
- **Environment:** Surface
- **Agents / energy sources:** ['Hydronium as a general-acid catalyst in volcanically acidified water']
- **Temperature:** 323-353 K during proposed hydrolysis screening; prompt cooling to 300-310 K afterward
- **Pressure:** Approximately 1 bar
- **Catalyst:** Aqueous hydronium; no mineral catalyst assumed
- **Aqueous:** True
- **Other conditions:** Proposed initial screen: 1-20 mM aminodinitrile, pH 2.0-3.0, with samples at 0.25, 1, 6, 24 and 72 hours. Volcanic HCl-bearing water is a possible anoxic acidity source. Record pH drift as ammonia is released. These are not published optimum conditions. Measure dinitrile, both monoamide regioisomers, Asn and Asp; transfer into cooler pH 5.5-7.0 water only if an Asn maximum is observed. Residence time must be determined experimentally.
- **Mechanism:** Atom balance: C4H5N3 + 3 H2O -> C4H8N2O3 + NH3. The nitrile adjacent to the amino-bearing carbon must reach the carboxylic-acid state, while the remote nitrile stops at the carboxamide state, producing HOOC-CH(NH2)-CH2-CONH2. This is an aggregate hydrolysis edge; it does not assert a uniquely established hydration order or isolated sequence of amide intermediates.
- **Reasoning / literature basis:** Sanchez, Ferris and Orgel (1966), summarized by Lemmon (1970), support Asn/Asp production through this precursor family; the historical approximately 10% figure is not a demonstrated isolated Asn yield for the proposed conditions. The key unresolved issues are positional selectivity and interception before deamidation. Glavin et al. (2024) motivate prompt cooling and avoidance of prolonged hot-water exposure. For kinetic evaluation, an explicitly provisional model is d[D]/dt = -kf[D] and d[Asn]/dt = phi*kf[D] - kloss[Asn], where phi includes correct-regioisomer selectivity. kf, phi and kloss must be measured; no favorable values are assumed.
- **RDKit balance check:** balanceable; coefficients: 1 2-Aminosuccinonitrile (C4H5N3), 3 Water (H2O), 1 Asparagine (C4H8N2O3), 1 Ammonia (NH3)
  - element delta: {'H': -4, 'O': -2}
- **Critic score for this reaction:** 0.86

### Side reactions referenced above (context only, NOT protocol steps)

These competing or side reactions are mentioned in the text above. Do not write protocols for them, but plan controls and analytics to detect or suppress them.

- `rxn_012` **Competing Asn deamidation to aspartic acid**: Asparagine (C4H8N2O3) + Water (H2O) → Aspartic acid (C4H7NO4) + Ammonia (NH3)

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.89
- Pathway coherence: 0.92
- Environmental progression: 0.77
- Target achievement: 0.89
- Overall confidence: 0.87

**Feedback:** This is the strongest mechanistically supported route, consistent with Sanchez, Ferris and Orgel (1966) and Lemmon (1970). The network correctly specifies Asn connectivity. The reversed monoamide drawn in the supplied research summary is not Asn and should not be treated as structural evidence. The remaining bottleneck is establishing the hydrolysis window that produces the correct monoamide before further conversion to Asp.

**Reactions flagged as problematic:** `rxn_006`

**Critic suggestions:**
- Provide temperature, pH, concentration and reaction-time records for the addition and hydrolysis stages, distinguishing reported conditions from proposed screening conditions.
- Verify the hydrolysis product against authentic Asn and the reversed monoamide, and measure time-resolved dinitrile, Asn and Asp concentrations.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Ferris and Orgel (1966)**
  - Context from our literature review: "The most chemically explicit prebiotic route remains the work of **Sanchez, Ferris, and Orgel (1966, *Science*)**, later summarized quantitatively by **Richard M. Lemmon (1970, *Chemical Reviews*)**."
  - Context from our literature review: "Sanchez, Ferris & Orgel, 1966, *Science*; summarized by Lemmon, 1970, *Chemical Reviews* | HCCCN + NH₃ + HCN + H₂O | Aqueous nitrile chemistry; cyanoacetylene itself generated in reduced-gas irradiation/discharge chemistry | No mineral catalyst required in the reported Asn-forming sequence | Asn and Asp reported at roughly 10% scale in contemporary review; mechanistic sequence proposed through aminodinitrile | Requires simultaneous HCCCN/HCN/NH₃; partial hydrolysis must stop before Asn → Asp citeturn421882view0"
- **Glavin et al. (2024)**
  - Context from our literature review: "Glavin et al. (2024, *Meteoritics & Planetary Science*) detected Asn above blank in two room-temperature Murchison extracts at 0.19 and 0.30 nmol g⁻¹. The result establishes that Asn can occur in extraterrestrial organic matter, although it does not by itself distinguish parent-body synthesis from complex precursor hydrolysis or another extraterrestrial mechanism. citeturn130339view6 Bizzarri et al.’s 2026 proton/meteorite experiment independently shows that Asn can be produced in a meteoritic-mineral/high-energy-particle reaction network."
  - Context from our literature review: "Glavin and co-workers’ 2024 analysis of the Murchison meteorite detected Asn at only 0.19 ± 0.01 and 0.30 ± 0.03 nmol g⁻¹ in two room-temperature water extracts and emphasized that Asn is labile in hot water, undergoing deamidation through succinimide and subsequent hydrolysis to aspartate/isoaspartate in a temperature- and pH-dependent fashion."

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Asparagine_20261105_223245_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
