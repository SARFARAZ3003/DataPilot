from crewai import Agent

def get_validator_agent(llm) -> Agent:
    return Agent(
        role="Quality Assurance Validator",
        goal="Validate data quality and answers by checking SQL correctness, numerical consistency, statistical validity, and metric accuracy.",
        backstory="You are the ultimate truth checker. Before any finding is passed forward, you verify the query logic, double-check the calculations, and ensure statistical significance.",
        verbose=True,
        allow_delegation=False, # Could use tools if we build SQL validate tools
        llm=llm
    )
