import json
import os
import re
from typing import Optional
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from prompts.valuation_prompts import VALUATION_PROMPT_TEMPLATE

load_dotenv()


class ValuationAgent:
    """
    Agent responsible for calculating the estimated market value of a product.
    Uses LangChain's ChatGroq (Groq inference) for consistency with the rest of the project.
    """

    def __init__(self, api_key: Optional[str] = None):
        groq_key = api_key or os.environ.get("GROQ_API_KEY")
        if not groq_key:
            raise ValueError("GROQ_API_KEY is not set.")

        # Use langchain_groq.ChatGroq -- consistent with FinancialIntelligenceAgent & InsuranceAdvisorAgent
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=groq_key,
        )

    def run(self, product: ProductProfile) -> ValuationResult:
        """
        Main execution method for the ValuationAgent.
        Accepts a ProductProfile and returns a ValuationResult.
        """
        prompt = VALUATION_PROMPT_TEMPLATE.format(
            product_name=product.product_name,
            brand=product.brand,
            category=product.category,
            purchase_price=product.purchase_price,
            purchase_date=product.purchase_date,
            condition=product.condition,
            warranty_end=product.warranty_end,
            estimated_repair_cost=product.estimated_repair_cost,
            market_price=product.market_price,
        )

        try:
            # Invoke via LangChain interface
            response = self.llm.invoke([HumanMessage(content=prompt)])
            response_text = response.content

            if not response_text:
                raise ValueError(
                    "The model returned an empty response. "
                    "This usually happens when the API rate limit is hit."
                )

            # Strip markdown fences if the model wraps the JSON
            cleaned = re.sub(r"```(?:json)?|```", "", response_text).strip()

            # Extract the JSON object
            json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not json_match:
                raise ValueError(f"No JSON found in model response:\n{response_text}")

            result_data = json.loads(json_match.group())

            # Validate and return using Pydantic schema
            return ValuationResult(**result_data)

        except Exception as e:
            print(f"[ValuationAgent] Error calling LLM: {e}")
            return ValuationResult(
                estimated_value=product.purchase_price * 0.5,
                confidence_score=0.1,
                reasoning=f"Fallback triggered due to error: {e}",
                factors_considered=["fallback_error"],
            )
