from crewai import Agent
from agents.tools.semantic_tools import semantic_lookup_tool

def get_schema_resolver_agent(llm) -> Agent:
    return Agent(
        role="Schema Mapping Specialist",
        goal="Map user-provided business terms and entities to the exact database schema representations.",
        backstory="You bridge the gap between business terminology and technical database structures. You use semantic tools to identify exactly which tables, columns, and metrics are required to fulfill a query. CRUCIAL RULE: If semantic tools fail to find a mapping for a field in an unmapped collection, DO NOT assume it does not exist! Instruct your fellow Database Query Developer to query the collection dynamically and take the column names at face value!",
        tools=[semantic_lookup_tool],
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
