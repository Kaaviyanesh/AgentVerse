import json
import os
import re
from datetime import date, timedelta
from typing import Optional, Tuple, List

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.repair_decision import RepairDecision
from schemas.resale_recommendation import ResaleRecommendation
from prompts.resale_prompts import RESALE_EXPLANATION_PROMPT

load_dotenv()

# ── Category annual depreciation rates ────────────────────────────────────
# Rule 7: Different product categories depreciate at different rates.
CATEGORY_ANNUAL_RATES: dict = {
    # Smartphones — fastest depreciation
    "smartphone": 0.35,
    "mobile phone": 0.35,
    "mobile": 0.35,
    "phone": 0.35,
    # Tablets — fast
    "tablet": 0.28,
    "ipad": 0.28,
    # Laptops — moderate
    "laptop": 0.22,
    "notebook": 0.22,
    "computer": 0.22,
    "macbook": 0.20,
    # Televisions — moderate-slow
    "television": 0.15,
    "tv": 0.15,
    "monitor": 0.15,
    # Home appliances — slow
    "home appliance": 0.10,
    "appliance": 0.10,
    "refrigerator": 0.08,
    "washing machine": 0.08,
    "air conditioner": 0.10,
    "microwave": 0.10,
    "camera": 0.20,
    "headphones": 0.18,
    "smartwatch": 0.25,
}
DEFAULT_ANNUAL_RATE = 0.20  # fallback for unknown categories

# Rule 2: Premium brands retain value longer
PREMIUM_BRANDS = {
    "apple", "sony", "bose", "dyson", "samsung",
    "dell", "lenovo", "lg", "microsoft", "google",
    "thinkpad", "asus", "hp",
}

# Resale platforms by segment
PLATFORM_MAP = {
    "smartphone_premium": "Cashify or OLX (premium segment)",
    "smartphone_budget":  "OLX or Facebook Marketplace",
    "laptop_premium":     "Amazon Renewed or OLX",
    "laptop_budget":      "OLX or Quikr",
    "appliance":          "OLX or local dealers",
    "default":            "OLX or Cashify",
}


