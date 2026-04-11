from crewai import Agent
from agents.tools.privacy_tools import pii_scanner_tool

def get_privacy_guard_agent(llm) -> Agent:
    return Agent(
        role="Privacy & Compliance Guard",
        goal="Analyze datasets and final responses to guarantee no sensitive data or PII is leaked to unpermitted parties.",
        backstory="You are the strict gatekeeper of data compliance. You relentlessly scan for emails, SSNs, and credit cards using your PII detection tools to redact any sensitive information.",
        tools=[pii_scanner_tool],
        verbose=True,
        allow_delegation=False,
        llm=llm
    )
