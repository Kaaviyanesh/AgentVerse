from pydantic import BaseModel
from typing import Optional

# TODO: Define Pydantic models for FastAPI requests and responses

class FinancialRequest(BaseModel):
    pass

class FinancialResponse(BaseModel):
    status: str
