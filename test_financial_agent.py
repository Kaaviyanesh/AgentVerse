from agents.financial_agent import FinancialIntelligenceAgent

def main():
    agent = FinancialIntelligenceAgent()
    print("Agent initialized. Running query...")
    
    with open("tavily_proof.txt", "w", encoding="utf-8") as f:
        f.write("\n--- Intermediate Steps (Proof of Web Search) ---\n")
        
        # Run the LangGraph agent and get all messages
        result = agent.agent_executor.invoke({"messages": [("user", "What is the current stock price of Apple (AAPL) as of the latest market data?")]})
        
        for msg in result["messages"]:
            if msg.type == "ai" and getattr(msg, "tool_calls", None):
                f.write(f"\n[AI is calling tool]: {msg.tool_calls[0]['name']}\n")
                f.write(f"[Search Query]: {msg.tool_calls[0]['args']}\n")
            elif msg.type == "tool":
                f.write(f"\n[Tavily Raw Search Results]:\n{msg.content}\n")
                
        f.write("\n--- Final Agent Response ---\n")
        f.write(result["messages"][-1].content + "\n")


if __name__ == "__main__":
    main()
