# Experimental Protocol Drafting Task: Tyrosine — Pathway P1

## A. Overview

- Target: tyrosine (racemic).
- Pathway: one step. Supplied 4-hydroxyphenylpyruvic acid undergoes reductive amination by freshly precipitated FeS, consumed as a reductant. Formal pyrite-forming closure (bookkeeping, not measured endpoints):
  $$\text{C}_9\text{H}_8\text{O}_4 + \text{NH}_3 + 2\,\text{FeS} + 2\,\text{H}^+ \rightarrow \text{C}_9\text{H}_{11}\text{NO}_3 + \text{H}_2\text{O} + \text{FeS}_2 + \text{Fe}^{2+}$$
- Expected outcome (task notes, **not verified here**): ~58 mol% tyrosine under one standard FeS condition (Huber & Wächtershäuser 2003).

## B. Protocol

### Step 1 — fresh-FeS reductive amination of 4-hydroxyphenylpyruvate
- Reagents and materials: 4-hydroxyphenylpyruvic acid; ammonium/ammonia buffer; FeS freshly precipitated from an Fe(II) salt and $\text{Na}_2\text{S}$ under anoxia (use wet; do not dry or age); deoxygenated water.
- Benchmark quantities (task notes, **not verified here**): **10 mM keto acid, nominally 0.2 M fresh FeS, 1.5 M total ammonia/ammonium, pH ≈ 9.1**.
- Conditions (task notes, **not verified here**): **348 K (75 °C), 17 h**, ~1 atm, deoxygenated; avoid excess dissolved sulfide and added salinity.
- Equipment: sealed glass vials prepared in a glovebox; heating block.
- Procedure:
  1. Precipitate FeS anoxically; wash once with deoxygenated water.
  2. Add the keto acid in ammonium buffer; check pH 9.1.
  3. Seal and heat 17 h at 75 °C.
  4. Cool to 300–310 K within 60 s **[EXTRAPOLATED]** (the task's proposed quench), then centrifuge and filter.
- Analytical characterisation: LC-MS or HPLC-FLD against authentic tyrosine; also measure 4-hydroxyphenyllactic acid (carbonyl-reduction by-product **[EXTRAPOLATED]**). Characterise the spent solid (XRD/Raman for pyrite versus mackinawite/greigite).
- Recovery test: hold the product solution at the proposed storage temperature and sample over time, since Aubrey et al. (2009) show amino acids decompose substantially during prolonged heating.
- Safety: sulfide in sealed hot vessels; $\text{H}_2\text{S}$ on opening; concentrated ammonia.

## C. Consolidated materials and equipment list
- Reagents: 4-hydroxyphenylpyruvic acid, Fe(II) salt, $\text{Na}_2\text{S}$, ammonia/ammonium buffer.
- Equipment: glovebox, sealed vials, 75 °C heating block, rapid-cooling bath, centrifuge, LC-MS, XRD/Raman.

## D. Controls
- No FeS; aged/dried FeS; no ammonia.
- Authentic tyrosine standard; $^{15}\text{N}$-ammonium **[EXTRAPOLATED]**.
- Fe and S mass balance to test whether pyrite actually forms.

## E. Gaps and uncertainties
- **All benchmark numbers (58 mol%, 10 mM, 0.2 M FeS, 1.5 M ammonia, pH 9.1, 348 K, 17 h) could not be checked**: the source has no indexed abstract and its full text was not accessible.
- 4-Hydroxyphenylpyruvate is supplied; no prebiotic source is part of this pathway.
- 1.5 M ammonia is far above plausible environmental levels.
- Aubrey et al. (2009) found that amino acids form only in small amounts at ~125–175 °C even from concentrated reduced precursors, that yields fall by orders of magnitude with a 10-fold concentration drop, and that products decompose significantly within ~1 week. These are motivation for measuring recovery, not degradation constants for this 75 °C system.

---
Source network basis: [../knowledge/task_prompts/Tyrosine.md](../knowledge/task_prompts/Tyrosine.md) (pathway P1, critic confidence 0.89).

## F. Source review (checked 2026-11-11)

- Literature search: [../knowledge/molecule_bibliographies/tyrosine_sources.md](../knowledge/molecule_bibliographies/tyrosine_sources.md) lists the **31** records (OpenAlex + Europe PMC) whose title or abstract mentions tyrosine together with an origin-of-life term. That is fewer than 100. It includes Friedmann & Miller 1969, "Phenylalanine and tyrosine synthesis under primitive earth conditions" (*Science*), an alternative route not used here.
- Huber & Wächtershäuser 2003, *Tetrahedron Lett.* 44:1695–1697, https://doi.org/10.1016/s0040-4039(02)02863-0 — **existence confirmed (Crossref); content not checked**. All Step 1 numbers depend on it.
- **Corrected citation:** the task index lists "Cleaves and Bada (2009)". The paper described is Aubrey, Cleaves & Bada 2009, "The role of submarine hydrothermal systems in the synthesis of amino acids", *Orig. Life Evol. Biosph.* 39:91–108, https://doi.org/10.1007/s11084-008-9153-2 — **confirmed at abstract level** (125–175 °C; 10-fold concentration drop → orders-of-magnitude lower yields; decomposition after ~1 week).
