"""
interactive_repair_demo.py
──────────────────────────
Interactive demo for the RepairVsReplaceAgent (AI Reasoning).
"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

from datetime import date, datetime
from agents.repair_agent import RepairVsReplaceAgent
from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.repair_decision import RepairDecision
from schemas.damage_report import DamageReport

SEP  = "=" * 64
SEP2 = "-" * 64


# ── Display helpers ────────────────────────────────────────────────────────

def wrap(text: str, width: int = 60, indent: str = "    ") -> str:
    """Word-wrap a long string for clean terminal output."""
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


def print_inputs(product: ProductProfile, damage: DamageReport, valuation: ValuationResult,
                 insurance: InsuranceRecommendation):
    today = date.today()
    warranty_active = product.warranty_end and product.warranty_end >= today
    remaining_months = (
        max(0, (product.warranty_end - today).days // 30)
        if product.warranty_end else 0
    )
    warranty_str = (
        f"ACTIVE ({remaining_months} months left)"
        if warranty_active else "EXPIRED"
    )

    print(f"\n  {'INPUTS':^60}")
    print(SEP2)
    print(f"  Product        : {product.brand} {product.product_name} ({product.category})")
    print(f"  Condition      : {product.condition}")
    print(f"  Purchase Price : Rs {product.purchase_price:>10,.2f}")
    print(f"  Estimated Value: Rs {valuation.estimated_value:>10,.2f}   "
          f"(confidence {valuation.confidence_score:.0%})")
    print(f"  Damage Report  : {damage.problem_description}")
    print(f"  Warranty       : {warranty_str}")
    print(f"  Insurance      : {insurance.recommended_policy}")
    print(f"  Coverage       : {', '.join(insurance.coverage_details)}")


def print_result(result: RepairDecision):
    print(f"\n  {'DECISION':^60}")
    print(SEP2)
    print(f"  Recommendation : {result.recommendation}")
    print(f"  Confidence     : {result.confidence_score:.0%}")
    print(f"  Est. Repair    : Rs {result.estimated_repair_cost:,.2f}")
    print(f"  Current Value  : Rs {result.current_market_value:,.2f}")
    print(f"  Est. Resale    : Rs {result.estimated_resale_value:,.2f}")
    print()
    print("  Damage Summary:")
    print(wrap(result.damage_summary, width=58, indent="    "))
    print()
    print("  Detailed Reasoning:")
    print(wrap(result.detailed_reasoning, width=58, indent="    "))
    print()
    print("  Financial Comparison:")
    print(wrap(result.financial_comparison, width=58, indent="    "))
    print()
    print("  Warranty Impact:")
    print(wrap(result.warranty_impact, width=58, indent="    "))
    print()
    print("  Summary:")
    print(wrap(result.final_recommendation_summary, width=58, indent="    "))


# ── Manual entry ───────────────────────────────────────────────────────────

def get_float(prompt: str, default: float = 0.0) -> float:
    raw = input(prompt).strip()
    try:
        return float(raw) if raw else default
    except ValueError:
        print("  Invalid number. Using default.")
        return default


def get_int(prompt: str, default: int = None):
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


def run_manual(agent: RepairVsReplaceAgent):
    print(f"\n{SEP}")
    print("  MANUAL ENTRY MODE")
    print(SEP)

    print("\n  -- Product Details --")
    product_name   = input("  Product Name            : ").strip() or "Generic Product"
    brand          = input("  Brand                   : ").strip() or "Unknown"
    category       = input("  Category                : ").strip() or "Electronics"
    purchase_price = get_float("  Purchase Price (Rs)     : ", 50000.0)
    purchase_date  = get_date("  Purchase Date (YYYY-MM-DD): ", date(2022, 1, 1))
    condition      = input("  Condition (Good/Fair/Poor): ").strip() or "Good"
    warranty_end   = get_date("  Warranty End (YYYY-MM-DD) : ", date(2020, 1, 1))

    product = ProductProfile(
        product_id="manual-001",
        product_name=product_name,
        brand=brand,
        category=category,
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        condition=condition,
        warranty_end=warranty_end,
    )

    print("\n  -- Damage Report --")
    problem = input("  Describe the issue      : ").strip() or "The screen is broken."
    damage = DamageReport(
        problem_description=problem,
        image_paths=[]
    )

    print("\n  -- Valuation (from ValuationAgent) --")
    estimated_value    = get_float("  Estimated Current Value (Rs)   : ", purchase_price * 0.5)
    val_confidence     = get_float("  Valuation Confidence (0.0-1.0) : ", 0.80)
    val_reasoning      = input("  Valuation Reasoning (brief)    : ").strip() or "Standard depreciation."

    valuation = ValuationResult(
        estimated_value=estimated_value,
        confidence_score=val_confidence,
        reasoning=val_reasoning,
        factors_considered=["age", "condition", "brand"],
    )

    print("\n  -- Insurance (from InsuranceAdvisorAgent) --")
    policy_name      = input("  Policy Name                           : ").strip() or "No Policy"
    premium          = get_float("  Premium (Rs, 0 if none)               : ")
    coverage_input   = input("  Coverage (comma-separated items)      : ").strip()
    coverage_details = [c.strip() for c in coverage_input.split(",")] if coverage_input else ["none"]
    ins_risk         = get_float("  Risk Score (0.0-1.0)                  : ", 0.50)

    insurance = InsuranceRecommendation(
        recommended_policy=policy_name,
        estimated_premium=premium,
        coverage_details=coverage_details,
        confidence_score=0.75,
        risk_score=ins_risk,
        reasoning="User-provided insurance data.",
    )

    print(f"\n{SEP}")
    print("  Running RepairVsReplaceAgent AI...")
    print(SEP)
    print_inputs(product, damage, valuation, insurance)
    result = agent.run(product, damage, valuation, insurance)
    print(SEP)
    print_result(result)


# ── Main menu ──────────────────────────────────────────────────────────────

def main():
    agent = RepairVsReplaceAgent()

    print(SEP)
    print("   AgentVerse — RepairVsReplaceAgent (AI Reasoning) Demo")
    print("   Consumes: ProductProfile + DamageReport + ValuationResult + InsuranceRecommendation")
    print(SEP)
    print()
    print("  [1]  Enter your own product and damage report manually")
    print("  [0]  Exit")
    print()

    choice = input("  Your choice: ").strip()

    if choice == "1":
        run_manual(agent)
    else:
        print("  Exiting.")
        return

    print(SEP)
    print("  Demo Complete.")
    print(SEP)


if __name__ == "__main__":
    main()
