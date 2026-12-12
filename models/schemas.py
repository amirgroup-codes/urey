"""
Pydantic models for deep research reports.
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class Citation(BaseModel):
    """A citation from deep research."""
    title: str = Field(..., description="Title of the cited work")
    url: str = Field(..., description="URL to the source")


class DeepResearchReport(BaseModel):
    """Report from the AstroDeepResearchAgent."""
    query: str = Field(..., description="The research query submitted")
    findings: str = Field(..., description="Full text of the research report")
    citations: List[Citation] = Field(default_factory=list, description="List of citations")
    research_successful: bool = Field(default=True, description="Whether research completed successfully")
    error_message: Optional[str] = Field(default=None, description="Error message if research failed")
