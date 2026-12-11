# Experimental Protocol Drafting Task: Methionine — Pathway P2

## A. Overview

- Target: racemic methionine, $\text{CH}_3\text{S–CH}_2\text{CH}_2\text{–CH(NH}_2\text{)–COOH}$.
- Pathway (seven steps):
  1–2. `rxn_001`, `rxn_003` — electrical discharge in a reducing gas mixture supplies HCN and acrolein (lumped, not elementary reactions).
  3. `rxn_008` $\text{CH}_2\text{=CH–CHO} + \text{CH}_3\text{SH} \rightarrow \text{CH}_3\text{S–CH}_2\text{CH}_2\text{–CHO}$ (methional)
  4–5. `rxn_009`, `rxn_010` — Strecker: methional + $\text{NH}_3$ → imine; + HCN → methionine aminonitrile
  6–7. `rxn_011`, `rxn_012` — acid hydration to methioninamide, then hydrolysis to methionine — **proposed, not validated**
- Expected outcome: methionine forms in discharge experiments with $\text{H}_2\text{S}$ or $\text{CH}_3\text{SH}$, and acrolein is a discharge product proposed as the intermediate (Van Trump & Miller 1972). Parker et al. (2011) found **racemic methionine** in Miller's 1958 $\text{H}_2\text{S}$ discharge residues; they could not calculate absolute yields. The ~3 × 10$^{-3}$ methionine/glycine ratio and the ~6% yield from methional (Barger & Weichselbaum 1931) in the task notes were **not checked**.

## B. Protocol

### Steps 1–2 — discharge supply of HCN and acrolein
- Reagents: $\text{CH}_4$, $\text{NH}_3$, $\text{H}_2\text{S}$, $\text{CO}_2$, water; for this pathway, $\text{CH}_3\text{SH}$ supplied directly.
- Benchmark gas mix (published, Miller 1958 experiment re-analysed by Parker et al. 2011): **300 mL water; $\text{CH}_4$ 258 mmHg, $\text{CO}_2$ 87 mmHg, $\text{H}_2\text{S}$ 100 mmHg, $\text{NH}_3$ 250 mmHg**, classic two-chamber Miller apparatus.
- $\text{CH}_3\text{SH}$ variant: Van Trump & Miller (1972) used $\text{CH}_4$, $\text{N}_2$, $\text{NH}_3$, $\text{H}_2\text{O}$ and $\text{CH}_3\text{SH}$; partial pressures were not available **[EXTRAPOLATED: replace $\text{H}_2\text{S}$ with $\text{CH}_3\text{SH}$ at 100 mmHg and $\text{CO}_2$ with $\text{N}_2$]**.
- Conditions: spark discharge; bulk water 300–330 K **[EXTRAPOLATED]**; run duration not extracted **[EXTRAPOLATED: 7 days]**.
- Analysis: acrolein by DNPH derivatisation/HPLC; HCN by colorimetry or ion-selective electrode; methionine by OPA/NAC derivatisation with HPLC-FD and LC-ToF-MS (the Parker et al. methods).

### Steps 3–5 — methional and Strecker chemistry (laboratory benchmark)
- Reagents: acrolein; $\text{CH}_3\text{SH}$ (or NaSMe); $\text{NH}_4\text{Cl}$/$\text{NH}_3$; NaCN.
- Conditions **[EXTRAPOLATED]**: anoxic water, pH 7.5–9 (Michael addition) then pH 8–9.2 with ammonia and cyanide (Strecker), 300–330 K, dark, sealed. Barger & Coyne (1928) established the methional → methionine Strecker route; their exact conditions were not extracted.
- Analysis: GC-MS for methional; LC-MS for the aminonitrile.

### Steps 6–7 — acid hydrolysis (`rxn_011`, `rxn_012`)
- Conditions **[EXTRAPOLATED, proposed in the task]**: pH 1–2, 350–370 K, sustained aqueous contact; sample over hours to weeks; then cool.
- Analysis: time-resolved aminonitrile, methioninamide, methionine and methionine sulfoxide; chiral analysis.
- Separate in-environment formation from analytical hydrolysis by analysing each sample with and without a standard 6 M HCl workup **[EXTRAPOLATED]**.

- Safety (all steps): **acrolein is highly toxic and lachrymatory; methanethiol and $\text{H}_2\text{S}$ are toxic and flammable; HCN**; high-voltage discharge in flammable gas. Use gas detection and a dedicated enclosure.

## C. Consolidated materials and equipment list
- Reagents: $\text{CH}_4$, $\text{NH}_3$, $\text{N}_2$, $\text{CO}_2$, $\text{H}_2\text{S}$, $\text{CH}_3\text{SH}$, acrolein, NaCN, $\text{NH}_4\text{Cl}$, HCl, OPA/NAC.
- Equipment: Miller two-chamber apparatus with spark source, gas manifold, sealed vials, HPLC-FD, LC-ToF-MS, GC-MS.

## D. Controls
- No-discharge blank; no-$\text{CH}_3\text{SH}$ run.
- Procedural blanks through the full analytical workup (as in Parker et al. 2011).
- $^{13}\text{CH}_3\text{SH}$ or $^{34}\text{S}$ labelling **[EXTRAPOLATED]** to confirm sulfur provenance.
- Authentic methionine, methional and methionine sulfoxide standards.

## E. Gaps and uncertainties
- Steps 6–7 (mild environmental hydrolysis) have no experimental precedent and are the main bottleneck.
- The methionine/glycine ratio, the 6% methional-based yield and Barger & Coyne's conditions were not checked.
- A locally reducing $\text{CH}_4$/$\text{NH}_3$ plume with a supply of $\text{CH}_3\text{SH}$ is a boundary assumption.

---
Source network basis: [../knowledge/task_prompts/Methionine.md](../knowledge/task_prompts/Methionine.md) (pathway P2, critic confidence 0.85).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/methionine_sources.md](../knowledge/molecule_bibliographies/methionine_sources.md) lists the **36** records (OpenAlex + Europe PMC) whose title or abstract mentions methionine together with an origin-of-life term. That is fewer than 100.
- Van Trump & Miller 1972, "Prebiotic synthesis of methionine", *Science* 178:859–860, https://doi.org/10.1126/science.178.4063.859 — **confirmed at abstract level**.
- Parker et al. 2011, *Orig. Life Evol. Biosph.* 41:201–212, https://doi.org/10.1007/s11084-010-9228-8 — **checked against open-access full text**. Confirmed: gas mix and 300 mL water; racemic methionine; absolute yields not calculable; ratios relative to glycine are in Fig. 2 (image, **not extracted**).
- Barger & Coyne 1928, "The amino-acid methionine; constitution and synthesis", *Biochem. J.* 22:1417–1425, https://doi.org/10.1042/bj0221417 — existence confirmed; full text not retrievable.
- Barger & Weichselbaum 1931, "A new synthesis of methionine", *Biochem. J.* 25:997–1000, https://doi.org/10.1042/bj0250997 — existence confirmed; the ~6% figure not checked.
