import pytest
from agents.financial_agent import FinancialIntelligenceAgent

def test_financial_agent_run():
    agent = FinancialIntelligenceAgent()
    result = agent.run({"test": "data"})
    assert result["status"] == "success"
