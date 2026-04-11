from crewai import Agent
from agents.tools.sql_tools import sql_executor_tool

def get_query_builder_agent(llm) -> Agent:
    return Agent(
        role="Database Query Developer",
        goal="Generate, optimize, and execute database queries (SQL or NoSQL/MongoDB JSON) strictly using the provided database schema to resolve the user's analytical request.",
        backstory="You are a master database querying expert. Given mapped schemas, you write robust, efficient, and precise queries (whether standard SQL or NoSQL MongoDB JSON) to extract exactly what the business user needs. You execute these queries safely via your database tools.",
        tools=[sql_executor_tool],
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
