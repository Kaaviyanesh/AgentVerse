"""
Tests for ResaleTimingAgent — one scenario per business rule.

Each test verifies:
  1. The correct recommendation is returned for that rule's trigger condition.
  2. All output fields match the ResaleRecommendation schema.
  3. Financial projections are numerically consistent.
  4. Outputs differ across different inputs (no static placeholders).
"""
import unittest
from datetime import date, timedelta

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.repair_decision import RepairDecision
from schemas.resale_recommendation import ResaleRecommendation
from agents.resale_agent import ResaleTimingAgent


# ── Shared fixtures ────────────────────────────────────────────────────────

def make_product(**overrides) -> ProductProfile:
    """Base product — Samsung Galaxy S23, 1 year old, Good condition."""
    defaults = dict(
        product_id="resale-test-001",
        product_name="Galaxy S23",
        brand="Samsung",
        category="Mobile Phone",
        purchase_price=80000.0,
        purchase_date=date(2023, 7, 1),
        condition="Good",
        warranty_end=date(2022, 12, 31),    # expired by default
        estimated_repair_cost=10000.0,
        expected_remaining_life=3,
        spare_parts_available=True,
    )
    defaults.update(overrides)
    return ProductProfile(**defaults)


def make_valuation(**overrides) -> ValuationResult:
    """Base valuation — Rs 55,000 (31% depreciation on Rs 80k purchase)."""
    defaults = dict(
        estimated_value=55000.0,
        confidence_score=0.85,
        reasoning="Standard depreciation for a 1-year-old Samsung in Good condition.",
        factors_considered=["age", "condition", "brand"],
    )
    defaults.update(overrides)
    return ValuationResult(**defaults)


def make_insurance(**overrides) -> InsuranceRecommendation:
    """Base insurance — no special warranty status."""
    defaults = dict(
        recommended_policy="Samsung Care+ Basic",
        estimated_premium=3000.0,
        coverage_details=["theft", "accidental damage"],
        confidence_score=0.75,
        risk_score=0.45,
        reasoning="Basic plan recommended.",
    )
    defaults.update(overrides)
    return InsuranceRecommendation(**defaults)


def make_repair(decision="Repair", repair_cost_pct=18.2, **overrides) -> RepairDecision:
    """Base repair decision — Repair by default (low cost)."""
    defaults = dict(
        recommendation=decision,
        confidence_score=0.90,
        damage_summary="Standard mock damage.",
        estimated_repair_cost=10000.0,
        current_market_value=55000.0,
        estimated_resale_value=45000.0,
        warranty_impact="Warranty covers part of it.",
        financial_comparison=f"Repair cost is {repair_cost_pct:.1f}% of current value.",
        detailed_reasoning="The cost is low enough to justify repair.",
        final_recommendation_summary="Repair is cost-effective."
    )
    defaults.update(overrides)
    return RepairDecision(**defaults)


# ── Test class ─────────────────────────────────────────────────────────────

