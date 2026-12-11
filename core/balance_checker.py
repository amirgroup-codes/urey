"""
Deterministic atom and charge balance checking for synthesis networks.

Reactions in a SynthesisNetwork list molecule IDs without stoichiometric
coefficients, so each reaction is checked for whether *some* positive integer
coefficients conserve every element and net charge. Molecule composition comes
from RDKit (via the InChI) when available, otherwise from the stated formula.
"""
import re
from collections import Counter
from typing import Dict, List, Optional, Tuple

import numpy as np
from rdkit import Chem, RDLogger
from scipy.optimize import Bounds, LinearConstraint, milp

from models.pathway_schemas import (
    BalanceCheckSummary,
    ReactionBalance,
    SynthesisNetwork,
)

RDLogger.DisableLog("rdApp.*")

MAX_COEFFICIENT = 24  # Upper bound on inferred stoichiometric coefficients
_PERIODIC_TABLE = Chem.GetPeriodicTable()

# Small species commonly omitted from LLM-written reactions (name, formula)
_HINT_SPECIES = [
    ("H2O", "H2O"), ("H2", "H2"), ("NH3", "H3N"), ("CO2", "CO2"), ("CO", "CO"),
    ("HCN", "CHN"), ("H2S", "H2S"), ("S8", "S8"), ("O2", "O2"), ("H+", "H+"),
]

Composition = Tuple[Counter, int]  # (element counts, net charge)


def _is_element(symbol: str) -> bool:
    try:
        return _PERIODIC_TABLE.GetAtomicNumber(symbol) > 0
    except Exception:
        return False


def _parse_group(text: str) -> Counter:
    """Parse a charge-free formula fragment, supporting nested parentheses."""
    counts: Counter = Counter()
    stack = [counts]
    pos = 0
    token = re.compile(r"([A-Z][a-z]?)(\d*)|(\()|(\))(\d*)")
    while pos < len(text):
        m = token.match(text, pos)
        if not m:
            raise ValueError(f"Unparsable formula fragment: {text[pos:]!r}")
        if m.group(1):
            if not _is_element(m.group(1)):
                raise ValueError(f"Unknown element {m.group(1)!r}")
            stack[-1][m.group(1)] += int(m.group(2) or 1)
        elif m.group(3):
            stack.append(Counter())
        else:
            if len(stack) == 1:
                raise ValueError("Unbalanced parentheses")
            inner = stack.pop()
            mult = int(m.group(5) or 1)
            for el, n in inner.items():
                stack[-1][el] += n * mult
        pos = m.end()
    if len(stack) != 1:
        raise ValueError("Unbalanced parentheses")
    return counts


def parse_formula(formula: str) -> Composition:
    """
    Parse a chemical formula into element counts and net charge.

    Handles e.g. 'C6H14N4O2', 'NH4+', 'HPO4^2-', '[PO4]3-', 'CuSO4·5H2O'.
    """
    text = (formula or "").strip()
    if not text:
        raise ValueError("Empty formula")

    # Digits count as charge magnitude only after an explicit separator
    # ('^', ']', whitespace, or inside '(2-)'); 'NH4+' is NH4 with charge +1.
    charge = 0
    m = (re.search(r"(?:\^|(?<=\])|\s)(\d*)([+-]+)$", text)
         or re.search(r"\((\d*)([+-]+)\)$", text)
         or re.search(r"()([+-]+)$", text))
    if m:
        signs = m.group(2)
        if len(set(signs)) > 1 or (m.group(1) and len(signs) > 1):
            raise ValueError(f"Ambiguous charge in {formula!r}")
        magnitude = int(m.group(1)) if m.group(1) else len(signs)
        charge = magnitude if signs[0] == "+" else -magnitude
        text = text[:m.start()]
    text = re.sub(r"\s+", "", text).replace("[", "(").replace("]", ")")

    counts: Counter = Counter()
    for part in re.split(r"[·•*.]", text):
        if not part:
            continue
        mm = re.match(r"(\d+)(.*)", part)
        mult, body = (int(mm.group(1)), mm.group(2)) if mm else (1, part)
        for el, n in _parse_group(body).items():
            counts[el] += n * mult
    if not counts:
        raise ValueError(f"No atoms in {formula!r}")
    return counts, charge


