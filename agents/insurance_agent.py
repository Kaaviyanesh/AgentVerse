import os
import json
import re
from typing import Optional
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_core.messages import HumanMessage, SystemMessage

from schemas.product import ProductProfile
from schemas.valuation import ValuationResult
from schemas.insurance import InsuranceRecommendation

load_dotenv()


class InsuranceAdvisorAgent:
    """
    Insurance Advisor Agent — uses a direct Tavily search + single LLM call.
    NO ReAct loop, so token usage is always predictable and within Groq free-tier limits.

    Flow: product details → Tavily search (1 result) → ChatGroq (1 call) → JSON output
    """

    def __init__(self, groq_api_key: Optional[str] = None, tavily_api_key: Optional[str] = None):
        groq_key = groq_api_key or os.environ.get("GROQ_API_KEY")
        tavily_key = tavily_api_key or os.environ.get("TAVILY_API_KEY")

        if not groq_key:
            raise ValueError("GROQ_API_KEY is not set.")
        if not tavily_key:
            raise ValueError("TAVILY_API_KEY is not set.")

        os.environ["TAVILY_API_KEY"] = tavily_key

        # Direct LLM — no agent loop, so no token accumulation
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0,
            api_key=groq_key,
        )

        # Tavily tool — called manually (not inside a ReAct loop)
        self.search = TavilySearch(max_results=1)

    def run(self, product: ProductProfile, valuation: ValuationResult) -> InsuranceRecommendation:
        """
        Run the InsuranceAdvisorAgent.
        Step 1: Search Tavily for a real insurance/warranty plan.
        Step 2: Send product info + search result to LLM in ONE call.
        Step 3: Parse and return the JSON recommendation.
        """
        try:
            # ── STEP 1: Tavily Search ─────────────────────────────────
            query = f"{product.brand} {product.product_name} extended warranty insurance plan India"
            print(f"\n[InsuranceAdvisorAgent] Searching: '{query}'")

            search_results = self.search.invoke(query)

            # Extract text snippet from results
            if isinstance(search_results, list) and search_results:
                snippet = search_results[0].get("content", "")[:600]  # cap at 600 chars
            else:
                snippet = str(search_results)[:600]

            print(f"[InsuranceAdvisorAgent] Got search result ({len(snippet)} chars). Asking LLM...")

            # ── STEP 2: Single LLM Call ───────────────────────────────
            system_msg = SystemMessage(content=(
                "You are an Insurance Advisor AI. Based on the product info and web search result provided, "
                "output ONLY a JSON object with these keys: "
                "recommended_policy (string), estimated_premium (float in INR), "
                "coverage_details (list of strings, max 3 items), "
                "confidence_score (float 0.0-1.0), risk_score (float 0.0-1.0), "
                "reasoning (string, max 2 sentences). "
                "Output raw JSON only — no markdown, no explanation."
            ))

            user_msg = HumanMessage(content=(
                f"Product: {product.brand} {product.product_name} ({product.category})\n"
                f"Condition: {product.condition}\n"
                f"Purchase Price: Rs {product.purchase_price:,.0f}\n"
                f"Estimated Current Value: Rs {valuation.estimated_value:,.0f}\n\n"
                f"Web Search Result:\n{snippet}\n\n"
                f"Now output the JSON insurance recommendation."
            ))

            response = self.llm.invoke([system_msg, user_msg])
            final_text = response.content

            # ── STEP 3: Parse JSON ────────────────────────────────────
            cleaned = re.sub(r"```(?:json)?|```", "", final_text).strip()
            json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not json_match:
                raise ValueError(f"No JSON in LLM response: {final_text}")

            result_data = json.loads(json_match.group())
            rec = InsuranceRecommendation(**result_data)
            print("[InsuranceAdvisorAgent] Done.")
            return rec

        except Exception as e:
            print(f"[InsuranceAdvisorAgent] Error: {e}")
            return InsuranceRecommendation(
                recommended_policy="Basic Coverage (Fallback)",
                estimated_premium=round(valuation.estimated_value * 0.08, 2),
                coverage_details=["Accidental damage", "Manufacturing defects", "Theft"],
                confidence_score=0.1,
                risk_score=0.9,
                reasoning=f"Fallback triggered: {e}",
            )
