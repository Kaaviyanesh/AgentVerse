import unittest
from datetime import date
from schemas.product import ProductProfile
from agents.valuation_agent import ValuationAgent
from schemas.valuation import ValuationResult

class TestValuationAgent(unittest.TestCase):
    def test_valuation_agent_run(self):
        # Arrange
        agent = ValuationAgent()
        product = ProductProfile(
            product_id="prod-123",
            product_name="MacBook Pro M2",
            brand="Apple",
            category="Electronics",
            purchase_price=2000.0,
            purchase_date=date(2023, 1, 15),
            condition="Good",
            warranty_end=date(2024, 1, 15)
        )

        # Act
        result = agent.run(product)

        # Assert
        self.assertIsInstance(result, ValuationResult)
        self.assertTrue(0 < result.estimated_value < 2000.0)  # Value should depreciate based on age and condition
        self.assertTrue(0.0 < result.confidence_score <= 1.0)
        self.assertNotEqual(result.reasoning, "")
        self.assertIsInstance(result.factors_considered, list)
        self.assertTrue(len(result.factors_considered) > 0)
        
        # Lowercase factors for easier checking as LLM output varies
        factors_lower = [f.lower() for f in result.factors_considered]
        
        # Verify that at least some relevant factors were considered
        has_age = any(term in f for f in factors_lower for term in ["age", "depreciation", "date", "time"])
        has_condition = any(term in f for f in factors_lower for term in ["condition", "state"])
        
        self.assertTrue(has_age or has_condition, f"Expected age or condition in factors, got: {result.factors_considered}")

if __name__ == "__main__":
    unittest.main()