def composition_from_inchi(inchi: str) -> Composition:
    """Element counts (including implicit H) and formal charge via RDKit."""
    mol = Chem.MolFromInchi(inchi)
    if mol is None:
        raise ValueError("RDKit could not parse InChI")
    mol = Chem.AddHs(mol)
    counts = Counter(atom.GetSymbol() for atom in mol.GetAtoms())
    return counts, Chem.GetFormalCharge(mol)


def _fmt_counts(counts: Dict[str, int]) -> str:
    return ", ".join(f"{el}{n:+d}" for el, n in sorted(counts.items()))


def _solve_coefficients(compositions: List[Composition], signs: List[int]) -> Optional[List[int]]:
    """Smallest positive integer coefficients conserving atoms and charge, or None."""
    elements = sorted({el for counts, _ in compositions for el in counts})
    rows = [[s * counts.get(el, 0) for (counts, _), s in zip(compositions, signs)] for el in elements]
    rows.append([s * charge for (_, charge), s in zip(compositions, signs)])
    a = np.array(rows, dtype=float)
    n = len(compositions)
    res = milp(
        c=np.ones(n),
        constraints=LinearConstraint(a, 0, 0),
        integrality=np.ones(n),
        bounds=Bounds(1, MAX_COEFFICIENT),
    )
    if not res.success:
        return None
    return [int(round(x)) for x in res.x]


def check_reaction(
    reaction_id: str,
    inputs: List[Tuple[str, Composition]],
    outputs: List[Tuple[str, Composition]],
) -> ReactionBalance:
    """Check one reaction given (molecule_id, composition) for each side."""
    species = inputs + outputs
    comps = [c for _, c in species]
    signs = [1] * len(inputs) + [-1] * len(outputs)

    delta: Counter = Counter()
    charge_delta = 0
    for (counts, charge), s in zip(comps, signs):
        for el, n in counts.items():
            delta[el] += s * n
        charge_delta += s * charge
    element_delta = {el: n for el, n in delta.items() if n != 0}

    if not element_delta and charge_delta == 0:
        return ReactionBalance(
            reaction_id=reaction_id,
            status="balanced_as_written",
            inferred_coefficients={mid: 1 for mid, _ in species},
        )

    coeffs = _solve_coefficients(comps, signs)
    if coeffs is not None:
        return ReactionBalance(
            reaction_id=reaction_id,
            status="balanceable",
            inferred_coefficients={mid: c for (mid, _), c in zip(species, coeffs)},
            element_delta=element_delta,
            charge_delta=charge_delta,
        )

    # Try adding one commonly omitted small species to either side
    fixes = []
    for name, formula in _HINT_SPECIES:
        comp = parse_formula(formula)
        for side, sign in (("reactant", 1), ("product", -1)):
            if _solve_coefficients(comps + [comp], signs + [sign]) is not None:
                fixes.append(f"{name} as {side}")
    hint = (
        "balanceable if adding: " + "; ".join(fixes[:4])
        if fixes else "no single common small species (H2O, H2, NH3, CO2, ...) fixes it"
    )
    return ReactionBalance(
        reaction_id=reaction_id,
        status="unbalanced",
        element_delta=element_delta,
        charge_delta=charge_delta,
        hint=hint,
    )


