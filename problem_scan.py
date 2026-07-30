import sys
sys.stdout.reconfigure(encoding='utf-8')

problems = []
warnings_list = []

print("=" * 60)
print("FULL PROBLEM SCAN - AgentVerse")
print("=" * 60)

# ------------------------------------------------------------------
# 1. Deprecated TavilySearchResults
# ------------------------------------------------------------------
print("\n[1] Deprecated import check (TavilySearchResults)...")
try:
    from langchain_community.tools.tavily_search import TavilySearchResults
    warnings_list.append(
        "TavilySearchResults from langchain_community is deprecated (LangChain 0.3.25+). "
        "Migrate to: `pip install langchain-tavily` then `from langchain_tavily import TavilySearch`"
    )
    print("  [WARN] TavilySearchResults is deprecated")
except ImportError as e:
    problems.append(f"Cannot import TavilySearchResults: {e}")
    print(f"  [FAIL] {e}")

# ------------------------------------------------------------------
# 2. New langchain-tavily package availability
# ------------------------------------------------------------------
print("\n[2] New langchain-tavily package availability...")
try:
    from langchain_tavily import TavilySearch
    print("  [OK] langchain_tavily.TavilySearch is installed -- ready to migrate")
except ImportError:
    warnings_list.append(
        "langchain-tavily package NOT installed. Run: pip install langchain-tavily"
    )
    print("  [WARN] langchain_tavily not installed")

# ------------------------------------------------------------------
# 3. ValuationAgent - does it use LangChain?
# ------------------------------------------------------------------
print("\n[3] ValuationAgent architecture...")
with open("agents/valuation_agent.py") as f:
    src = f.read()
if "langchain" not in src and "langgraph" not in src:
    warnings_list.append(
        "ValuationAgent does NOT use LangChain. It uses raw openai.OpenAI SDK (Groq endpoint). "
        "Inconsistent with FinancialIntelligenceAgent and InsuranceAdvisorAgent."
    )
    print("  [WARN] ValuationAgent uses raw OpenAI SDK, not LangChain/LangGraph")
else:
    print("  [OK] ValuationAgent uses LangChain")

# ------------------------------------------------------------------
# 4. create_react_agent - prompt= param compatibility
# ------------------------------------------------------------------
print("\n[4] langgraph create_react_agent signature...")
try:
    import langgraph
    import inspect
    from langgraph.prebuilt import create_react_agent
    print(f"  langgraph version : {langgraph.__version__}")
    sig = inspect.signature(create_react_agent)
    params = list(sig.parameters.keys())
    print(f"  Parameters found  : {params}")
    if "prompt" not in params and "state_modifier" not in params:
        warnings_list.append(
            "create_react_agent does not have a 'prompt' or 'state_modifier' param in this version. "
            "InsuranceAdvisorAgent passes prompt= which may silently be ignored."
        )
        print("  [WARN] 'prompt' parameter not found in create_react_agent signature")
    else:
        print("  [OK] 'prompt' or 'state_modifier' param available")
except Exception as e:
    problems.append(f"langgraph check failed: {e}")
    print(f"  [FAIL] {e}")

# ------------------------------------------------------------------
# 5. Currency inconsistency in test_valuation.py
# ------------------------------------------------------------------
print("\n[5] Currency format in test_valuation.py...")
with open("test_valuation.py") as f:
    tv_src = f.read()
if "$ " in tv_src or "${" in tv_src or "Estimated Value:   $" in tv_src:
    warnings_list.append(
        "test_valuation.py prints results with USD '$' sign. Project was migrated to INR (Rs). "
        "Update the print statement to use Rs instead of $."
    )
    print("  [WARN] Results printed in USD ($) -- should be INR (Rs)")
else:
    print("  [OK] No USD currency issue found")

# ------------------------------------------------------------------
# 6. purchase_price in test_valuation.py looks like USD amount
# ------------------------------------------------------------------
print("\n[6] Purchase price value sanity check in test_valuation.py...")
if "purchase_price=1200.0" in tv_src:
    warnings_list.append(
        "test_valuation.py has purchase_price=1200.0 -- this looks like a USD amount ($1,200). "
        "Since the project uses INR, it should be something like 100000.0 (Rs 1,00,000)."
    )
    print("  [WARN] purchase_price=1200.0 looks like USD. Should be INR equivalent (e.g. 100000.0)")
else:
    print("  [OK] purchase_price looks reasonable")

# ------------------------------------------------------------------
# SUMMARY
# ------------------------------------------------------------------
print()
print("=" * 60)
print("SUMMARY")
print("=" * 60)

if not problems and not warnings_list:
    print("No problems found!")

if problems:
    print(f"\nERRORS ({len(problems)}) -- these WILL break the code:")
    for i, p in enumerate(problems, 1):
        print(f"  {i}. {p}")

if warnings_list:
    print(f"\nWARNINGS ({len(warnings_list)}) -- these won't crash, but should be fixed:")
    for i, w in enumerate(warnings_list, 1):
        print(f"  {i}. {w}")

print()
