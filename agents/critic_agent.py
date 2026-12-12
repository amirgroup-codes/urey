"""
CriticAgent: Evaluates complete synthesis networks for feasibility.
"""
import json
import logging
from typing import Optional, TYPE_CHECKING
from autogen_core.models import UserMessage, SystemMessage

from config.prompts import NETWORK_CRITIC_PROMPT
from config.azure_config import get_high_reasoning_client
from core.balance_checker import check_network_balance, format_balance_report
from models.schemas import DeepResearchReport
from models.pathway_schemas import (
    SynthesisNetwork,
    PathwayEvaluation,
    NetworkEvaluation,
)

if TYPE_CHECKING:
    from core.io_logger import IOLogger

logger = logging.getLogger(__name__)


class CriticAgent:
    """
    Agent that evaluates synthesis networks for feasibility and appropriateness.
    """

    def __init__(self, io_logger: Optional["IOLogger"] = None):
        """Initialize the CriticAgent with the client selected by MODEL_PROVIDER."""
        self.client = get_high_reasoning_client()
        self.io_logger = io_logger

    async def evaluate_network(
        self,
        network: SynthesisNetwork,
        deep_research_report: Optional[DeepResearchReport] = None,
    ) -> NetworkEvaluation:
        """
        Evaluate a complete synthesis network.

        Args:
            network: The synthesis network to evaluate
            deep_research_report: Optional research findings given to the critic as context

        Returns:
            NetworkEvaluation: Complete network evaluation
        """
        # Build network summary for evaluation
        mol_summary = "\n".join([
            f"  - {m.id}: {m.formula} ({m.common_name or m.iupac_name}) [{m.role}]"
            for m in network.molecules
        ])
        rxn_summary = "\n".join([
            f"  - {r.id}: {', '.join(r.inputs)} -> {', '.join(r.outputs)} ({r.name}) [{r.environment}]"
            for r in network.reactions
        ])
        pathway_summary = "\n".join([
            f"  - {p.pathway_id}: {p.name} ({len(p.reaction_sequence)} steps)"
            for p in network.pathways
        ])

        user_prompt = f"""Evaluate this synthesis network:

TARGET MOLECULE: {network.target_molecule}
OVERALL STRATEGY: {network.overall_strategy}

MOLECULES ({len(network.molecules)} nodes):
{mol_summary}

REACTIONS ({len(network.reactions)} nodes):
{rxn_summary}

PATHWAYS ({len(network.pathways)}):
{pathway_summary}
"""

        # Deterministic RDKit atom/charge balance check (informs the LLM critic)
        balance_check = None
        try:
            balance_check = check_network_balance(network)
            user_prompt += format_balance_report(balance_check, network)
        except Exception as e:
            logger.warning(f"Balance check failed, continuing without it: {e}")

        # Add upfront deep research context if available
        if deep_research_report and deep_research_report.research_successful and deep_research_report.findings:
            user_prompt += "\n\n=== LITERATURE RESEARCH ON TARGET MOLECULE ===\n"
            user_prompt += "The following research was conducted on the target molecule before "
            user_prompt += "network generation. Use it to assess whether the network aligns "
            user_prompt += "with known prebiotic chemistry literature.\n\n"
            user_prompt += deep_research_report.findings
            if deep_research_report.citations:
                user_prompt += f"\n\nCitations ({len(deep_research_report.citations)} sources):\n"
                for i, citation in enumerate(deep_research_report.citations, 1):
                    user_prompt += f"  {i}. {citation.title} - {citation.url}\n"
            user_prompt += "\n=== END LITERATURE RESEARCH ===\n"
            user_prompt += "\nConsider how well the network aligns with this literature in your evaluation.\n"

        user_prompt += """

Please evaluate the network and respond with JSON:
{
    "pathway_evaluations": [
        {
            "pathway_id": "<id>",
            "reaction_scores": {"rxn_001": 0.85, ...},
            "chemical_feasibility": <0.0-1.0>,
            "pathway_coherence": <0.0-1.0>,
            "environmental_progression": <0.0-1.0>,
            "target_achievement": <0.0-1.0>,
            "overall_confidence": <0.0-1.0>,
            "feedback": "<pathway-specific feedback>",
            "approved": <true if confidence >= 0.8>,
            "problematic_reactions": ["rxn_ids with issues"],
            "suggestions": ["improvements"]
        }
    ],
    "best_pathway_id": "<id of best pathway>",
    "overall_confidence": <0.0-1.0>,
    "network_feedback": "<overall assessment>"
}

Note: "environmental_progression" scores Environmental Consistency (conditions fit each
reaction's stated environment), not any particular order of environments.
"""

        try:
            messages = [
                SystemMessage(content=NETWORK_CRITIC_PROMPT),
                UserMessage(content=user_prompt, source="user")
            ]

            if self.io_logger:
                from core.io_logger import log_llm_call
                async with log_llm_call(
                    self.io_logger,
                    agent_name="CriticAgent",
                    method_name="evaluate_network",
                    system_message=NETWORK_CRITIC_PROMPT,
                    user_message=user_prompt
                ) as interaction:
                    response = await self.client.create(
                        messages=messages,
                        json_output=True,
                        extra_create_args={"response_format": {"type": "json_object"}}
                    )
                    content = response.content
                    interaction.raw_response = content if isinstance(content, str) else json.dumps(content)
                    if hasattr(response, 'reasoning') and response.reasoning:
                        interaction.reasoning = response.reasoning
                    if isinstance(content, str):
                        eval_data = json.loads(content)
                    else:
                        eval_data = content
                    interaction.parsed_response = eval_data
            else:
                response = await self.client.create(
                    messages=messages,
                    json_output=True,
                    extra_create_args={"response_format": {"type": "json_object"}}
                )
                content = response.content
                if isinstance(content, str):
                    eval_data = json.loads(content)
                else:
                    eval_data = content

            # Parse pathway evaluations
            pathway_evals = []
            for pe_data in eval_data.get("pathway_evaluations", []):
                pathway_evals.append(PathwayEvaluation(**pe_data))

            # Build NetworkEvaluation
            evaluation = NetworkEvaluation(
                target_molecule=network.target_molecule,
                pathway_evaluations=pathway_evals,
                best_pathway_id=eval_data.get("best_pathway_id", network.pathways[0].pathway_id if network.pathways else ""),
                overall_confidence=eval_data.get("overall_confidence", 0.0),
                network_feedback=eval_data.get("network_feedback", ""),
                approved=eval_data.get("approved", False),
                hub_quality=eval_data.get("hub_quality", 0.0),
                convergence_quality=eval_data.get("convergence_quality", 0.0),
                balance_check=balance_check,
            )

            return evaluation

        except Exception as e:
            raise RuntimeError(f"Failed to evaluate network: {str(e)}")
