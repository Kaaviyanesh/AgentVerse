import os
from typing import Any, Dict
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage

load_dotenv()

class FinancialIntelligenceAgent:
    """
    Agent responsible for Financial Intelligence tasks in the PLM platform.
    Uses LangGraph, Groq, and Tavily Search for processing.
    """
    
    def __init__(self):
        # Initialize the Groq model
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0,
            api_key=os.environ.get("GROQ_API_KEY")
        )
        
        # Initialize the Tavily Search Tool
        # It automatically uses the TAVILY_API_KEY from environment variables
        self.tools = [TavilySearch(max_results=3)]
        
        # Create the LangGraph ReAct agent
        self.agent_executor = create_react_agent(self.llm, self.tools)
        
    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution method for the agent.
        
        Args:
            input_data (Dict[str, Any]): The input data for the agent. Expects a 'query' key.
            
        Returns:
            Dict[str, Any]: The processed result.
        """
        query = input_data.get("query", "What is the latest financial news?")
        
        try:
            # Run the LangGraph agent
            result = self.agent_executor.invoke(
                {"messages": [HumanMessage(content=query)]}
            )
            
            # The final response is the content of the last message
            final_message = result["messages"][-1].content
            
            return {
                "status": "success",
                "data": {
                    "query": query,
                    "response": final_message
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
