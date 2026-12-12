"""
Offline smoke tests: no network access and no API keys needed.

    python -m pytest tests
"""
import csv
import importlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline import (  # noqa: E402
    ABLATION_CONFIGS, DEFAULT_GENERATE_CONFIGS, DEFAULT_MOLECULES,
    resolve_cache_files, validate_single_file,
)

MODULES = [
    "agents.critic_agent", "agents.deep_research_agent", "agents.synthesis_network_agent",
    "agents.validators.chemorigins_validator", "agents.validators.rdkit_similarity",
    "agents.validators.validation_orchestrator",
    "config.azure_config", "config.claude_config", "config.deep_research_config",
    "config.gpt54_agent_azure_config", "config.gpt6_agent_azure_config",
    "config.openai_direct_config", "config.prompts",
    "core.balance_checker", "core.chemorigins_loader", "core.io_logger", "core.network_workflow",
    "models.pathway_schemas", "models.schemas", "models.validator_schemas",
    "pubchem_inchi_lookup",
    "AIJudge.claude_judge", "AIJudge.prepare_networks",
    "AIJudge.network_level_judge.extract_criterion_scores",
    "reference_audit.extract", "reference_audit.locators", "reference_audit.metadata",
    "reference_audit.render_table", "reference_audit.run",
]

AMINO_ACIDS = [
    "L-Alanine", "Arginine", "Asparagine", "Aspartate", "Cysteine", "Glutamate", "Glutamine",
    "Glycine", "Histidine", "Isoleucine", "Leucine", "Lysine", "Methionine", "Phenylalanine",
    "L-Proline", "Serine", "Threonine", "Tryptophan", "Tyrosine", "Valine",
]

MODEL = "gpt6_xhigh_azure"
NETWORK = (ROOT / "data/reaction_networks" / MODEL
           / "network_Arginine_20261018_185222_no_research_run1_attempt3.json")


@pytest.fixture(autouse=True)
def run_from_repo_root(monkeypatch):
    """The pipeline resolves its data paths relative to the repository root."""
    monkeypatch.chdir(ROOT)


@pytest.mark.parametrize("module", MODULES)
def test_module_imports(module):
    importlib.import_module(module)


@pytest.mark.parametrize("config", DEFAULT_GENERATE_CONFIGS)
def test_every_amino_acid_has_its_report(config):
    cfg = ABLATION_CONFIGS[config]
    if not cfg["enable_deep_research"]:
        assert "deep_research_dir" not in cfg
        return
    for molecule in AMINO_ACIDS:
        report, _ = resolve_cache_files(molecule, 1, deep_research_dir=cfg["deep_research_dir"])
        assert report and Path(report).stat().st_size > 0, f"no {config} report for {molecule}"


def test_every_default_molecule_has_its_curated_review():
    for molecule in DEFAULT_MOLECULES:
        _, review = resolve_cache_files(molecule)
        assert review and Path(review).stat().st_size > 0, f"no perfect_rag review for {molecule}"


def test_rescored_network_matches_published_scores(tmp_path):
    import asyncio

    result = asyncio.run(validate_single_file(
        str(NETWORK), str(ROOT / "validator/pbmdl-000006-Arginine.json"),
        output_dir=str(tmp_path), json_output=True,
    ))
    with open(ROOT / "data/validation_report/scores.csv", newline="") as f:
        row = next(r for r in csv.DictReader(f)
                   if (r["model"], r["molecule"], r["config"], r["iteration"])
                   == (MODEL, "Arginine", "no_research", "3"))

    # Recall may differ by one unit in the fourth decimal between Python versions.
    assert result["recall_score"] == pytest.approx(float(row["recall"]), abs=1.01e-4)
    assert result["overall_score"] == pytest.approx(float(row["precision"]), abs=1e-4)
    assert result["molecule_match_percent"] == pytest.approx(float(row["mol_match"]), abs=1e-4)
    assert result["count_total"] == int(row["count_total"])


def test_balance_checker_reproduces_stored_summary():
    from core.balance_checker import check_network_balance
    from models.pathway_schemas import SynthesisNetwork

    with open(NETWORK) as f:
        data = json.load(f)
    summary = check_network_balance(SynthesisNetwork(**data["network"])).model_dump()
    stored = data["evaluation"]["balance_check"]
    for key in ("n_reactions", "n_balanced_as_written", "n_balanceable", "n_unbalanced", "n_unchecked"):
        assert summary[key] == stored[key], key
