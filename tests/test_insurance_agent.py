import unittest
from datetime import date
from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from agents.insurance_agent import InsuranceAdvisorAgent

class TestInsuranceAdvisorAgent(unittest.TestCase):
    def test_insurance_agent_run(self):
        # Arrange
        agent = InsuranceAdvisorAgent()
        product = ProductProfile(
            product_id="prod-456",
            product_name="Samsung Galaxy S23",
            brand="Samsung",
            category="Electronics",
            purchase_price=80000.0,
            purchase_date=date(2023, 5, 10),
            condition="Good",
            warranty_end=date(2024, 5, 10)
        )
        valuation = ValuationResult(
            estimated_value=50000.0,
            confidence_score=0.85,
            reasoning="Depreciation over 1 year",
            factors_considered=["age", "brand"]
        )

        # Act
        result = agent.run(product, valuation)

        # Assert
        self.assertIsInstance(result, InsuranceRecommendation)
        self.assertIsInstance(result.recommended_policy, str)
        self.assertIsInstance(result.estimated_premium, float)
        self.assertIsInstance(result.coverage_details, list)
        self.assertIsInstance(result.confidence_score, float)
        self.assertIsInstance(result.risk_score, float)
        self.assertIsInstance(result.reasoning, str)

if __name__ == "__main__":
    unittest.main()
