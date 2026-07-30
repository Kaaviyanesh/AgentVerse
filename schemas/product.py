from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import date

class ProductProfile(BaseModel):
    """
    Shared model representing a product's lifecycle profile.
    """
    product_id: str = Field(..., description="Unique identifier for the product")
    product_name: str = Field(..., description="Name of the product")
    brand: str = Field(..., description="Brand of the product")
    category: str = Field(..., description="Category of the product")
    purchase_price: float = Field(..., description="Original purchase price")
    purchase_date: date = Field(..., description="Date of purchase")
    condition: str = Field(..., description="Current condition of the product")
    warranty_end: date = Field(..., description="End date of the warranty")
    estimated_repair_cost: Optional[float] = Field(None, description="Estimated cost for repairs")
    market_price: Optional[float] = Field(None, description="Current market price")
    expected_remaining_life: Optional[int] = Field(None, description="Expected remaining useful life in years")
    spare_parts_available: Optional[bool] = Field(None, description="Whether spare parts are available for repair")

class BaseResponse(BaseModel):
    """
    Base response model for generic API and agent responses.
    """
    status: str = Field(..., description="Status of the operation (e.g., 'success', 'error')")
    message: Optional[str] = Field(None, description="Additional information about the operation")

class AgentResponse(BaseResponse):
    """
    Standard response model for agents to reuse.
    """
    data: Optional[Dict[str, Any]] = Field(None, description="Data returned by the agent")
    errors: Optional[List[str]] = Field(None, description="List of errors if any occurred")

class ProductProfileResponse(BaseResponse):
    """
    Response model specifically for returning a ProductProfile.
    """
    data: Optional[ProductProfile] = Field(None, description="The returned product profile data")
