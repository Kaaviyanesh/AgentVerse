import unittest
from datetime import date
from pydantic import ValidationError

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.damage_report import DamageReport
from schemas.repair_decision import RepairDecision
from agents.repair_agent import RepairVsReplaceAgent

class TestRepairVsReplaceAgentAI(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Instantiate the AI agent once for tests."""
        cls.agent = RepairVsReplaceAgent()

    def test_ai_reasoning_repair(self):
        """Test that the AI recommends a repair for minor damage with active warranty."""
        product = ProductProfile(
            product_id="test-001",
            product_name="iPhone 15 Pro",
            brand="Apple",
            category="Smartphone",
            purchase_price=134900.0,
            purchase_date=date(2024, 2, 10),
            condition="Good",
            warranty_end=date(2026, 2, 10),
        )
        valuation = ValuationResult(
            estimated_value=100000.0,
            confidence_score=0.90,
            reasoning="Premium brand.",
            factors_considered=["age", "brand", "condition"],
        )
        insurance = InsuranceRecommendation(
            recommended_policy="Apple Care+",
            estimated_premium=8000.0,
            coverage_details=["screen repair"],
            confidence_score=0.92,
            risk_score=0.30,
            reasoning="Active policy.",
        )
        damage = DamageReport(
            problem_description="The screen has a minor crack in the corner. Touch still works.",
            image_paths=[]
        )

        result = self.agent.run(product, damage, valuation, insurance)

        self.assertIsInstance(result, RepairDecision)
        self.assertIn(result.recommendation, ["Repair", "Repair under warranty"])
        self.assertGreater(result.confidence_score, 0.0)
        self.assertGreater(result.estimated_repair_cost, 0.0)
        self.assertNotEqual(result.detailed_reasoning, "")
        self.assertNotEqual(result.damage_summary, "")

    def test_ai_reasoning_replace(self):
        """Test that the AI recommends replacing for catastrophic damage on an old product."""
        product = ProductProfile(
            product_id="test-002",
            product_name="Inspiron 15",
            brand="Dell",
            category="Laptop",
            purchase_price=40000.0,
            purchase_date=date(2018, 5, 10),
            condition="Poor",
            warranty_end=date(2019, 5, 10),
        )
        valuation = ValuationResult(
            estimated_value=5000.0,
            confidence_score=0.70,
            reasoning="Old laptop.",
            factors_considered=["age", "brand"],
        )
        insurance = InsuranceRecommendation(
            recommended_policy="None",
            estimated_premium=0.0,
            coverage_details=["none"],
            confidence_score=0.10,
            risk_score=1.0,
            reasoning="Expired.",
        )
        damage = DamageReport(
            problem_description="The motherboard is completely fried after a liquid spill. Doesn't turn on.",
            image_paths=[]
        )

        result = self.agent.run(product, damage, valuation, insurance)

        self.assertIsInstance(result, RepairDecision)
        self.assertIn(result.recommendation, ["Replace", "Replace and recycle", "Replace and resell"])
        self.assertGreater(result.confidence_score, 0.0)

if __name__ == "__main__":
    unittest.main()
