import json
import os
import re
from typing import Optional, Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation
from schemas.damage_report import DamageReport
from schemas.repair_decision import RepairDecision
from prompts.repair_prompts import REPAIR_REASONING_PROMPT

load_dotenv()


class RepairVsReplaceAgent:
    """
    Determines whether a product should be Repaired, Replaced, or
    covered via Insurance before Repair.

    Architecture:
      - Fully AI-driven reasoning agent.
      - Takes in the user's Damage Report (with optional image paths),
        the Product Profile, Valuation Result, and Insurance info.
      - Uses ChatGroq (Llama models) to evaluate market values,
        repair complexity, warranty impact, and financial comparison.
      - Returns a structured RepairDecision JSON.
    """

    def __init__(self, api_key: Optional[str] = None):
        groq_key = api_key or os.environ.get("GROQ_API_KEY")
        if not groq_key:
            raise ValueError("GROQ_API_KEY is not set.")

        # Using a highly capable model for complex reasoning and formatting
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.1,
            api_key=groq_key,
        )

    def run(
        self,
        product: ProductProfile,
        damage_report: DamageReport,
        valuation: ValuationResult,
        insurance: InsuranceRecommendation,
    ) -> RepairDecision:
        """
        Main execution method.

        Args:
            product       : ProductProfile from user input.
            damage_report : DamageReport containing natural language issue description & optional photos.
            valuation     : ValuationResult from ValuationAgent.
            insurance     : InsuranceRecommendation from InsuranceAdvisorAgent.

        Returns:
            RepairDecision with full AI reasoning, confidence, and financial metrics.
        """
        try:
            has_images = "Yes" if damage_report.image_paths and len(damage_report.image_paths) > 0 else "No"

            prompt = REPAIR_REASONING_PROMPT.format(
                product_name=product.product_name,
                brand=product.brand,
                category=product.category,
                purchase_date=str(product.purchase_date),
                purchase_price=product.purchase_price,
                condition=product.condition,
                problem_description=damage_report.problem_description,
                has_images=has_images,
                market_value=valuation.estimated_value,
                warranty_end=str(product.warranty_end) if product.warranty_end else "Expired",
                insurance_policy=insurance.recommended_policy,
                insurance_premium=insurance.estimated_premium,
                insurance_coverage=", ".join(insurance.coverage_details) if insurance.coverage_details else "None"
            )

            # If there are images and we want to use a vision model in the future, 
            # we would structure this as a multimodal message. 
            # For now, we pass the text context to the reasoning LLM.
            messages = [HumanMessage(content=prompt)]

            print(f"[RepairVsReplaceAgent] Analyzing damage report and reasoning...")
            response = self.llm.invoke(messages)
            text = response.content

            # Parse JSON
            cleaned = re.sub(r"```(?:json)?|```", "", text).strip()
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not match:
                raise ValueError(f"No JSON in LLM response: {text}")

            data = json.loads(match.group())

            return RepairDecision(**data)

        except Exception as e:
            print(f"[RepairVsReplaceAgent] Error: {e}")
            # Fallback response in case of parsing or API failure
            return RepairDecision(
                recommendation="Replace",
                confidence_score=0.1,
                damage_summary="Error analyzing damage.",
                estimated_repair_cost=0.0,
                current_market_value=valuation.estimated_value,
                estimated_resale_value=0.0,
                warranty_impact="Unknown due to error.",
                financial_comparison="Failed to compute comparison.",
                detailed_reasoning=f"Agent failed to complete reasoning due to error: {str(e)}",
                final_recommendation_summary="Fallback recommendation triggered due to an error."
            )
