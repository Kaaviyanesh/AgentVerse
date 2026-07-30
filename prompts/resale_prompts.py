RESALE_EXPLANATION_PROMPT = """You are a Product Resale Advisor AI.
A rule engine has determined the resale recommendation. Write a clear, professional explanation.

Product      : {brand} {product_name} ({category})
Condition    : {condition}
Current Value: Rs {estimated_value:,.0f}
Depreciation : {depreciation_pct:.1f}% since purchase (Rs {monthly_loss:,.0f}/month loss)
Category Rate: ~{annual_rate:.0%} per year
Repair Status: {repair_decision} (repair cost: {repair_cost_pct:.1f}% of value)
Recommendation: {recommendation}
Best Time    : {best_time_to_sell}
Rule triggered: {rule_triggered}
Factors      : {factors}

Write 3-4 sentences explaining this recommendation. Cite the specific numbers above.
Return ONLY this JSON (no markdown):
{{"explanation": "<3-4 sentence detailed explanation referencing the numbers>"}}"""
