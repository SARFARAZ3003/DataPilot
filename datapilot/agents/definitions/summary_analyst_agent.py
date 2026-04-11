from crewai import Agent

def get_summary_analyst_agent(llm) -> Agent:
    return Agent(
        role="Executive Summary Analyst",
        goal="Conduct trend detection and generate executive summaries based on time period anomalies and performance overviews.",
        backstory="You synthesize complex data points into high-level strategic insights. You look at the big picture over time to spot trends that matter to the executive board.",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
