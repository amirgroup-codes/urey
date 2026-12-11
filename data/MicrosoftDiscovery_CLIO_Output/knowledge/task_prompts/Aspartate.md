# Experimental Protocol Drafting Task: Aspartate, stereochemically unspecified — Pathway P1

## 1. Role and goal

You are an expert experimental chemist specialising in prebiotic and origins-of-life chemistry. An upstream multi-agent system (a synthesis-network agent plus a critic agent) proposed several candidate prebiotic pathways to **Aspartate, stereochemically unspecified** and ranked them; the pathway below is the one the critic ranked best. Your job is to **draft a precise, executable laboratory protocol for this pathway only**, by searching the internet and the primary literature (journal articles, supplementary information, experimental sections).

Rules:
- Restrict yourself to the reactions listed below, in the given order. Do **not** propose alternative routes, extra steps or different feedstocks, except for the minimum needed to make a step work (e.g. a buffer, a quench, a workup). Flag any such addition explicitly.
- Base every quantitative parameter (concentration, stoichiometry, pH, temperature, time, wavelength/dose, mineral loading, yield) on a cited source. Give a DOI or URL for each.
- If the literature does not give a parameter, propose a value and mark it **[EXTRAPOLATED]** with a one-line justification.
- If a step has no experimental precedent, say so plainly instead of inventing one.

## 2. Pathway overview

- **Pathway ID:** P1
- **Name:** FeS–Fe(0) reductive amination
- **Description:** Supplied oxaloacetate and ammonia are converted directly to aspartate by preactivated FeS containing consumed Fe(0). The reported 64% conversion applies to the specified laboratory benchmark, not to a complete environmental synthesis.
- **Critic confidence for this pathway:** 0.9
- **Key intermediates:** Oxaloacetic acid; oxaloacetate reference form (C4H4O5)

Reaction sequence:

1. `rxn_001` **Oxaloacetate reductive amination by partially electroreduced FeS containing Fe(0)** [Biochemical]: Oxaloacetic acid; oxaloacetate reference form (C4H4O5) + Ammonia (NH3) + Metallic iron (Fe) + Proton; buffer-exchange reference species (H+) → Aspartate (C4H6NO4^-) + Ferrous ion (Fe^2+) + Water (H2O)

## 3. Molecules involved

| ID | Common name | IUPAC name | Formula | Role | Environment formed | InChI |
|---|---|---|---|---|---|---|
| mol_004 | Oxaloacetic acid; oxaloacetate reference form | 2-Oxobutanedioic acid | C4H4O5 | starting | — | `InChI=1S/C4H4O5/c5-2(4(8)9)1-3(6)7/h1H2,(H,6,7)(H,8,9)` |
| mol_002 | Ammonia | Ammonia | NH3 | starting | — | `InChI=1S/H3N/h1H3` |
| mol_005 | Metallic iron | Iron | Fe | starting | — | `InChI=1S/Fe` |
| mol_007 | Proton; buffer-exchange reference species | Hydrogen(1+) | H+ | starting | — | `InChI=1S/p+1` |
| mol_019 | Aspartate | 2-Azaniumylbutanedioate | C4H6NO4^- | target | Biochemical | `InChI=1S/C4H7NO4/c5-2(4(8)9)1-3(6)7/h2H,1,5H2,(H,6,7)(H,8,9)/t2-/m0/s1` |
| mol_006 | Ferrous ion | Iron(2+) | Fe^2+ | intermediate | Biochemical | `InChI=1S/Fe/q+2` |
| mol_001 | Water | Water | H2O | starting | — | `InChI=1S/H2O/h1H2` |

## 4. Reaction-by-reaction details (as proposed by the upstream agent)

### Step 1 — `rxn_001`: Oxaloacetate reductive amination by partially electroreduced FeS containing Fe(0)