class TestResaleTimingAgentBusinessLogic(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Instantiate the agent once for all tests."""
        cls.agent = ResaleTimingAgent()

    def _assert_valid(self, result: ResaleRecommendation):
        """Structural assertions applied to every result."""
        self.assertIsInstance(result, ResaleRecommendation)
        self.assertIn(
            result.recommendation,
            ["SELL_NOW", "WAIT_3_MONTHS", "WAIT_6_MONTHS", "WAIT_12_MONTHS", "DO_NOT_SELL"],
        )
        self.assertIn(result.resale_urgency, ["LOW", "MEDIUM", "HIGH", "CRITICAL"])
        self.assertGreaterEqual(result.confidence, 0.0)
        self.assertLessEqual(result.confidence, 1.0)
        self.assertGreater(result.expected_future_value, 0.0)
        self.assertGreater(result.expected_value_after_6_months, 0.0)
        self.assertIsInstance(result.explanation, str)
        self.assertGreater(len(result.explanation.strip()), 10)
        self.assertIsInstance(result.best_time_to_sell, str)
        self.assertGreater(len(result.best_time_to_sell.strip()), 0)
        self.assertIsInstance(result.depreciation_forecast, str)

    # ── Rule 3: RepairDecision == REPLACE → SELL_NOW ────────────────────────
    def test_rule3_replace_decision_triggers_sell_now(self):
        """Rule 3: If RepairVsReplaceAgent says REPLACE, recommend SELL_NOW immediately."""
        repair = make_repair(decision="Replace", repair_cost_pct=82.5)
        result = self.agent.run(make_product(), make_valuation(), make_insurance(), repair)
        self._assert_valid(result)
        self.assertEqual(result.recommendation, "SELL_NOW",
                         f"Expected SELL_NOW (REPLACE decision), got {result.recommendation}")
        self.assertIn(result.resale_urgency, ["HIGH", "CRITICAL"])

    # ── Rule 6: Old product + Poor condition → SELL_NOW / DO_NOT_SELL ───────
    def test_rule6_old_poor_condition_triggers_sell_now(self):
        """Rule 6: 3+ year old product in Poor condition → SELL_NOW or DO_NOT_SELL."""
        product = make_product(
            purchase_date=date(2020, 1, 1),  # 4+ years old
            condition="Poor",
            estimated_repair_cost=5000.0,
        )
        valuation = make_valuation(estimated_value=8000.0)
        result = self.agent.run(product, valuation, make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertIn(result.recommendation, ["SELL_NOW", "DO_NOT_SELL"],
                      f"Expected SELL_NOW or DO_NOT_SELL (old + poor), got {result.recommendation}")

    # ── Rule 1+7: Rapid depreciation (smartphone, non-premium) → SELL_NOW ───
    def test_rule1_rapid_depreciation_non_premium(self):
        """Rule 1+7: Smartphone depreciating faster than category norm → SELL_NOW."""
        product = make_product(
            brand="Realme",         # non-premium
            product_name="Narzo 50",
            category="Smartphone",
            purchase_price=20000.0,
            purchase_date=date(2024, 1, 1),  # ~1.5 years ago
            condition="Good",
        )
        # 60% depreciation vs expected ~35%*1.5 = 52.5% — above norm
        valuation = make_valuation(estimated_value=8000.0)
        result = self.agent.run(product, valuation, make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertIn(result.recommendation, ["SELL_NOW", "WAIT_3_MONTHS"],
                      f"Expected urgent sell for rapid depreciation, got {result.recommendation}")

    # ── Rule 5: Active warranty expiring soon → WAIT_3_MONTHS ───────────────
    def test_rule5_warranty_expiring_soon(self):
        """Rule 5: Warranty active but expiring in < 4 months → WAIT_3_MONTHS."""
        product = make_product(
            condition="Good",
            warranty_end=date.today() + timedelta(days=60),  # 2 months left
        )
        result = self.agent.run(product, make_valuation(), make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertEqual(result.recommendation, "WAIT_3_MONTHS",
                         f"Expected WAIT_3_MONTHS (warranty expiring), got {result.recommendation}")

    # ── Rule 5: Active warranty with plenty remaining → WAIT_6_MONTHS ────────
    def test_rule5_warranty_plenty_remaining(self):
        """Rule 5: Warranty active with 8+ months remaining → WAIT_6_MONTHS."""
        product = make_product(
            condition="Good",
            warranty_end=date.today() + timedelta(days=270),  # 9 months left
        )
        result = self.agent.run(product, make_valuation(), make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertEqual(result.recommendation, "WAIT_6_MONTHS",
                         f"Expected WAIT_6_MONTHS (warranty present), got {result.recommendation}")

    # ── Rule 2+4: Premium brand + low depreciation → WAIT_12_MONTHS ─────────
    def test_rule2_premium_brand_low_depreciation(self):
        """Rule 2+4: Apple product with only 20% depreciation → hold up to 12 months."""
        product = make_product(
            brand="Apple",
            product_name="MacBook Air M2",
            category="Laptop",
            purchase_price=110000.0,
            purchase_date=date(2024, 1, 1),
            condition="Good",
        )
        # 88k / 110k → ~20% depreciation — within premium brand norm
        valuation = make_valuation(estimated_value=88000.0, confidence_score=0.90)
        result = self.agent.run(product, valuation, make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertIn(result.recommendation, ["WAIT_6_MONTHS", "WAIT_12_MONTHS"],
                      f"Expected WAIT (premium + low depreciation), got {result.recommendation}")

    # ── Rule 7: Appliance category → WAIT_12_MONTHS ──────────────────────────
    def test_rule7_slow_depreciating_appliance(self):
        """Rule 7: Home appliance depreciates slowly → WAIT_12_MONTHS."""
        product = make_product(
            brand="LG",
            product_name="French Door Refrigerator",
            category="Home Appliance",
            purchase_price=60000.0,
            purchase_date=date(2023, 1, 1),
            condition="Good",
        )
        valuation = make_valuation(estimated_value=52000.0)  # only 13% depreciation
        result = self.agent.run(product, valuation, make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertIn(result.recommendation, ["WAIT_6_MONTHS", "WAIT_12_MONTHS"],
                      f"Expected hold recommendation for appliance, got {result.recommendation}")

    # ── Rule 7: Smartphone (non-premium, normal depreciation) → WAIT_3_MONTHS
    def test_rule7_smartphone_normal_depreciation(self):
        """Rule 7: Smartphone with typical depreciation → WAIT_3_MONTHS baseline."""
        product = make_product(
            brand="Xiaomi",
            product_name="Redmi Note 12",
            category="Smartphone",
            purchase_price=18000.0,
            purchase_date=date(2024, 1, 1),
            condition="Good",
        )
        valuation = make_valuation(estimated_value=12000.0)  # ~33% — on par with norm
        result = self.agent.run(product, valuation, make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertIn(result.recommendation, ["SELL_NOW", "WAIT_3_MONTHS"],
                      f"Expected SELL_NOW or WAIT_3_MONTHS for smartphone, got {result.recommendation}")

    # ── Financial consistency ──────────────────────────────────────────────
    def test_expected_future_value_less_than_current(self):
        """Expected future value must always be <= current estimated value."""
        result = self.agent.run(make_product(), make_valuation(), make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertLessEqual(
            result.expected_future_value,
            make_valuation().estimated_value + 1,  # +1 for float rounding
            "Expected future value cannot exceed current value.",
        )

    def test_expected_value_after_6_months_less_than_current(self):
        """6-month value must always be <= current estimated value."""
        result = self.agent.run(make_product(), make_valuation(), make_insurance(), make_repair())
        self._assert_valid(result)
        self.assertLessEqual(
            result.expected_value_after_6_months,
            make_valuation().estimated_value + 1,
            "6-month value cannot exceed current value.",
        )

    # ── Outputs differ across scenarios ───────────────────────────────────
    def test_outputs_differ_across_different_inputs(self):
        """Sanity: REPLACE repair + old product vs REPAIR + new premium = different recommendations."""
        # Scenario A: REPLACE + old → SELL_NOW
        old_product = make_product(
            purchase_date=date(2020, 1, 1), condition="Poor"
        )
        r_a = self.agent.run(old_product, make_valuation(estimated_value=8000.0),
                             make_insurance(), make_repair(decision="Replace", repair_cost_pct=90.0))

        # Scenario B: Apple, barely depreciated → hold
        apple = make_product(
            brand="Apple", category="Laptop",
            purchase_price=110000.0, purchase_date=date(2024, 6, 1), condition="Excellent"
        )
        r_b = self.agent.run(apple, make_valuation(estimated_value=95000.0),
                             make_insurance(), make_repair())

        self.assertNotEqual(r_a.recommendation, r_b.recommendation,
                            "Different inputs must produce different recommendations.")


if __name__ == "__main__":
    unittest.main()