def check_network_balance(network: SynthesisNetwork) -> BalanceCheckSummary:
    """Run atom/charge balance checks over every reaction in the network."""
    compositions: Dict[str, Composition] = {}
    molecule_issues: Dict[str, str] = {}
    formula_mismatches: List[str] = []

    for mol in network.molecules:
        stated = None
        try:
            stated = parse_formula(mol.formula)
        except ValueError as e:
            molecule_issues[mol.id] = f"formula {mol.formula!r} unparsable ({e})"

        rdkit_comp = None
        if mol.inchi:
            try:
                rdkit_comp = composition_from_inchi(mol.inchi)
            except ValueError as e:
                formula_mismatches.append(f"{mol.id}: InChI could not be parsed by RDKit ({e})")

        if rdkit_comp and stated and (rdkit_comp[0] != stated[0] or rdkit_comp[1] != stated[1]):
            diff = {
                el: stated[0].get(el, 0) - rdkit_comp[0].get(el, 0)
                for el in set(stated[0]) | set(rdkit_comp[0])
                if stated[0].get(el, 0) != rdkit_comp[0].get(el, 0)
            }
            charge_note = "" if rdkit_comp[1] == stated[1] else f", charge {stated[1]} vs {rdkit_comp[1]}"
            formula_mismatches.append(
                f"{mol.id} ({mol.common_name or mol.iupac_name}): stated formula {mol.formula} "
                f"disagrees with its InChI structure (stated minus InChI: {_fmt_counts(diff)}{charge_note})"
            )

        if rdkit_comp:
            compositions[mol.id] = rdkit_comp
            molecule_issues.pop(mol.id, None)
        elif stated:
            compositions[mol.id] = stated

    results: List[ReactionBalance] = []
    for rxn in network.reactions:
        issues = []
        for mid in rxn.inputs + rxn.outputs:
            if mid not in compositions:
                issues.append(molecule_issues.get(mid, f"{mid}: unknown molecule ID"))
        if issues or not rxn.inputs or not rxn.outputs:
            if not rxn.inputs or not rxn.outputs:
                issues.append("reaction has no reactants or no products")
            results.append(ReactionBalance(reaction_id=rxn.id, status="unchecked", issues=issues))
            continue
        results.append(check_reaction(
            rxn.id,
            [(mid, compositions[mid]) for mid in rxn.inputs],
            [(mid, compositions[mid]) for mid in rxn.outputs],
        ))

    counts = Counter(r.status for r in results)
    n_ok = counts["balanced_as_written"] + counts["balanceable"]
    n_checked = n_ok + counts["unbalanced"]
    return BalanceCheckSummary(
        n_reactions=len(results),
        n_balanced_as_written=counts["balanced_as_written"],
        n_balanceable=counts["balanceable"],
        n_unbalanced=counts["unbalanced"],
        n_unchecked=counts["unchecked"],
        fraction_balanceable=(n_ok / n_checked) if n_checked else 0.0,
        formula_mismatches=formula_mismatches,
        reactions=results,
    )


def format_balance_report(summary: BalanceCheckSummary, network: SynthesisNetwork) -> str:
    """Render a balance summary as a prompt section for the critic."""
    formulas = {m.id: m.formula for m in network.molecules}

    def side(ids: List[str], coeffs: Dict[str, int]) -> str:
        return " + ".join(
            f"{coeffs[i]} {formulas.get(i, i)}" if coeffs.get(i, 1) != 1 else formulas.get(i, i)
            for i in ids
        )

    lines = [
        "\n\n=== DETERMINISTIC ATOM/CHARGE BALANCE CHECK (RDKit) ===",
        "Computed programmatically from each molecule's InChI (via RDKit) or stated formula. "
        "Reactions list no coefficients, so a reaction counts as balanced if some positive integer "
        f"coefficients (<= {MAX_COEFFICIENT}) conserve every element and net charge.",
        f"Summary: {summary.n_reactions} reactions | {summary.n_balanced_as_written} balanced as written | "
        f"{summary.n_balanceable} balanceable with coefficients | {summary.n_unbalanced} UNBALANCED | "
        f"{summary.n_unchecked} unchecked",
    ]
    rxns = {r.id: r for r in network.reactions}
    for r in summary.reactions:
        rxn = rxns[r.reaction_id]
        if r.status == "unbalanced":
            charge = f", charge {r.charge_delta:+d}" if r.charge_delta else ""
            lines.append(
                f"  - {r.reaction_id} UNBALANCED: {side(rxn.inputs, {})} -> {side(rxn.outputs, {})} | "
                f"reactants minus products: {_fmt_counts(r.element_delta)}{charge} | {r.hint}"
            )
        elif r.status == "balanceable":
            c = r.inferred_coefficients or {}
            lines.append(
                f"  - {r.reaction_id} balanceable: {side(rxn.inputs, c)} -> {side(rxn.outputs, c)}"
            )
        elif r.status == "unchecked":
            lines.append(f"  - {r.reaction_id} unchecked: {'; '.join(r.issues)}")
    if summary.formula_mismatches:
        lines.append("Formula/structure inconsistencies:")
        lines.extend(f"  - {m}" for m in summary.formula_mismatches)
    lines.append(
        "Treat this check as ground truth for mass and charge conservation. Reactions that cannot be "
        "balanced violate conservation: reflect this in chemical_feasibility and reaction_scores, list "
        "them in problematic_reactions, and name the specific reaction IDs (with the missing species, "
        "if hinted) in your feedback so the network can be corrected. Note that implausibly large "
        "inferred coefficients may also indicate a mis-specified reaction."
    )
    lines.append("=== END BALANCE CHECK ===\n")
    return "\n".join(lines)
