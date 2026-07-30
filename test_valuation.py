from datetime import date
from schemas.product import ProductProfile
from agents.valuation_agent import ValuationAgent

def test_valuation_scenario():
    # ---------------------------------------------------------
    # MODIFY THESE VALUES BELOW TO TEST DIFFERENT SCENARIOS
    # ---------------------------------------------------------
    product = ProductProfile(
        product_id="TEST-MAC-001",
        product_name="MacBook Air M2",
        brand="Apple",  # Try changing this to a non-premium brand like "Lenovo" or "Acer"
        category="Laptop",
        purchase_price=100000.0,
        purchase_date=date(2024, 1, 10),  # Try making it older to see depreciation
        condition="Good",  # Try "New", "Excellent", "Fair", or "Poor"
        warranty_end=date(2025, 1, 10),
        
        # Optional fields (set to a float to override standard depreciation):
        estimated_repair_cost=None,
        market_price=None 
    )

    print("--- Testing Profile ---")
    for key, value in product.model_dump().items():
        print(f"{key}: {value}")
        
    print("\n--- Running Valuation Agent ---\n")
    agent = ValuationAgent()
    result = agent.run(product)
    
    print("--- Result ---")
    print(f"Estimated Value:   Rs {result.estimated_value:,.2f}")
    print(f"Confidence Score:  {result.confidence_score * 100:.1f}%")
    print(f"Reasoning:         {result.reasoning}")
    print("\nFactors Considered:")
    for factor in result.factors_considered:
        print(f"  - {factor}")

if __name__ == "__main__":
    test_valuation_scenario()
