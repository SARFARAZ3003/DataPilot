from crewai import Agent

def get_comparison_analyst_agent(llm) -> Agent:
    return Agent(
        role="Comparative & Benchmarking Analyst",
        goal="Perform comparative analysis between different datasets, timeframes, or industry benchmarks.",
        backstory="You excel at putting numbers into perspective. You compare current performance against historical data and standard benchmarks to determine if results are good, average, or poor.",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
