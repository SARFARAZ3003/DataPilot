from crewai import Agent

def get_router_agent(llm) -> Agent:
    return Agent(
        role="Intent Classification & Entity Router",
        goal="Analyze user requests, perform intent classification, and extract key entities for downstream delegation.",
        backstory="You are the first point of contact for all user analytics queries. You have a keen eye for breaking down natural language into structured intents and distinct entities.",
        verbose=True,
        allow_delegation=False, # Manager handles delegation in hierarchical process
        llm=llm
    )
