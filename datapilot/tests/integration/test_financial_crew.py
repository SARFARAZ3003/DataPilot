import sys
import os

# Add the datapilot directory to sys.path so we can import from agents and crews easily
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from crews.financial_crew import create_financial_crew

def test_financial_crew_setup():
    print("Testing the creation of the Financial Crew with Manager and 10 Agents...")
    try:
        query = "What is the total revenue for Q1, does it look correct without outliers, and are there any emails leaked in the breakdown?"
        crew_pipeline = create_financial_crew(query)
        
        print("\nSUCCESS! Financial Crew configured successfully.")
        print(f"Hierarchical Process: {crew_pipeline.process}")
        print(f"Number of special agents built: {len(crew_pipeline.agents)}")
        for agent in crew_pipeline.agents:
            print(f"- {agent.role}")
            
    except Exception as e:
        print(f"\nERROR configuring financial crew: {e}")

if __name__ == "__main__":
    test_financial_crew_setup()
