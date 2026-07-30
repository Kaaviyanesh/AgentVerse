from pydantic import BaseModel, Field
from typing import Literal, List, Optional


class RepairDecision(BaseModel):
    """
    Output schema for the AI reasoning RepairVsReplaceAgent.
    """

    recommendation: Literal[
        "Repair",
        "Repair under warranty",
        "Replace",
        "Replace and resell",
        "Replace and recycle"
    ] = Field(
        ...,
        description="The final recommendation based on the AI reasoning."
    )
    confidence_score: float = Field(
        ...,
        description="Confidence score for the decision (0.0 to 1.0)."
    )
    damage_summary: str = Field(
        ...,
        description="Summary of the damage based on problem description and image analysis."
    )
    estimated_repair_cost: float = Field(
        ...,
        description="Estimated repair cost in INR based on market information."
    )
    current_market_value: float = Field(
        ...,
        description="Current market value in INR (derived from Valuation Result or market search)."
    )
    estimated_resale_value: float = Field(
        ...,
        description="Estimated resale value in INR if sold in current/repaired condition."
    )
    warranty_impact: str = Field(
        ...,
        description="Analysis of how warranty or insurance coverage affects the decision."
    )
    financial_comparison: str = Field(
        ...,
        description="Comparison of the financial impact of repairing vs replacing."
    )
    detailed_reasoning: str = Field(
        ...,
        description="Detailed step-by-step reasoning explaining how the agent arrived at the recommendation."
    )
    final_recommendation_summary: str = Field(
        ...,
        description="A short executive summary of the final recommendation suitable for display."
    )
