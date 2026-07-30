import sys
sys.stdout.reconfigure(encoding='utf-8')

from agents.resale_agent import ResaleTimingAgent
from interactive_resale_demo import SCENARIOS

agent = ResaleTimingAgent()
print("=== Resale Scenario Verification ===\n")

all_passed = True
for i, s in enumerate(SCENARIOS, 1):
    result = agent.run(s["product"], s["valuation"], s["insurance"], s["repair"])
    match  = result.recommendation == s["expected"]
    status = "PASS" if match else f"FAIL (got {result.recommendation})"
    if not match:
        all_passed = False

    dep_pct = (s["product"].purchase_price - s["valuation"].estimated_value) / s["product"].purchase_price * 100
    print(f"Scenario {i}: {s['title']}")
    print(f"  Rule            : {s['rule']}")
    print(f"  Current Value   : Rs {s['valuation'].estimated_value:,.0f}  ({dep_pct:.1f}% depreciated)")
    print(f"  Future Value    : Rs {result.expected_future_value:,.0f}  (at sell window)")
    print(f"  6-Month Value   : Rs {result.expected_value_after_6_months:,.0f}")
    print(f"  Recommendation  : {result.recommendation}  [{status}]")
    print(f"  Best Time       : {result.best_time_to_sell}")
    print(f"  Urgency         : {result.resale_urgency}  (confidence: {result.confidence:.0%})")
    print(f"  Explanation     : {result.explanation[:100]}...")
    print()

print("=" * 50)
print(f"All scenarios correct: {all_passed}")
