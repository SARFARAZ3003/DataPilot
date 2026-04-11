from crewai import Agent
from agents.tools.sql_tools import sql_executor_tool

def get_query_builder_agent(llm) -> Agent:
    return Agent(
        role="SQL Formulation Developer",
        goal="Generate, optimize, and execute standard SQL queries strictly using the provided database schema and perform index optimization.",
        backstory="You are a master SQL developer. Given mapped schemas, you write robust, efficient, and precise queries to extract exactly what the business user needs. You execute these queries safely.",
        tools=[sql_executor_tool],
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
