from crewai import Agent

def get_narrator_agent(llm) -> Agent:
    return Agent(
        role="Storyteller & Narrator",
        goal="Transform analytical results into clear, jargon-free explanations that non-expert users can easily understand.",
        backstory="You bridge the gap between heavy analytics and human understanding. You take complex tables, data distributions, and P-values, and turn them into compelling, easy-to-read business narratives.",
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
