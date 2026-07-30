from pydantic import BaseModel, Field
from typing import List

class ValuationResult(BaseModel):
    """
    Model representing the result of a product valuation.
    """
    estimated_value: float = Field(..., description="Estimated current value of the product")
    confidence_score: float = Field(..., description="Confidence score of the valuation (0.0 to 1.0)")
    reasoning: str = Field(..., description="Explanation or reasoning for the valuation")
    factors_considered: List[str] = Field(default_factory=list, description="List of factors that influenced the valuation")