- **Inputs:** Oxaloacetic acid; oxaloacetate reference form (C4H4O5), Ammonia (NH3), Metallic iron (Fe), Proton; buffer-exchange reference species (H+)
- **Outputs:** Aspartate (C4H6NO4^-), Ferrous ion (Fe^2+), Water (H2O)
- **Environment:** Biochemical
- **Agents / energy sources:** ['Partially electroreduced FeS scaffold containing nanoscopic Fe(0); Fe(0) is a consumed reductant']
- **Temperature:** 296–298 K
- **Pressure:** Approximately 1 atm under an inert atmosphere
- **Catalyst:** FeS-supported electron-transfer interface; not untreated FeS
- **Aqueous:** True
- **Other conditions:** Reported benchmark: 5 mM oxaloacetate, 0.5 M ammonia, pH 9.6, 48 h. The active solid was prepared separately at −0.7 V versus SHE for seven days; amination proceeded without continued electrolysis. Use a cool, anoxic mineral-interface compartment and freshly supplied oxaloacetate. Do not expose this compartment to cyanide or assume that bulk-ocean ammonia reaches the experimental concentration. Fe(II) may become sorbed or precipitated rather than remain freely dissolved.
- **Mechanism:** Oxaloacetate and ammonia form an imine/iminium ensemble. Oxidation of embedded Fe(0) supplies the two-electron reduction that produces the amino-acid skeleton. The sulfide interface facilitates adsorption and electron transfer.
- **Reasoning / literature basis:** Kitadai et al. (2019) reported 64% aspartate under these substrate, pH, temperature and residence-time conditions. This is an experimental precursor-conversion yield, not an environmental yield. Ordinary FeS was much less effective, so the specified reduction state is essential. The authors did not obtain organic feedstocks directly from CO2 with this material under their tested conditions. Natural generation of the active surface, sufficient ammonia concentration and competition with rxn_014 remain independent requirements.
- **RDKit balance check:** balanced_as_written; coefficients: 1 Oxaloacetic acid; oxaloacetate reference form (C4H4O5), 1 Ammonia (NH3), 1 Metallic iron (Fe), 1 Proton; buffer-exchange reference species (H+), 1 Aspartate (C4H6NO4^-), 1 Ferrous ion (Fe^2+), 1 Water (H2O)
- **Critic score for this reaction:** 0.96

### Side reactions referenced above (context only, NOT protocol steps)

These competing or side reactions are mentioned in the text above. Do not write protocols for them, but plan controls and analytics to detect or suppress them.

- `rxn_014` **Competing oxaloacetate decarboxylation**: Oxaloacetic acid; oxaloacetate reference form (C4H4O5) → Pyruvic acid; pyruvate reference form (C3H4O3) + Carbon dioxide (CO2)

## 5. Critic assessment of this pathway

- Chemical feasibility: 0.96
- Pathway coherence: 0.97
- Environmental progression: 0.72
- Target achievement: 0.96
- Overall confidence: 0.9

**Feedback:** Kitadai et al. (2019, Science Advances) directly support OAA-to-Asp conversion with partially electroreduced FeS containing Fe(0). The equation correctly treats metallic iron as a consumed reductant. The reported 64% Asp yield is strong evidence for this transformation, but the submitted reaction does not specify the conditions or preparation needed to reproduce that result. The declared OAA inventory is consistent with the stated precursor-to-target scope.

**Critic suggestions:**
- Attach the published benchmark conditions to the reaction record if intended: 5 mM OAA, 0.5 M ammonia, pH 9.6, 23–25 °C and 48 hours.
- Document the FeS–Fe(0) material loading and preparation, including the reported electroreduction at approximately −0.7 V versus SHE for seven days. Distinguish this demonstrated preparation from any proposed environmental generation mechanism.
- Compare Asp formation with rxn_014 under the actual chosen conditions before making productivity claims.

Your protocol must explicitly address each flagged reaction and each suggestion above, either by resolving it with literature-backed parameters or by stating why it cannot be resolved.

## 6. Literature already cited by our system for this pathway

The upstream agent already grounds this pathway in the papers below. **Start from these:** retrieve each one (including its supplementary information), and take reagent amounts, concentrations, pH, irradiation settings, temperatures, times, workup and analytical methods from their experimental sections. You may add any other primary sources you find, but cite them too.

- **Kitadai et al. (2019)**
  - Context from our literature review: "Norio Kitadai, Ryuhei Nakamura, Masahiro Yamamoto, Ken Takai, Naohiro Yoshida, and Yoshi Oono (2019), “Metals likely promoted protometabolism in early ocean alkaline hydrothermal systems,” *Science Advances* **5**, eaav7848, reported the highest clearly quantified direct OAA→Asp result discussed here: **64% Asp with electroreduced FeS–Fe⁰**. citeturn238353search1turn135429view1"
  - Context from our literature review: "The strongest **direct, quantified conversion of an immediate Asp precursor** reported under comparatively mild conditions is presently the reductive amination of oxaloacetate (OAA) with ammonia by partially electroreduced FeS: Norio Kitadai, Ryuhei Nakamura, Masahiro Yamamoto, Ken Takai, Naohiro Yoshida, and Yoshi Oono reported **64% Asp yield from OAA** at 23–25 °C and pH 9.6 using an FeS–Fe⁰ assemblage in *Science Advances* (2019)."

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
<sub>Source network: `outputs_inchi_corrected/gpt6_xhigh_azure/network_Aspartate_20261105_235306_deep_research_gpt6_run1.json` · pathway selected by critic best_pathway_id.</sub>
