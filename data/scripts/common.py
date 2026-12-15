"""Shared definitions and loaders for the paper's analysis scripts.

Every script in this directory imports this module. It resolves the archive
paths, selects the network files the paper analyses, and implements the
identity, balance and aggregation rules used throughout.

Run the scripts from the repository root, for example:

    python data/scripts/figure2_metrics.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
NETWORK_DIR = DATA / "reaction_networks"
VALIDATION_DIR = DATA / "validation_report"
JUDGE_DIR = DATA / "AIJudge"
FIGURE_DATA = DATA / "Figure2_3"
EXPERT_DIR = DATA / "expert_evaluation"
REPORT_DIR = DATA / "reports"
CHEMORIGINS_DIR = DATA / "chemorigins_snapshot"
# The archive's copy of the ChemOrigins reference modules; the pipeline uses the
# identical copy at the repository root.
VALIDATOR_DIR = DATA / "validator" if (DATA / "validator").is_dir() else ROOT / "validator"
JUDGE_INPUT_DIR = ROOT / "AIJudge" / "synth_nets"
DEFAULT_OUTPUT = ROOT / "results" / "paper_numbers"

if str(ROOT) not in sys.path:  # core.balance_checker and models.pathway_schemas
    sys.path.insert(0, str(ROOT))

MODELS = {
    "gpt41_direct_azure": "GPT-4.1",
    "gpt5.4_xhigh_azure": "GPT-5.4",
    "gpt6_xhigh_azure": "GPT-6",
}
GPT6 = "gpt6_xhigh_azure"

SINGLE_PROMPT, NO_REPORT, REPORT_SUPPLIED = "Naive", "no_research", "report_supplied"
REPORT_CONFIGS = ["deep_research_claudeopus5.5", "deep_research_gpt6"]
CONFIGS = [SINGLE_PROMPT, NO_REPORT, *REPORT_CONFIGS]
# perfect_rag networks are archived but are not part of any paper analysis.
UNUSED_CONFIG = "perfect_rag"
CONFIG_LETTERS = {SINGLE_PROMPT: "A", NO_REPORT: "B",
                  "deep_research_claudeopus5.5": "C", "deep_research_gpt6": "D"}
LETTER_CONFIGS = {letter: config for config, letter in CONFIG_LETTERS.items()}
REPORT_LABELS = {"deep_research_claudeopus5.5": "Claude.ai", "deep_research_gpt6": "ChatGPT"}
WORKFLOW_LABELS = {SINGLE_PROMPT: "Single-prompt", NO_REPORT: "No Report",
                   REPORT_SUPPLIED: "Report supplied"}

# Display order of the twenty canonical amino acids (Supplementary Tables 1 and 2).
TARGETS_20 = [
    "L_Alanine", "Arginine", "Asparagine", "Aspartate", "Cysteine", "Glutamate",
    "Glutamine", "Glycine", "Histidine", "Isoleucine", "Leucine", "Lysine",
    "Methionine", "Phenylalanine", "L_Proline", "Serine", "Threonine",
    "Tryptophan", "Tyrosine", "Valine",
]
# The eight benchmark targets with a curated ChemOrigins reference network.
BENCHMARK_TARGETS = sorted(["Glycine", "L_Alanine", "Serine", "Threonine",
                            "Valine", "L_Proline", "Glutamate", "Arginine"])
TARGET_ABBREVIATIONS = {
    "L_Alanine": "Ala", "Arginine": "Arg", "Asparagine": "Asn", "Aspartate": "Asp",
    "Cysteine": "Cys", "Glutamate": "Glu", "Glutamine": "Gln", "Glycine": "Gly",
    "Histidine": "His", "Isoleucine": "Ile", "Leucine": "Leu", "Lysine": "Lys",
    "Methionine": "Met", "Phenylalanine": "Phe", "L_Proline": "Pro", "Serine": "Ser",
    "Threonine": "Thr", "Tryptophan": "Trp", "Tyrosine": "Tyr", "Valine": "Val",
}

JUDGE_CRITERIA = ["validity", "conditions", "step_novelty"]
FIGURE2_METRICS = ["validity", "conditions", "step_novelty", "recall", "novelty",
                   "atom_charge_balance"]
METRIC_LABELS = {
    "validity": "Reaction validity",
    "conditions": "Early-Earth condition realism",
    "step_novelty": "Reaction novelty",
    "recall": "ChemOrigins recall",
    "novelty": "ChemOrigins novelty",
    "atom_charge_balance": "Atom and charge balance",
}
# Figure 2 plots the 0-1 measures on the shared 0-5 scale.
PLOT_MULTIPLIER = {"recall": 5, "novelty": 5, "atom_charge_balance": 5}


# ---------------------------------------------------------------- utilities

def normalize_target(name: str) -> str:
    """Hyphens and underscores are equivalent in target names."""
    return name.replace("-", "_")


def display_target(name: str) -> str:
    return name.replace("_", "-")


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value) -> str:
    """The content hash recorded for networks and reaction signatures."""
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def read_csv(path) -> list[dict]:
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows, fields=None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"Refusing to write an empty table: {path}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]),
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_json(path, value) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
    return path


def mean(values) -> float:
    values = list(values)
    if not values:
        raise ValueError("Mean of no values")
    return sum(values) / len(values)


def output_dir(argument=None) -> Path:
    path = Path(argument) if argument else DEFAULT_OUTPUT
    path.mkdir(parents=True, exist_ok=True)
    return path


class Checks:
    """Collect comparisons with the published values and report them."""

    def __init__(self, title: str):
        self.title = title
        self.results: list[tuple[bool, str]] = []

    def equal(self, label, actual, expected, tol=0.0):
        if isinstance(expected, float) or isinstance(actual, float):
            passed = (actual is not None and math.isfinite(float(actual))
                      and abs(float(actual) - float(expected)) <= tol)
        else:
            passed = actual == expected
        detail = f"{label}: {actual!r}" + ("" if passed else f" (published {expected!r})")
        self.results.append((passed, detail))
        return passed

    def ok(self, label, condition, detail=""):
        self.results.append((bool(condition), f"{label}{': ' + detail if detail else ''}"))
        return bool(condition)

    @property
    def failures(self) -> int:
        return sum(not passed for passed, _ in self.results)

    def report(self) -> int:
        print(f"\n{self.title}")
        print("-" * len(self.title))
        for passed, detail in self.results:
            print(f"  [{'ok' if passed else 'FAIL'}] {detail}")
        print(f"  {len(self.results) - self.failures}/{len(self.results)} checks passed")
        return self.failures


# ------------------------------------------------------------ network files

_FILENAME = re.compile(
    r"network_(?P<target>.+?)_(?:\d{8}_\d{6}_)?"
    r"(?P<config>Naive|no_research|perfect_rag|deep_research_claudeopus5\.5|deep_research_gpt6)"
    r"_run(?P<run>\d+)_attempt(?P<attempt>\d+)\.json"
)


@dataclass(frozen=True)
class NetworkFile:
    """One saved iteration of one reconstruction."""

    model: str
    target: str
    config: str
    run: int
    attempt: int
    path: Path

    @property
    def key(self) -> str:
        return f"{self.model}:{self.target}:{self.config}:attempt{self.attempt}"

    @property
    def relative_path(self) -> str:
        return self.path.relative_to(ROOT).as_posix()

    def load(self) -> dict:
        return json.loads(self.path.read_bytes())

    def network(self) -> dict:
        return self.load()["network"]

    def validation_path(self) -> Path:
        return VALIDATION_DIR / self.model / f"{self.path.stem}_validation.json"


def iter_attempts(model=None, configs=None, targets=None) -> list[NetworkFile]:
    """Every numbered attempt file. The suffix-free file is a duplicate copy."""
    models = [model] if model else list(MODELS)
    configs = configs or CONFIGS
    found = []
    for name in models:
        for path in sorted((NETWORK_DIR / name).glob("network_*_attempt*.json")):
            match = _FILENAME.fullmatch(path.name)
            if not match:
                raise ValueError(f"Unexpected network filename: {path}")
            target = normalize_target(match["target"])
            config = match["config"]
            if (configs and config not in configs) or (targets and target not in targets):
                continue
            found.append(NetworkFile(name, target, config, int(match["run"]),
                                     int(match["attempt"]), path))
    return found


def select_networks(model=None, configs=None, targets=None) -> dict:
    """The highest-numbered attempt of each run: the iteration the paper analyses."""
    selected: dict[tuple, NetworkFile] = {}
    for record in iter_attempts(model, configs, targets):
        key = (record.model, record.target, record.config, record.run)
        if key not in selected or record.attempt > selected[key].attempt:
            selected[key] = record
    return selected


def figure2_cohort() -> dict:
    """The 96 benchmark networks behind Figure 2: 3 backbones x 8 targets x 4 sources."""
    selected = select_networks(configs=CONFIGS, targets=BENCHMARK_TARGETS)
    cohort = {(model, target, config): record
              for (model, target, config, run), record in selected.items() if run == 1}
    expected = {(model, target, config) for model in MODELS
                for target in BENCHMARK_TARGETS for config in CONFIGS}
    if set(cohort) != expected:
        raise ValueError("Expected one network per backbone, target and source configuration")
    return cohort


def figure3_cohort() -> dict:
    """The 40 GPT-6 report networks behind Figure 3 and Supplementary Tables 1-3."""
    selected = select_networks(model=GPT6, configs=REPORT_CONFIGS, targets=TARGETS_20)
    cohort = {(record.target, record.config): record for record in selected.values()}
    expected = {(target, config) for target in TARGETS_20 for config in REPORT_CONFIGS}
    if set(cohort) != expected:
        raise ValueError("Expected two report-guided GPT-6 networks for each of the 20 targets")
    if any(record.attempt != 3 or record.run != 1 for record in cohort.values()):
        raise ValueError("Expected run 1, attempt 3 for every Figure 3 network")
    return cohort


# -------------------------------------------------- molecular identity rules

# Only unambiguous, explicitly written small-molecule formula tokens are mapped.
LITERAL_SMILES = {"H2O": "O", "NH3": "N", "H2": "[H][H]", "CO2": "O=C=O"}
_COEFFICIENT = re.compile(r"^\d+\s*(?=mol_|H2O$|NH3$|H2$|CO2$)")


@lru_cache(maxsize=None)
def identity(inchi: str):
    """Canonical SMILES without stereochemistry; charge and tautomer are kept."""
    from rdkit import Chem, RDLogger

    RDLogger.DisableLog("rdApp.*")
    molecule = Chem.MolFromInchi(inchi) if inchi else None
    if molecule is None:
        return None
    Chem.RemoveStereochemistry(molecule)
    return Chem.MolToSmiles(molecule)


@lru_cache(maxsize=None)
def smiles_identity(smiles: str):
    from rdkit import Chem, RDLogger

    RDLogger.DisableLog("rdApp.*")
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None
    Chem.RemoveStereochemistry(molecule)
    return Chem.MolToSmiles(molecule)


def net_signature(inputs, outputs):
    """Directed participant sets after unchanged species are cancelled."""
    ins, outs = set(inputs), set(outputs)
    unchanged = ins & outs
    return tuple(sorted(ins - unchanged)), tuple(sorted(outs - unchanged))


def pathway_signature(reaction_signatures):
    """A pathway is the unordered set of its distinct non-empty net reactions."""
    return tuple(sorted(set(reaction_signatures)))


def is_unresolved(signature) -> bool:
    return any(part.startswith("unresolved:") for side in signature for part in side)


class NetworkIdentities:
    """Molecule, reaction and pathway identities of one network.

    Molecules are identified by canonical non-stereochemical SMILES derived from
    the stored InChI. Participants that are neither a listed molecule ID nor an
    explicit small-molecule formula keep an unresolved, network-specific key.
    """

    def __init__(self, network: dict, network_key: str):
        self.network_key = network_key
        self.molecules, self.participants = [], []
        self.identities = {}
        for molecule in network["molecules"]:
            mid = molecule["id"]
            if mid in self.identities:
                raise ValueError(f"Duplicate molecule ID: {network_key}:{mid}")
            parsed = identity(molecule.get("inchi") or "")
            self.identities[mid] = parsed or f"unresolved:{network_key}:{mid}"
            self.molecules.append(dict(
                network_key=network_key, molecule_id=mid, identity=self.identities[mid],
                canonical_smiles=parsed or "", resolved=parsed is not None,
                role=molecule.get("role", ""), inchi=molecule.get("inchi") or "",
                name=molecule.get("common_name") or molecule.get("iupac_name") or ""))

        self.reactions, self.reaction_rows = {}, []
        for reaction in network["reactions"]:
            rid = reaction["id"]
            if rid in self.reactions:
                raise ValueError(f"Duplicate reaction ID: {network_key}:{rid}")
            signature = net_signature(map(self._participant, reaction["inputs"]),
                                      map(self._participant, reaction["outputs"]))
            self.reactions[rid] = signature
            self.reaction_rows.append(dict(
                network_key=network_key, reaction_id=rid,
                signature_sha256=digest(signature),
                net_inputs=json.dumps(signature[0]), net_outputs=json.dumps(signature[1]),
                unresolved_identity=is_unresolved(signature), empty_net=not any(signature)))

        self.pathway_rows, self.pathways = [], set()
        for pathway in network.get("pathways", []) or []:
            pid = pathway["pathway_id"]
            sequence = pathway["reaction_sequence"]
            missing = sorted(set(sequence) - set(self.reactions))
            signatures = [self.reactions[rid] if rid in self.reactions
                          else ((f"unresolved:{network_key}:reaction:{rid}",), ())
                          for rid in sequence]
            signature = pathway_signature(s for s in signatures if any(s))
            counted = bool(signature) and not missing
            if counted:
                self.pathways.add(signature)
            self.pathway_rows.append(dict(
                network_key=network_key, pathway_id=pid, name=pathway.get("name", ""),
                reaction_sequence=json.dumps(sequence), signature_sha256=digest(signature),
                counted=counted,
                unresolved_identity=any(is_unresolved(r) for r in signature),
                missing_reaction_ids=json.dumps(missing),
                exclusion_reason="missing reaction reference" if missing
                else ("no nonempty net reaction" if not signature else "")))

    def _participant(self, token: str) -> str:
        if token in self.identities:
            return self.identities[token]
        # Sets disregard multiplicity; normalise coefficient-prefixed IDs and formulas.
        normalized = _COEFFICIENT.sub("", token.strip())
        if normalized in self.identities:
            result, basis = self.identities[normalized], "coefficient-prefixed molecule ID"
        elif normalized in LITERAL_SMILES:
            result = smiles_identity(LITERAL_SMILES[normalized])
            basis = "explicit small-molecule formula"
        else:
            result = f"unresolved:{self.network_key}:{token}"
            basis = "unlisted participant; retained unresolved"
        self.participants.append(dict(network_key=self.network_key, token=token,
                                      normalized=normalized, identity=result, basis=basis))
        return result

    @property
    def net_reactions(self) -> set:
        return {s for s in self.reactions.values() if any(s)}


# --------------------------------------------------- atom and charge balance

def balance_summary(network: dict):
    """Atom and charge balance of one network, using the repository's checker.

    The judge inputs omit fields the checker never reads, so the participants are
    passed directly with the same on-side ID de-duplication as the network schema.
    """
    from core.balance_checker import check_network_balance
    from models.pathway_schemas import NetworkReaction

    molecules = [SimpleNamespace(id=m["id"], formula=m["formula"], inchi=m.get("inchi"),
                                 common_name=m.get("common_name"),
                                 iupac_name=m.get("iupac_name"))
                 for m in network["molecules"]]
    reactions = [SimpleNamespace(id=r["id"],
                                 inputs=NetworkReaction._dedupe_ids(r["inputs"]),
                                 outputs=NetworkReaction._dedupe_ids(r["outputs"]))
                 for r in network["reactions"]]
    return check_network_balance(SimpleNamespace(molecules=molecules, reactions=reactions))


def balance_record(network: dict) -> dict:
    """Counts and the fraction of checked reactions that balance."""
    summary = balance_summary(network)
    passing = summary.n_balanced_as_written + summary.n_balanceable
    checked = passing + summary.n_unbalanced
    if checked + summary.n_unchecked != summary.n_reactions:
        raise ValueError("Balance checker inventory differs from the network")
    return dict(n_steps=summary.n_reactions, n_checked=checked,
                n_balanced_as_written=summary.n_balanced_as_written,
                n_balanceable=summary.n_balanceable, n_unbalanced=summary.n_unbalanced,
                n_unchecked=summary.n_unchecked,
                atom_charge_balance=passing / checked if checked else None,
                reactions=summary.reactions)


# ----------------------------------------------- ChemOrigins (DRFP) measures

def reference_metrics(record: NetworkFile) -> dict:
    """DRFP measures from the archived validation report of one network.

    recall is the stored four-decimal mean best-match similarity over reference
    reactions; precision is the unrounded mean over generated reactions, and
    ChemOrigins novelty is one minus that precision.
    """
    report = json.loads(record.validation_path().read_bytes())
    generated = [float(r["weighted_score"]) for r in report["reaction_validations"]]
    reference = [float(r["recall_score"]) for r in report["reaction_recall"]]
    precision = mean(generated)
    return dict(recall=float(report["overall_recall_score"]),
                precision=precision, novelty=1 - precision,
                recall_075=mean(score >= 0.75 for score in reference),
                n_reference_reactions=len(reference), n_generated_reactions=len(generated))


# ------------------------------------------------------- AI judge step scores

def judge_steps():
    """The archived reaction-level AI judge scores, with paper-facing names."""
    import pandas as pd

    steps = pd.read_csv(JUDGE_DIR / "step_scores.csv")
    steps = steps.rename(columns={"model_dir": "model", "molecule": "target",
                                  "novelty": "step_novelty"})
    steps["target"] = steps["target"].map(normalize_target)
    if not set(steps["config"]).issubset(LETTER_CONFIGS):
        raise ValueError("Unknown judge configuration")
    steps["config"] = steps["config"].map(LETTER_CONFIGS)
    if steps[["model", "target", "config", "run", "reaction_id", *JUDGE_CRITERIA]].isna().any().any():
        raise ValueError("Missing identifiers or reaction scores")
    if not steps[JUDGE_CRITERIA].isin(range(6)).all().all():
        raise ValueError("Expected integer scores from 0 to 5")
    if steps.duplicated(["model", "target", "config", "run", "reaction_id"]).any():
        raise ValueError("Duplicate reaction in a judge assessment")
    return steps


def judge_network_means(steps=None):
    """Average reactions within each assessment, then the three assessments."""
    steps = judge_steps() if steps is None else steps
    keys = ["model", "target", "config"]
    repeats = steps.groupby(keys + ["reaction_id"]).run.nunique()
    if set(steps.run) != {1, 2, 3} or not repeats.eq(3).all():
        raise ValueError("Expected all three assessments of every reaction")
    runs = steps.groupby(keys + ["run"])[JUDGE_CRITERIA].mean()
    grouped = runs.groupby(level=keys)
    means = grouped.mean()
    means["n_steps"] = steps.groupby(keys).reaction_id.nunique()
    means["judge_repeats"] = grouped.size()
    return means.reset_index()[keys + ["n_steps", "judge_repeats"] + JUDGE_CRITERIA]


# ------------------------------------------------------------- figure styles

FIGURE_WIDTH = 510.236  # points; the manuscript's text width
CONTEXT_STYLE = [(SINGLE_PROMPT, "Single-prompt", "#c05e9e"),
                 (NO_REPORT, "No Report", "#4876bc"),
                 (REPORT_SUPPLIED, "Report supplied", "#3c9458")]
RADAR_LABELS = ["Reactions\nvalidity", "Early-earth\ncondition\nrealism", "Reactions\nnovelty",
                "ChemOrigins\nrecall (×5)", "ChemOrigins\nnovelty (×5)",
                "Atom and\ncharge\nbalance (×5)"]


def matplotlib_style() -> dict:
    """The manuscript's typography, falling back when Helvetica is unavailable."""
    return {"font.family": "sans-serif",
            "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
            "font.size": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5,
            "ytick.labelsize": 6.5, "axes.linewidth": .65,
            "axes.spines.top": False, "axes.spines.right": False,
            "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
            "savefig.bbox": None}


def save_figure(fig, stem, directory, formats=("pdf", "png")) -> list[Path]:
    import matplotlib.pyplot as plt

    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in formats:
        path = directory / f"{stem}.{suffix}"
        fig.savefig(path, bbox_inches=None, pad_inches=0,
                    **({"dpi": 300} if suffix == "png" else {}))
        written.append(path)
    plt.close(fig)
    return written