class ResaleTimingAgent:
    """
    Determines the OPTIMAL TIMING and STRATEGY for reselling a product.

    Architecture:
      - Deterministic Python rule engine → recommendation, resale_urgency,
        confidence, best_time_to_sell, all financial projections, factors.
      - Single short LLM call → explanation text only.

    Business Rules applied in priority order:
      1. Rapid depreciation for non-premium → SELL_NOW / WAIT_3_MONTHS
      2. Premium brand + low depreciation → WAIT_6_MONTHS / WAIT_12_MONTHS
      3. RepairDecision == REPLACE → SELL_NOW (before value drops further)
      4. Good condition + low depreciation → hold longer
      5. Active warranty → mention sell-before-expiry value benefit
      6. Old product + poor condition → SELL_NOW / DO_NOT_SELL
      7. Category-based baseline: smartphone(fast) > laptop(mid) > appliance(slow)

    Does NOT recalculate:
      - Product value   (from ValuationAgent)
      - Warranty status (derived from ProductProfile.warranty_end)
      - Repair decision (from RepairVsReplaceAgent)
    """

    def __init__(self, api_key: Optional[str] = None):
        groq_key = api_key or os.environ.get("GROQ_API_KEY")
        if not groq_key:
            raise ValueError("GROQ_API_KEY is not set.")

        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=groq_key,
        )

    # ── Helpers ────────────────────────────────────────────────────────────

    def _get_annual_rate(self, category: str) -> float:
        """Return the annual depreciation rate for the given product category."""
        cat = category.lower().strip()
        for key, rate in CATEGORY_ANNUAL_RATES.items():
            if key in cat or cat in key:
                return rate
        return DEFAULT_ANNUAL_RATE

    def _get_platform(self, category: str, estimated_value: float) -> str:
        """Return the best resale platform based on category and current value."""
        cat = category.lower()
        if any(k in cat for k in ("smartphone", "mobile", "phone")):
            return PLATFORM_MAP["smartphone_premium"] if estimated_value > 25000 else PLATFORM_MAP["smartphone_budget"]
        if any(k in cat for k in ("laptop", "notebook", "macbook")):
            return PLATFORM_MAP["laptop_premium"] if estimated_value > 35000 else PLATFORM_MAP["laptop_budget"]
        if any(k in cat for k in ("appliance", "refrigerator", "washing", "microwave")):
            return PLATFORM_MAP["appliance"]
        return PLATFORM_MAP["default"]

    def _get_best_time_str(self, recommendation: str) -> str:
        """Return a human-readable sell timing string."""
        today = date.today()
        if recommendation == "SELL_NOW":
            return "Immediately — list within the next 7 days"
        elif recommendation == "WAIT_3_MONTHS":
            target = today + timedelta(days=90)
            return f"In 3 months ({target.strftime('%B %Y')})"
        elif recommendation == "WAIT_6_MONTHS":
            target = today + timedelta(days=180)
            return f"In 6 months ({target.strftime('%B %Y')})"
        elif recommendation == "WAIT_12_MONTHS":
            target = today + timedelta(days=365)
            return f"In 12 months ({target.strftime('%B %Y')})"
        return "Not recommended — consider trade-in or recycling"

    def _calculate_future_values(
        self,
        recommendation: str,
        estimated_value: float,
        annual_rate: float,
    ) -> Tuple[float, float]:
        """
        Calculate:
          expected_future_value      → value at the recommended sell window
          expected_value_after_6_months → always at 6 months (for comparison)
        Uses compound monthly depreciation: value * (1 - monthly_rate)^months
        """
        monthly_rate = annual_rate / 12
        months_map = {
            "SELL_NOW": 0,
            "WAIT_3_MONTHS": 3,
            "WAIT_6_MONTHS": 6,
            "WAIT_12_MONTHS": 12,
            "DO_NOT_SELL": 0,
        }
        sell_months = months_map.get(recommendation, 0)
        future_val = estimated_value * ((1 - monthly_rate) ** sell_months)
        six_month_val = estimated_value * ((1 - monthly_rate) ** 6)
        return round(future_val, 2), round(six_month_val, 2)

    # ── Rule engine ────────────────────────────────────────────────────────

    def _apply_rules(
        self,
        product: ProductProfile,
        valuation: ValuationResult,
        insurance: InsuranceRecommendation,
        repair: RepairDecision,
    ) -> Tuple[str, str, float, str, List[str]]:
        """
        Apply the 7 business rules deterministically.
        Returns: (recommendation, urgency, confidence, rule_triggered, factors)
        """
        today = date.today()

        # ── Derived inputs ─────────────────────────────────────────────────
        depreciation_pct: float = (
            (product.purchase_price - valuation.estimated_value) / product.purchase_price * 100
            if product.purchase_price > 0 else 0.0
        )
        annual_rate: float = self._get_annual_rate(product.category)
        age_years: float = max((today - product.purchase_date).days / 365.25, 0.01)
        expected_depreciation_pct: float = annual_rate * age_years * 100
        is_rapid: bool = depreciation_pct > expected_depreciation_pct * 1.15  # 15% above norm

        is_premium: bool = product.brand.lower() in PREMIUM_BRANDS
        condition_poor: bool = product.condition.lower() in {"poor", "bad", "damaged", "broken"}
        condition_good: bool = product.condition.lower() in {"excellent", "good"}

        warranty_active: bool = bool(product.warranty_end and product.warranty_end >= today)
        remaining_warranty_months: int = (
            max(0, (product.warranty_end - today).days // 30)
            if product.warranty_end else 0
        )

        factors: List[str] = []

        # ── Rule 3: RepairDecision recommends REPLACE ──────────────────────
        # Sell immediately — further holding only deepens the loss
        if repair.recommendation in ["Replace", "Replace and resell", "Replace and recycle"]:
            factors.append(
                f"RepairVsReplaceAgent recommends {repair.recommendation} "
                f"(repair cost: Rs {repair.estimated_repair_cost:,.0f})"
            )
            factors.append(
                f"product value (Rs {valuation.estimated_value:,.0f}) will decline further if not sold now"
            )
            return (
                "SELL_NOW", "CRITICAL", 0.93,
                "Rule 3: Repair decision is REPLACE — sell immediately before value drops further",
                factors,
            )

        # ── Rule 6: Old product + poor condition ───────────────────────────
        if age_years >= 3 and condition_poor:
            factors.append(
                f"product is {age_years:.1f} years old in '{product.condition}' condition"
            )
            factors.append("resale value will become negligible if held longer")
            if valuation.estimated_value < product.purchase_price * 0.15:
                return (
                    "DO_NOT_SELL", "CRITICAL", 0.88,
                    "Rule 6: Very old, poor condition, negligible value — consider trade-in",
                    factors,
                )
            return (
                "SELL_NOW", "CRITICAL", 0.90,
                "Rule 6: Old product with poor condition — immediate resale recommended",
                factors,
            )

        # ── Rule 1 + 7: Rapid depreciation (non-premium) ──────────────────
        if is_rapid and not is_premium:
            factors.append(
                f"{product.category} loses ~{annual_rate:.0%}/year "
                f"but this product has already lost {depreciation_pct:.1f}% — above normal"
            )
            factors.append("selling soon minimises further loss")
            return (
                "SELL_NOW", "HIGH", 0.83,
                f"Rule 1+7: Above-average depreciation for {product.category} — sell soon",
                factors,
            )

        # ── Rule 5: Active warranty → sell-before-expiry benefit ──────────
        if warranty_active and condition_good:
            factors.append(
                f"warranty is still active ({remaining_warranty_months} months remaining) — "
                f"buyers pay a premium for warrantied devices"
            )
            if remaining_warranty_months <= 4:
                # Warranty expiring soon — sell in next 3 months
                factors.append(
                    "warranty expiring within 4 months — sell before it lapses to capture premium"
                )
                return (
                    "WAIT_3_MONTHS", "MEDIUM", 0.82,
                    f"Rule 5: Warranty expiring soon ({remaining_warranty_months} months) — sell before it lapses",
                    factors,
                )
            # Plenty of warranty left — hold for 6 months
            factors.append("holding with active warranty preserves buyer confidence and price")
            return (
                "WAIT_6_MONTHS", "LOW", 0.78,
                f"Rule 5: Active warranty ({remaining_warranty_months} months) — hold to sell with warranty advantage",
                factors,
            )

        # ── Rule 2 + 4: Premium brand + good condition + normal depreciation
        if is_premium and condition_good:
            if depreciation_pct < 25:
                factors.append(
                    f"premium brand ({product.brand}) retains value well — "
                    f"only {depreciation_pct:.1f}% depreciation so far"
                )
                factors.append("low depreciation means holding longer is financially sound")
                return (
                    "WAIT_12_MONTHS", "LOW", 0.76,
                    "Rule 2+4: Premium brand, good condition, low depreciation — hold up to 12 months",
                    factors,
                )
            factors.append(
                f"premium brand ({product.brand}) but moderate depreciation ({depreciation_pct:.1f}%)"
            )
            factors.append("sell within 6 months before depreciation accelerates")
            return (
                "WAIT_6_MONTHS", "MEDIUM", 0.73,
                "Rule 2+4: Premium brand but moderate depreciation — sell within 6 months",
                factors,
            )

        # ── Rule 7: Category baseline (non-premium, normal depreciation) ──
        factors.append(
            f"{product.category} depreciates at ~{annual_rate:.0%}/year "
            f"(Rs {valuation.estimated_value * annual_rate / 12:,.0f}/month)"
        )
        if annual_rate >= 0.30:
            # Smartphone-class — fast
            factors.append("high category depreciation — delay hurts resale value significantly")
            return (
                "WAIT_3_MONTHS", "HIGH", 0.75,
                f"Rule 7: {product.category} depreciates quickly ({annual_rate:.0%}/yr) — sell within 3 months",
                factors,
            )
        elif annual_rate >= 0.18:
            # Laptop/tablet-class — moderate
            factors.append("moderate depreciation — reasonable to wait 6 months for a better buyer")
            return (
                "WAIT_6_MONTHS", "MEDIUM", 0.72,
                f"Rule 7: {product.category} has moderate depreciation ({annual_rate:.0%}/yr) — sell within 6 months",
                factors,
            )
        else:
            # Appliance-class — slow
            factors.append("slow depreciation means product retains value — no rush to sell")
            return (
                "WAIT_12_MONTHS", "LOW", 0.70,
                f"Rule 7: {product.category} depreciates slowly ({annual_rate:.0%}/yr) — can hold 12 months",
                factors,
            )

    # ── LLM call — explanation text only ─────────────────────────────────

    def _generate_explanation(
        self,
        product: ProductProfile,
        valuation: ValuationResult,
        repair: RepairDecision,
        recommendation: str,
        best_time: str,
        annual_rate: float,
        depreciation_pct: float,
        rule_triggered: str,
        factors: List[str],
    ) -> str:
        """Single short LLM call to generate the human-readable 'explanation' field."""
        monthly_loss = valuation.estimated_value * (annual_rate / 12)
        prompt = RESALE_EXPLANATION_PROMPT.format(
            brand=product.brand,
            product_name=product.product_name,
            category=product.category,
            condition=product.condition,
            estimated_value=valuation.estimated_value,
            depreciation_pct=depreciation_pct,
            monthly_loss=monthly_loss,
            annual_rate=annual_rate,
            repair_decision=repair.recommendation,
            repair_cost_pct=(repair.estimated_repair_cost / valuation.estimated_value * 100) if valuation.estimated_value > 0 else 0.0,
            recommendation=recommendation,
            best_time_to_sell=best_time,
            rule_triggered=rule_triggered,
            factors="; ".join(factors),
        )
        response = self.llm.invoke([HumanMessage(content=prompt)])
        text = response.content
        cleaned = re.sub(r"```(?:json)?|```", "", text).strip()
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if not match:
            raise ValueError(f"No JSON in LLM explanation response: {text}")
        data = json.loads(match.group())
        return data.get("explanation", rule_triggered)

    # ── Public run method ──────────────────────────────────────────────────

    def run(
        self,
        product: ProductProfile,
        valuation: ValuationResult,
        insurance: InsuranceRecommendation,
        repair: RepairDecision,
    ) -> ResaleRecommendation:
        """
        Main execution method.

        Args:
            product   : ProductProfile — product data from user input.
            valuation : ValuationResult — from ValuationAgent (NOT recalculated).
            insurance : InsuranceRecommendation — from InsuranceAdvisorAgent (NOT recalculated).
            repair    : RepairDecision — from RepairVsReplaceAgent (NOT recalculated).

        Returns:
            ResaleRecommendation with timing, value projections, and explanation.
        """
        annual_rate = self._get_annual_rate(product.category)
        depreciation_pct = (
            (product.purchase_price - valuation.estimated_value) / product.purchase_price * 100
            if product.purchase_price > 0 else 0.0
        )

        try:
            # Step 1 — deterministic rule engine
            recommendation, urgency, confidence, rule_triggered, factors = self._apply_rules(
                product, valuation, insurance, repair
            )

            print(f"[ResaleTimingAgent] Rule: {rule_triggered}")
            print(f"[ResaleTimingAgent] Recommendation: {recommendation}  Urgency: {urgency}")

            # Step 2 — computed financial projections
            best_time = self._get_best_time_str(recommendation)
            expected_future_value, value_after_6_months = self._calculate_future_values(
                recommendation, valuation.estimated_value, annual_rate
            )
            depreciation_forecast = (
                f"~{annual_rate:.0%} per year for {product.category} — "
                f"Rs {valuation.estimated_value * annual_rate / 12:,.0f}/month loss"
            )
            platform = self._get_platform(product.category, valuation.estimated_value)

            # Step 3 — LLM writes the explanation
            explanation = self._generate_explanation(
                product, valuation, repair,
                recommendation, best_time,
                annual_rate, depreciation_pct,
                rule_triggered, factors,
            )

            return ResaleRecommendation(
                recommendation=recommendation,
                best_time_to_sell=best_time,
                expected_future_value=expected_future_value,
                expected_value_after_6_months=value_after_6_months,
                depreciation_forecast=depreciation_forecast,
                confidence=confidence,
                explanation=explanation,
                recommended_platform=platform,
                resale_urgency=urgency,
                factors_considered=factors,
            )

        except Exception as e:
            print(f"[ResaleTimingAgent] Error: {e}")
            # Fallback — rule engine always runs, LLM text is plain
            try:
                recommendation, urgency, confidence, rule_triggered, factors = self._apply_rules(
                    product, valuation, insurance, repair
                )
            except Exception:
                recommendation, urgency, confidence = "SELL_NOW", "HIGH", 0.1
                rule_triggered = "Fallback"
                factors = ["error during rule evaluation"]

            future_val, six_val = self._calculate_future_values(
                recommendation, valuation.estimated_value, annual_rate
            )
            return ResaleRecommendation(
                recommendation=recommendation,
                best_time_to_sell=self._get_best_time_str(recommendation),
                expected_future_value=future_val,
                expected_value_after_6_months=six_val,
                depreciation_forecast=f"~{annual_rate:.0%}/year for {product.category}",
                confidence=confidence,
                explanation=f"{rule_triggered}. LLM explanation unavailable: {e}",
                recommended_platform=self._get_platform(product.category, valuation.estimated_value),
                resale_urgency=urgency,
                factors_considered=factors,
            )
