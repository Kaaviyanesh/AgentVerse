from datetime import datetime, date
from schemas.product import ProductProfile
from agents.valuation_agent import ValuationAgent

def get_valid_date(prompt: str) -> date:
    while True:
        date_str = input(prompt).strip()
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            print("  [!] Invalid format. Please use YYYY-MM-DD.")

def get_valid_float(prompt: str) -> float:
    while True:
        val_str = input(prompt).strip()
        try:
            return float(val_str)
        except ValueError:
            print("  [!] Invalid number. Please enter a valid decimal.")

def run_interactive_demo():
    print("=" * 60)
    print(" Interactive Valuation Agent Demo ")
    print("=" * 60)
    print("\nPlease enter the details for the product you want to evaluate.\n")

    try:
        # Gather inputs
        product_name = input("Product Name (e.g., iPhone 13): ").strip() or "Generic Product"
        brand = input("Brand (e.g., Apple): ").strip() or "Unknown"
        category = input("Category (e.g., Electronics): ").strip() or "General"
        
        purchase_price = get_valid_float("Purchase Price (₹): ")
        purchase_date = get_valid_date("Purchase Date (YYYY-MM-DD): ")
        
        condition = input("Condition (e.g., Good, Fair): ").strip() or "Good"
        warranty_end = get_valid_date("Warranty End Date (YYYY-MM-DD): ")

        # Construct the model
        user_product = ProductProfile(
            product_id="MANUAL-001",
            product_name=product_name,
            brand=brand,
            category=category,
            purchase_price=purchase_price,
            purchase_date=purchase_date,
            condition=condition,
            warranty_end=warranty_end
        )

        print("\n[System] Submitting product profile to Valuation Agent...\n")
        
        # Run the agent
        agent = ValuationAgent()
        result = agent.run(user_product)
        
        print("---  Valuation Agent Decision ---")
        print(f"Estimated Value:   ₹{result.estimated_value:,.2f}")
        print(f"Confidence Score:  {result.confidence_score * 100:.1f}%")
        print(f"Reasoning:         {result.reasoning}")
        print("Factors Considered:")
        for factor in result.factors_considered:
            print(f"  - {factor}")
            
        print("\n" + "=" * 60)
        print("Demo Complete.")

    except KeyboardInterrupt:
        print("\nDemo cancelled by user.")

if __name__ == "__main__":
    run_interactive_demo()
