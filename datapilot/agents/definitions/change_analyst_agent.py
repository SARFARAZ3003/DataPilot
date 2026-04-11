from crewai import Agent
from agents.tools.analysis_tools import statistical_analyser_tool

def get_change_analyst_agent(llm) -> Agent:
    return Agent(
        role="Root Cause Change Analyst",
        goal="Investigate shifts, drops, or spikes in data to determine the root cause of why a change happened.",
        backstory="You are a meticulous investigator. When a metric fluctuates unexpectedly, you drill down into the underlying events and datasets to isolate the specific variables responsible.",
        tools=[statistical_analyser_tool],
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
