"""
AstroDeepResearchAgent: Conducts deep research on a target molecule.

Uses the o3-deep-research model via Azure AI Services to survey the prebiotic
synthesis literature. Only used when no cached research report is supplied.
"""
import asyncio
import time
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from config.deep_research_config import get_deep_research_client, get_deep_research_model
from config.prompts import DEEP_RESEARCH_TARGET_MOLECULE_PROMPT, get_deep_research_prompt
from models.schemas import DeepResearchReport, Citation

if TYPE_CHECKING:
    from core.io_logger import IOLogger


class AstroDeepResearchAgent:
    """
    Agent that conducts deep scientific research on a target molecule's prebiotic synthesis.
    Uses the o3-deep-research model for web-based literature search.
    """

    def __init__(self, io_logger: Optional["IOLogger"] = None):
        """
        Initialize the AstroDeepResearchAgent.
        """
        self.client = get_deep_research_client()
        self.model = get_deep_research_model()
        self.system_prompt = DEEP_RESEARCH_TARGET_MOLECULE_PROMPT
        self.io_logger = io_logger

    async def research_target_molecule(self, target_molecule: str) -> DeepResearchReport:
        """
        Conduct comprehensive deep research on a target molecule's prebiotic synthesis.

        Researches the target molecule broadly - known synthesis routes, key
        intermediates, experimental evidence, and open questions.

        Args:
            target_molecule: Name of the target molecule to research

        Returns:
            DeepResearchReport: Comprehensive research findings with citations
        """
        query = get_deep_research_prompt(target_molecule)
        start_time = time.time()

        try:
            import logging
            logger = logging.getLogger(__name__)

            loop = asyncio.get_event_loop()

            def _call_api():
                logger.info(
                    f"AstroDeepResearchAgent: Starting target molecule research for "
                    f"'{target_molecule}' (this may take several minutes)..."
                )
                try:
                    result = self.client.responses.create(
                        model=self.model,
                        input=[
                            {
                                "role": "developer",
                                "content": [{"type": "input_text", "text": self.system_prompt}]
                            },
                            {
                                "role": "user",
                                "content": [{"type": "input_text", "text": query}]
                            }
                        ],
                        reasoning={"summary": "auto"},
                        tools=[{"type": "web_search_preview"}]
                    )
                    logger.info("AstroDeepResearchAgent: Target molecule research completed")
                    return result
                except Exception as e:
                    logger.error(f"AstroDeepResearchAgent: Target molecule research failed: {e}")
                    raise

            response = await loop.run_in_executor(None, _call_api)
            logger.info("Rate limit delay: waiting 180 seconds...")
            await asyncio.sleep(180)
            report = self._parse_response(response, query)

            # Log if logger available
            if self.io_logger:
                duration_ms = (time.time() - start_time) * 1000
                from core.io_logger import LLMInteraction
                interaction = LLMInteraction(
                    timestamp=datetime.now().isoformat(),
                    agent_name="AstroDeepResearchAgent",
                    method_name="research_target_molecule",
                    step=self.io_logger._current_step,
                    attempt=self.io_logger._current_attempt,
                    system_message=self.system_prompt,
                    user_message=query,
                    raw_response=report.findings if report.findings else "",
                    parsed_response={
                        "target_molecule": target_molecule,
                        "research_successful": report.research_successful,
                        "citations_count": len(report.citations)
                    },
                    duration_ms=duration_ms,
                    success=report.research_successful,
                    error_message=report.error_message
                )
                self.io_logger.log_interaction(interaction)

            return report

        except Exception as e:
            if self.io_logger:
                duration_ms = (time.time() - start_time) * 1000
                from core.io_logger import LLMInteraction
                interaction = LLMInteraction(
                    timestamp=datetime.now().isoformat(),
                    agent_name="AstroDeepResearchAgent",
                    method_name="research_target_molecule",
                    step=self.io_logger._current_step,
                    attempt=self.io_logger._current_attempt,
                    system_message=self.system_prompt,
                    user_message=query,
                    raw_response="",
                    parsed_response=None,
                    duration_ms=duration_ms,
                    success=False,
                    error_message=str(e)
                )
                self.io_logger.log_interaction(interaction)

            return DeepResearchReport(
                query=query,
                findings="",
                citations=[],
                research_successful=False,
                error_message=str(e)
            )

    def _parse_response(self, response, query: str) -> DeepResearchReport:
        """
        Parse the API response into a DeepResearchReport.

        Args:
            response: The API response object
            query: The original query

        Returns:
            DeepResearchReport: Parsed research report
        """
        findings = ""
        citations = []

        if response.output:
            # Get the final output (typically the last item)
            final_output = response.output[-1]

            if hasattr(final_output, 'content') and final_output.content:
                findings = final_output.content[0].text

                # Extract citations if available
                if hasattr(final_output.content[0], 'annotations'):
                    annotations = final_output.content[0].annotations
                    if annotations:
                        for annotation in annotations:
                            citations.append(Citation(
                                title=getattr(annotation, 'title', 'Unknown'),
                                url=getattr(annotation, 'url', '')
                            ))

        return DeepResearchReport(
            query=query,
            findings=findings,
            citations=citations,
            research_successful=True,
            error_message=None
        )
