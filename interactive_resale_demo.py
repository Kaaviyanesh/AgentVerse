"""
interactive_resale_demo.py
───────────────────────────
Interactive demo for the ResaleTimingAgent.

Modes:
  [1-5] Run one of 5 pre-built realistic scenarios (each gives a different recommendation)
  [6]   Enter your own data manually
  [0]   Run ALL 5 scenarios back-to-back

Each scenario pre-fills ALL four inputs:
  - ProductProfile
  - ValuationResult         (simulates ValuationAgent output)
  - InsuranceRecommendation (simulates InsuranceAdvisorAgent output)
  - RepairDecision          (simulates RepairVsReplaceAgent output)

Prints:
  - Current Estimated Value
  - Future Estimated Value (at recommended sell window)
  - Recommended Selling Time
  - Confidence
  - Explanation
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from datetime import date, datetime, timedelta
from agents.resale_agent import ResaleTimingAgent
from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.repair_decision import RepairDecision
from schemas.resale_recommendation import ResaleRecommendation

SEP  = "=" * 66
SEP2 = "-" * 66


# ── Pre-built Scenarios ────────────────────────────────────────────────────

SCENARIOS = [

    # ── Scenario 1: MacBook Air M2 — Premium, low depreciation ────────────
    # Rule 2+4: Premium brand + good condition + < 25% depreciation
    # → WAIT_12_MONTHS
    {
        "title"      : "MacBook Air M2 — Premium Apple Laptop, Low Depreciation",
        "expected"   : "WAIT_12_MONTHS",
        "rule"       : "Rule 2+4: Premium brand retains value — hold up to 12 months",
        "product"    : ProductProfile(
            product_id="resale-001",
            product_name="MacBook Air M2",
            brand="Apple",
            category="Laptop",
            purchase_price=114900.0,
            purchase_date=date(2024, 2, 1),
            condition="Excellent",
            warranty_end=date(2025, 1, 31),        # just expired
            estimated_repair_cost=8000.0,
            expected_remaining_life=5,
            spare_parts_available=True,
        ),
        "valuation"  : ValuationResult(
            estimated_value=92000.0,               # 20% depreciation
            confidence_score=0.90,
            reasoning="Apple laptops lose only 20% in the first 1.5 years due to strong brand retention.",
            factors_considered=["age", "brand", "condition", "macOS resale demand"],
        ),
        "insurance"  : InsuranceRecommendation(
            recommended_policy="AppleCare+ Extended (Expired)",
            estimated_premium=8500.0,
            coverage_details=["accidental damage", "battery service"],
            confidence_score=0.85,
            risk_score=0.25,
            reasoning="AppleCare+ expired — device is now out of warranty.",
        ),
        "repair"     : RepairDecision(
            decision="REPAIR",
            reason="Repair cost is only 8.7% of current value — very cost-effective.",
            confidence=0.92,
            repair_cost_percentage=8.7,
            expected_remaining_life=5,
            recommendation_summary="Repair is strongly recommended given the low cost.",
            estimated_repair_cost=8000.0,
            estimated_replace_cost=92000.0,
            factors_considered=["repair cost < 30%", "excellent condition", "premium brand"],
        ),
    },

    # ── Scenario 2: Old Android Phone — 4 years old, Poor condition ───────
    # Rule 6: Old product (≥3 yr) + poor condition → SELL_NOW
    {
        "title"      : "OnePlus 7T — 5-Year-Old Android, Poor Condition",
        "expected"   : "SELL_NOW",
        "rule"       : "Rule 6: Old product with poor condition — immediate resale",
        "product"    : ProductProfile(
            product_id="resale-002",
            product_name="OnePlus 7T",
            brand="OnePlus",
            category="Smartphone",
            purchase_price=37999.0,
            purchase_date=date(2020, 2, 1),
            condition="Poor",
            warranty_end=date(2021, 2, 1),         # long expired
            estimated_repair_cost=9500.0,
            expected_remaining_life=0,
            spare_parts_available=True,
        ),
        "valuation"  : ValuationResult(
            estimated_value=4500.0,                # 88% depreciation
            confidence_score=0.70,
            reasoning="5-year-old OnePlus in poor condition — ~88% depreciation; model discontinued.",
            factors_considered=["age", "condition", "brand", "market demand"],
        ),
        "insurance"  : InsuranceRecommendation(
            recommended_policy="No Active Policy",
            estimated_premium=0.0,
            coverage_details=["none"],
            confidence_score=0.10,
            risk_score=0.95,
            reasoning="No insurance available — discontinued model.",
        ),
        "repair"     : RepairDecision(
            decision="REPLACE",
            reason="Repair cost (Rs 9,500) exceeds current device value (Rs 4,500). Not justifiable.",
            confidence=0.95,
            repair_cost_percentage=211.1,
            expected_remaining_life=0,
            recommendation_summary="Replace the device — repair cost more than doubles current value.",
            estimated_repair_cost=9500.0,
            estimated_replace_cost=4500.0,
            factors_considered=["repair cost > 60%", "poor condition", "exceeded lifespan"],
        ),
    },

    # ── Scenario 3: Samsung QLED TV — Warranty expiring in 3 months ───────
    # Rule 5: Active warranty expiring soon (< 4 months) → WAIT_3_MONTHS
    {
        "title"      : "Samsung QLED TV — Warranty Expiring in 3 Months",
        "expected"   : "WAIT_3_MONTHS",
        "rule"       : "Rule 5: Sell before warranty expiry to capture warranty premium",
        "product"    : ProductProfile(
            product_id="resale-003",
            product_name="QLED 55 4K TV",
            brand="Samsung",
            category="Television",
            purchase_price=95000.0,
            purchase_date=date(2024, 1, 15),
            condition="Good",
            warranty_end=date.today() + timedelta(days=85),   # ~3 months left
            estimated_repair_cost=5000.0,
            expected_remaining_life=6,
            spare_parts_available=True,
        ),
        "valuation"  : ValuationResult(
            estimated_value=78000.0,               # 18% depreciation at 1.5 years
            confidence_score=0.82,
            reasoning="Samsung QLED TVs hold value well; 18% depreciation in 1.5 years is below average.",
            factors_considered=["age", "brand", "condition", "4K demand"],
        ),
        "insurance"  : InsuranceRecommendation(
            recommended_policy="Samsung SmartCare (Expiring Soon)",
            estimated_premium=4500.0,
            coverage_details=["panel replacement", "electrical fault"],
            confidence_score=0.80,
            risk_score=0.30,
            reasoning="Policy covers panel and electrical faults — good value while active.",
        ),
        "repair"     : RepairDecision(
            decision="REPAIR",
            reason="Repair cost is only 6.4% of current value — well below the 30% threshold.",
            confidence=0.90,
            repair_cost_percentage=6.4,
            expected_remaining_life=6,
            recommendation_summary="Repair is cost-effective given the low repair-to-value ratio.",
            estimated_repair_cost=5000.0,
            estimated_replace_cost=78000.0,
            factors_considered=["repair cost < 30%", "good condition", "premium brand"],
        ),
    },

    # ── Scenario 4: Dell XPS 13 — Active warranty 15 months remaining ─────
    # Rule 5: Warranty active with plenty remaining → WAIT_6_MONTHS
    {
        "title"      : "Dell XPS 13 — Active Warranty (15 Months Remaining)",
        "expected"   : "WAIT_6_MONTHS",
        "rule"       : "Rule 5: Hold and sell with active warranty for higher resale value",
        "product"    : ProductProfile(
            product_id="resale-004",
            product_name="XPS 13 9340",
            brand="Dell",
            category="Laptop",
            purchase_price=125000.0,
            purchase_date=date(2024, 5, 1),
            condition="Good",
            warranty_end=date.today() + timedelta(days=460),  # ~15 months remaining
            estimated_repair_cost=7000.0,
            expected_remaining_life=5,
            spare_parts_available=True,
        ),
        "valuation"  : ValuationResult(
            estimated_value=98000.0,               # 21.6% depreciation at 1.2 years
            confidence_score=0.88,
            reasoning="Dell XPS premium line depreciates ~18% in year 1; 21.6% slightly above but expected.",
            factors_considered=["age", "condition", "brand", "corporate demand"],
        ),
        "insurance"  : InsuranceRecommendation(
            recommended_policy="Dell ProSupport Plus (Active)",
            estimated_premium=9000.0,
            coverage_details=["hardware support", "next-day on-site", "accidental damage"],
            confidence_score=0.88,
            risk_score=0.20,
            reasoning="Dell ProSupport is transferable — adds value to the resale listing.",
        ),
        "repair"     : RepairDecision(
            decision="REPAIR",
            reason="Repair cost is only 7.1% of current value and warranty is active.",
            confidence=0.94,
            repair_cost_percentage=7.1,
            expected_remaining_life=5,
            recommendation_summary="Repair under warranty — no out-of-pocket cost.",
            estimated_repair_cost=7000.0,
            estimated_replace_cost=98000.0,
            factors_considered=["warranty active", "repair cost < 30%", "premium brand"],
        ),
    },

    # ── Scenario 5: LG Washing Machine — 5 yrs old, Poor condition ────────
    # Rule 6: Age ≥ 3 + Poor condition + value < 15% of purchase → DO_NOT_SELL
    {
        "title"      : "LG Washing Machine — 5 Years Old, Poor Condition",
        "expected"   : "DO_NOT_SELL",
        "rule"       : "Rule 6: Negligible resale value — trade-in or recycle",
        "product"    : ProductProfile(
            product_id="resale-005",
            product_name="6.5kg Front Load Washing Machine",
            brand="LG",
            category="Home Appliance",
            purchase_price=45000.0,
            purchase_date=date(2019, 8, 1),
            condition="Poor",
            warranty_end=date(2021, 8, 1),         # long expired
            estimated_repair_cost=12000.0,
            expected_remaining_life=0,
            spare_parts_available=True,
        ),
        "valuation"  : ValuationResult(
            estimated_value=4500.0,                # ~90% depreciation at 5+ years, poor condition
            confidence_score=0.65,
            reasoning="5-year-old appliance in poor condition — ~90% depreciation; limited buyer demand.",
            factors_considered=["age", "condition", "appliance_category", "market_demand"],
        ),
        "insurance"  : InsuranceRecommendation(
            recommended_policy="No Active Policy",
            estimated_premium=0.0,
            coverage_details=["none"],
            confidence_score=0.10,
            risk_score=0.90,
            reasoning="No insurance available for a 5-year-old appliance in poor condition.",
        ),
        "repair"     : RepairDecision(
            decision="REPAIR",
            reason="Repair cost (Rs 12,000) exceeds the estimated value (Rs 4,500). Not financially sound.",
            confidence=0.40,
            repair_cost_percentage=266.7,
            expected_remaining_life=0,
            recommendation_summary="Repair is not justifiable — consider replacement or trade-in.",
            estimated_repair_cost=12000.0,
            estimated_replace_cost=4500.0,
            factors_considered=["repair cost > 200% of value", "poor condition", "exceeded lifespan"],
        ),
    },
]


# ── Display helpers ────────────────────────────────────────────────────────

def wrap(text: str, width: int = 58, indent: str = "    ") -> str:
    """Word-wrap a long string for clean terminal display."""
    words = text.split()
    lines, line = [], []
    for word in words:
        line.append(word)
        if len(" ".join(line)) > width:
            lines.append(indent + " ".join(line[:-1]))
            line = [word]
    if line:
        lines.append(indent + " ".join(line))
    return "\n".join(lines)


URGENCY_ICON = {
    "LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🟠", "CRITICAL": "🔴"
}

REC_LABEL = {
    "SELL_NOW":       "SELL IMMEDIATELY",
    "WAIT_3_MONTHS":  "WAIT 3 MONTHS",
    "WAIT_6_MONTHS":  "WAIT 6 MONTHS",
    "WAIT_12_MONTHS": "WAIT 12 MONTHS",
    "DO_NOT_SELL":    "DO NOT SELL — Trade-in / Recycle",
}


def print_inputs(
    product: ProductProfile,
    valuation: ValuationResult,
    insurance: InsuranceRecommendation,
    repair: RepairDecision,
):
    today = date.today()
    warranty_active = product.warranty_end and product.warranty_end >= today
    remaining_months = (
        max(0, (product.warranty_end - today).days // 30)
        if product.warranty_end else 0
    )
    warranty_str = (
        f"ACTIVE  ({remaining_months} months remaining)"
        if warranty_active else "EXPIRED"
    )
    dep_pct = (
        (product.purchase_price - valuation.estimated_value) / product.purchase_price * 100
        if product.purchase_price > 0 else 0
    )

    print(f"\n  {'── INPUTS ──':^62}")
    print(SEP2)
    print(f"  Product          : {product.brand} {product.product_name}")
    print(f"  Category         : {product.category}")
    print(f"  Condition        : {product.condition}")
    print(f"  Purchase Price   : Rs {product.purchase_price:>10,.2f}")
    print(f"  Current Value    : Rs {valuation.estimated_value:>10,.2f}  "
          f"({dep_pct:.1f}% depreciated)  [from ValuationAgent]")
    print(f"  Warranty Status  : {warranty_str}  [from InsuranceAdvisorAgent]")
    print(f"  Repair Decision  : {repair.decision}  "
          f"(repair cost: {repair.repair_cost_percentage:.1f}%)  [from RepairVsReplaceAgent]")
    print(f"  Insurance Policy : {insurance.recommended_policy}")


def print_result(result: ResaleRecommendation):
    icon = URGENCY_ICON.get(result.resale_urgency, "")
    label = REC_LABEL.get(result.recommendation, result.recommendation)

    print(f"\n  {'── RESALE RECOMMENDATION ──':^62}")
    print(SEP2)
    print(f"  Recommendation      : {label}")
    print(f"  Best Time to Sell   : {result.best_time_to_sell}")
    print(f"  Urgency             : {icon} {result.resale_urgency}")
    print(f"  Confidence          : {result.confidence:.0%}")
    print()
    print(f"  ── Value Projections ──")
    print(f"  Current Est. Value  : Rs {result.expected_future_value + (result.expected_future_value * 0):>10,.2f}")
    # Note: expected_future_value IS the value at the sell window
    print(f"  Future Est. Value   : Rs {result.expected_future_value:>10,.2f}  (at recommended sell time)")
    print(f"  Value After 6 Months: Rs {result.expected_value_after_6_months:>10,.2f}")
    print(f"  Depreciation Rate   : {result.depreciation_forecast}")
    print()
    print(f"  Recommended Platform: {result.recommended_platform}")
    print()
    print(f"  Explanation:")
    print(wrap(result.explanation, width=58, indent="    "))
    print()
    print(f"  Key Factors:")
    for f in result.factors_considered:
        print(f"    - {f}")


# ── Input helpers ──────────────────────────────────────────────────────────

def get_float(prompt: str, default: float = 0.0) -> float:
    raw = input(prompt).strip()
    try:
        return float(raw) if raw else default
    except ValueError:
        print("  Invalid number. Using default.")
        return default


def get_int(prompt: str, default=None):
    raw = input(prompt).strip()
    if not raw and default is not None:
        return default
    try:
        return int(raw)
    except ValueError:
        print("  Invalid integer. Using default.")
        return default


def get_date(prompt: str, default: date = None) -> date:
    raw = input(prompt).strip()
    if not raw and default:
        return default
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        print("  Invalid date. Using today.")
        return date.today()


def get_bool(prompt: str, default: bool = True) -> bool:
    raw = input(prompt + " (y/n): ").strip().lower()
    if raw in ("y", "yes"):
        return True
    if raw in ("n", "no"):
        return False
    return default


def get_choice(prompt: str, choices: list, default: str) -> str:
    raw = input(f"{prompt} ({'/'.join(choices)}) [{default}]: ").strip()
    return raw if raw in choices else default


# ── Manual entry mode ──────────────────────────────────────────────────────

def run_manual(agent: ResaleTimingAgent):
    print(f"\n{SEP}")
    print("  MANUAL ENTRY MODE")
    print(SEP)

    # Product
    print("\n  -- ProductProfile --")
    product_name   = input("  Product Name                         : ").strip()
    brand          = input("  Brand                                : ").strip()
    category       = input("  Category (Smartphone/Laptop/etc.)    : ").strip()
    purchase_price = get_float("  Purchase Price (Rs)                  : ")
    purchase_date  = get_date("  Purchase Date (YYYY-MM-DD)           : ", date(2022, 1, 1))
    condition      = get_choice("  Condition", ["Excellent", "Good", "Fair", "Poor"], "Good")
    warranty_end   = get_date("  Warranty End Date (YYYY-MM-DD)       : ", date(2020, 1, 1))

    product = ProductProfile(
        product_id="manual-resale-001",
        product_name=product_name,
        brand=brand,
        category=category,
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        condition=condition,
        warranty_end=warranty_end,
    )

    # Valuation
    print("\n  -- ValuationResult (from ValuationAgent) --")
    est_value      = get_float("  Estimated Current Value (Rs)         : ")
    val_confidence = get_float("  Valuation Confidence (0.0–1.0)       : ", 0.80)
    val_reasoning  = input("  Brief Reasoning                      : ").strip() or "Standard depreciation."

    valuation = ValuationResult(
        estimated_value=est_value,
        confidence_score=val_confidence,
        reasoning=val_reasoning,
        factors_considered=["age", "condition", "brand"],
    )

    # Insurance
    print("\n  -- InsuranceRecommendation (from InsuranceAdvisorAgent) --")
    policy_name  = input("  Policy Name (or 'No Policy')         : ").strip() or "No Policy"
    premium      = get_float("  Premium Amount (Rs, 0 if none)        : ")
    coverage_raw = input("  Coverage items (comma-separated)      : ").strip()
    coverage     = [c.strip() for c in coverage_raw.split(",")] if coverage_raw else ["none"]
    risk_score   = get_float("  Risk Score (0.0–1.0)                  : ", 0.50)

    insurance = InsuranceRecommendation(
        recommended_policy=policy_name,
        estimated_premium=premium,
        coverage_details=coverage,
        confidence_score=0.75,
        risk_score=risk_score,
        reasoning="User-provided insurance data.",
    )

    # Repair decision
    print("\n  -- RepairDecision (from RepairVsReplaceAgent) --")
    r_decision = get_choice("  Decision", ["REPAIR", "REPLACE", "INSURE_AND_REPAIR"], "REPAIR")
    r_cost_pct = get_float("  Repair Cost as % of current value    : ", 20.0)
    r_life     = get_int("  Expected Remaining Life (years)       : ", 3)
    r_reason   = input("  Brief Repair Reason                   : ").strip() or "Standard assessment."

    repair = RepairDecision(
        decision=r_decision,
        reason=r_reason,
        confidence=0.85,
        repair_cost_percentage=r_cost_pct,
        expected_remaining_life=r_life,
        recommendation_summary=f"{r_decision} recommended.",
        estimated_repair_cost=est_value * r_cost_pct / 100,
        estimated_replace_cost=est_value,
        factors_considered=["user-provided"],
    )

    print(f"\n{SEP}")
    print("  Running ResaleTimingAgent...")
    print(SEP)
    print_inputs(product, valuation, insurance, repair)
    result = agent.run(product, valuation, insurance, repair)
    print(SEP)
    print_result(result)


# ── Main menu ──────────────────────────────────────────────────────────────

def main():
    agent = ResaleTimingAgent()

    print(SEP)
    print("   AgentVerse — ResaleTimingAgent Demo")
    print("   Consumes: ProductProfile + ValuationResult +")
    print("             InsuranceRecommendation + RepairDecision")
    print(SEP)
    print()
    print("  Choose a mode:")
    print()
    for i, s in enumerate(SCENARIOS, 1):
        print(f"  [{i}] {s['title']}")
        print(f"      Expected: {s['expected']:15s}  |  {s['rule']}")
        print()
    print("  [6]  Enter your own data manually")
    print("  [0]  Run ALL 5 scenarios back-to-back")
    print()

    choice = input("  Your choice: ").strip()

    if choice == "0":
        scenarios_to_run = list(range(5))
    elif choice == "6":
        run_manual(agent)
        return
    elif choice in ("1", "2", "3", "4", "5"):
        scenarios_to_run = [int(choice) - 1]
    else:
        print("  Invalid choice. Exiting.")
        return

    for idx in scenarios_to_run:
        s = SCENARIOS[idx]
        print(f"\n{SEP}")
        print(f"  SCENARIO {idx + 1} of 5: {s['title']}")
        print(f"  Rule  : {s['rule']}")
        print(f"  Expect: {s['expected']}")
        print(SEP)

        print_inputs(s["product"], s["valuation"], s["insurance"], s["repair"])

        print(f"\n  Running ResaleTimingAgent...")
        result = agent.run(s["product"], s["valuation"], s["insurance"], s["repair"])

        match = "✅ CORRECT" if result.recommendation == s["expected"] else f"⚠  Got {result.recommendation} (expected {s['expected']})"
        print(f"\n  Result: {match}")
        print(SEP)
        print_result(result)

    print(f"\n{SEP}")
    print("  Demo Complete.")
    print(SEP)


if __name__ == "__main__":
    main()
