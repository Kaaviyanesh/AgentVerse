import sys
sys.stdout.reconfigure(encoding='utf-8')

from datetime import date
from agents.repair_agent import RepairVsReplaceAgent
from schemas.damage_report import DamageReport
from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation

# A list of scenarios to test the AI Reasoning agent
SCENARIOS = [
    {
        "title": "iPhone 15 Pro — Under Active Warranty",
        "expected": "Repair under warranty",
        "product": ProductProfile(
            product_id="scen-001",
            product_name="iPhone 15 Pro",
            brand="Apple",
            category="Smartphone",
            purchase_price=134900.0,
            purchase_date=date(2024, 2, 10),
            condition="Good",
            warranty_end=date(2026, 2, 10),
        ),
        "valuation": ValuationResult(
            estimated_value=100000.0,
            confidence_score=0.90,
            reasoning="Premium brand, 1 year old.",
            factors_considered=["age", "brand"],
        ),
        "insurance": InsuranceRecommendation(
            recommended_policy="Apple Care+ (1 Year Remaining)",
            estimated_premium=8000.0,
            coverage_details=["screen repair"],
            confidence_score=0.92,
            risk_score=0.30,
            reasoning="Apple Care+ is active.",
        ),
        "damage": DamageReport(
            problem_description="The screen shattered after dropping it. Touch still works, but it needs a replacement.",
            image_paths=[]
        )
    },
    {
        "title": "Dell Inspiron — Motherboard Failure, Old",
        "expected": "Replace",
        "product": ProductProfile(
            product_id="scen-002",
            product_name="Inspiron 15 3000",
            brand="Dell",
            category="Laptop",
            purchase_price=55000.0,
            purchase_date=date(2018, 8, 1),
            condition="Poor",
            warranty_end=date(2019, 8, 1),
        ),
        "valuation": ValuationResult(
            estimated_value=8000.0,
            confidence_score=0.78,
            reasoning="Old laptop.",
            factors_considered=["age", "condition"],
        ),
        "insurance": InsuranceRecommendation(
            recommended_policy="None",
            estimated_premium=0.0,
            coverage_details=["none"],
            confidence_score=0.10,
            risk_score=0.80,
            reasoning="No policy.",
        ),
        "damage": DamageReport(
            problem_description="Water was spilled on the keyboard. It will not power on at all. Repair shop said motherboard is dead.",
            image_paths=[]
        )
    },
]


agent = RepairVsReplaceAgent()
print("=== Scenario Verification (AI Reasoning) ===\n")

decisions = []
for i, s in enumerate(SCENARIOS, 1):
    print(f"{'='*60}")
    print(f"Scenario {i}: {s['title']}")
    print(f"Expected to lean towards: {s['expected']}")
    print(f"{'='*60}")

    result = agent.run(s["product"], s["damage"], s["valuation"], s["insurance"])
    decisions.append(result.recommendation)

    val    = s["valuation"].estimated_value
    today  = date.today()
    warranty_end = s["product"].warranty_end
    wstatus = "ACTIVE" if warranty_end and warranty_end >= today else "EXPIRED"

    print(f"  Est. Value       : Rs {val:,.2f}")
    print(f"  Warranty         : {wstatus}")
    print(f"  AI Decision      : {result.recommendation}")
    print(f"  Confidence       : {result.confidence_score:.0%}")
    print(f"  Damage Summary   : {result.damage_summary}")
    print(f"  Est. Repair Cost : Rs {result.estimated_repair_cost:,.2f}")
    print(f"  Summary          : {result.final_recommendation_summary}")
    print()

print(f"{'='*60}")
print(f"Unique decisions: {set(decisions)}")
print(f"All scenarios done.")
