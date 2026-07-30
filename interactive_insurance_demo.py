import sys
sys.stdout.reconfigure(encoding='utf-8')

from datetime import datetime
from schemas.product import ProductProfile
from agents.valuation_agent import ValuationAgent
from agents.insurance_agent import InsuranceAdvisorAgent


SEP = "=" * 62


def get_date(prompt: str):
    raw = input(prompt).strip()
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        print("  ⚠  Invalid date format. Skipping this field.")
        return None


def get_float(prompt: str, default: float = 0.0) -> float:
    raw = input(prompt).strip()
    try:
        return float(raw) if raw else default
    except ValueError:
        print("  ⚠  Invalid number. Using default.")
        return default


def main():
    print(SEP)
    print("  AgentVerse — Insurance & Warranty Advisor Pipeline")
    print("  (ValuationAgent → InsuranceAdvisorAgent + Tavily Search)")
    print(SEP)
    print()

    # ── Step 1: Collect Product Details ───────────────────────────
    print("📋  Enter the product details:")
    print()
    product_name  = input("  Product Name  (e.g., Lenovo LOQ 16IRH8): ").strip()
    brand         = input("  Brand         (e.g., Lenovo)            : ").strip()
    category      = input("  Category      (e.g., Laptop)            : ").strip()
    purchase_price= get_float("  Purchase Price (₹)                     : ")
    purchase_date = get_date("  Purchase Date  (YYYY-MM-DD)            : ")
    condition     = input("  Condition     (e.g., Good / Fair / Poor): ").strip()
    warranty_end  = get_date("  Warranty End   (YYYY-MM-DD)            : ")
    market_price  = get_float("  Current Market Price (₹, 0 if unknown) : ")

    product = ProductProfile(
        product_id="demo-001",
        product_name=product_name,
        brand=brand,
        category=category,
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        condition=condition,
        warranty_end=warranty_end,
        market_price=market_price if market_price > 0 else None,
    )

    # ── Step 2: Run ValuationAgent ────────────────────────────────
    print()
    print(SEP)
    print("  STEP 1 — Running ValuationAgent (Groq LLM)...")
    print(SEP)
    valuation_agent = ValuationAgent()
    valuation = valuation_agent.run(product)

    print()
    print("  ✅  Valuation complete:")
    print(f"     Estimated Value  : ₹{valuation.estimated_value:,.2f}")
    print(f"     Confidence Score : {valuation.confidence_score * 100:.1f}%")
    print(f"     Reasoning        : {valuation.reasoning}")
    print(f"     Factors          : {', '.join(valuation.factors_considered)}")

    # ── Step 3: Run InsuranceAdvisorAgent (LangGraph + Tavily) ────
    print()
    print(SEP)
    print("  STEP 2 — Running InsuranceAdvisorAgent (LangGraph + Tavily)")
    print("           Searching the web for real plans, prices & brand data...")
    print(SEP)
    insurance_agent = InsuranceAdvisorAgent()
    recommendation  = insurance_agent.run(product, valuation)

    # ── Step 4: Display Results ───────────────────────────────────
    print()
    print(SEP)
    print("  📋  INSURANCE / WARRANTY RECOMMENDATION")
    print(SEP)
    print(f"  Recommended Policy : {recommendation.recommended_policy}")
    print(f"  Estimated Premium  : ₹{recommendation.estimated_premium:,.2f}")
    print(f"  Confidence Score   : {recommendation.confidence_score * 100:.1f}%")
    print(f"  Risk Score         : {recommendation.risk_score * 100:.1f}%")
    print()
    print("  Coverage Details:")
    for detail in recommendation.coverage_details:
        print(f"    • {detail}")
    print()
    print("  Explanation:")
    # Word-wrap the reasoning for readability
    words = recommendation.reasoning.split()
    line, lines = [], []
    for word in words:
        line.append(word)
        if len(" ".join(line)) > 70:
            lines.append("    " + " ".join(line[:-1]))
            line = [word]
    if line:
        lines.append("    " + " ".join(line))
    print("\n".join(lines))

    print()
    print(SEP)
    print("  Demo Complete.")
    print(SEP)


if __name__ == "__main__":
    main()
