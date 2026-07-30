from fastapi import APIRouter
from schemas.financial_schema import FinancialRequest, FinancialResponse
from agents.financial_agent import FinancialIntelligenceAgent

router = APIRouter(
    prefix="/financial",
    tags=["Financial Intelligence"]
)

agent = FinancialIntelligenceAgent()

@router.post("/analyze", response_model=FinancialResponse)
async def analyze_financial_data(request: FinancialRequest):
    # TODO: Implement endpoint logic
    result = agent.run(request.model_dump())
    return FinancialResponse(status=result.get("status", "success"))
