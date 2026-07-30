from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class ResaleRecommendation(BaseModel):
    """
    Output schema for the ResaleTimingAgent.

    Captures the optimal timing and strategy for reselling a product,
    derived from all upstream agent outputs without recalculating any
    valuation, warranty, or repair logic.
    """

    recommendation: Literal[
        "SELL_NOW",
        "WAIT_3_MONTHS",
        "WAIT_6_MONTHS",
        "WAIT_12_MONTHS",
        "DO_NOT_SELL",
    ] = Field(
        ...,
        description=(
            "The recommended resale timing window. "
            "'SELL_NOW' = list immediately. "
            "'WAIT_*' = hold for that period before selling. "
            "'DO_NOT_SELL' = product has negligible resale value; consider trade-in."
        ),
    )

    best_time_to_sell: str = Field(
        ...,
        description=(
            "Human-readable string describing the optimal sell date "
            "(e.g., 'Immediately — list within 7 days', 'In 3 months (October 2025)')."
        ),
    )

    expected_future_value: float = Field(
        ...,
        description=(
            "Estimated resale price in INR at the recommended sell window, "
            "accounting for ongoing depreciation."
        ),
    )

    expected_value_after_6_months: float = Field(
        ...,
        description=(
            "Always-calculated estimated value 6 months from today in INR, "
            "regardless of the recommendation. Useful for comparison."
        ),
    )

    depreciation_forecast: str = Field(
        ...,
        description=(
            "Human-readable depreciation forecast string "
            "(e.g., '~35% per year for smartphones — Rs 1,600/month loss')."
        ),
    )

    confidence: float = Field(
        ...,
        description="Agent's confidence in the resale recommendation (0.0 to 1.0).",
    )

    explanation: str = Field(
        ...,
        description=(
            "Detailed LLM-generated explanation citing the specific rule triggered, "
            "depreciation data, repair decision, and market context."
        ),
    )

    # Supporting fields
    recommended_platform: str = Field(
        ...,
        description="Best resale platform (e.g., 'OLX', 'Cashify', 'Amazon Renewed').",
    )

    resale_urgency: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = Field(
        ...,
        description=(
            "'CRITICAL' = depreciating very fast, sell immediately. "
            "'LOW' = retains value well, no urgency."
        ),
    )

    factors_considered: List[str] = Field(
        default_factory=list,
        description="Key factors that drove the resale timing decision.",
    )
