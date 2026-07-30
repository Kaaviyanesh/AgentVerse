from datetime import date
from schemas.product import ProductProfile
from agents.valuation_agent import ValuationAgent

def run_demo():
    print("=" * 60)
    print(" Welcome to the Valuation Agent Demo (Judge's Panel) ")
    print("=" * 60)
    print("\n[System] Initializing a high-value sample product...\n")

    # Sample product to present
    sample_product = ProductProfile(
        product_id="DEMO-8921",
        product_name="Tesla Model 3 Long Range",
        brand="Tesla",
        category="Automotive",
        purchase_price=55000.0,
        purchase_date=date(2021, 6, 1),
        condition="Excellent",
        warranty_end=date(2025, 6, 1)
    )

    print("---  Product Details to Evaluate ---")
    for key, value in sample_product.model_dump().items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n[System] Submitting product profile to Valuation Agent...\n")
    
    # Run the agent
    agent = ValuationAgent()
    result = agent.run(sample_product)
    
    print("---  Valuation Agent Decision ---")
    print(f"Estimated Value:   ${result.estimated_value:,.2f}")
    print(f"Confidence Score:  {result.confidence_score * 100:.1f}%")
    print(f"Reasoning:         {result.reasoning}")
    print("Factors Considered:")
    for factor in result.factors_considered:
        print(f"  - {factor}")
        
    print("\n" + "=" * 60)
    print("Demo Complete.")

if __name__ == "__main__":
    run_demo()
