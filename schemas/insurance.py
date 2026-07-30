from pydantic import BaseModel
from typing import List

class InsuranceRecommendation(BaseModel):
    """Schema representing the recommended insurance coverage for a product."""
    recommended_policy: str
    estimated_premium: float
    coverage_details: List[str]
    confidence_score: float
    risk_score: float
    reasoning: str
