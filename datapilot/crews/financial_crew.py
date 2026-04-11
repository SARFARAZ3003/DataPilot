from crewai import Crew, Process, Task
from config.llm_config import get_llm
from agents.definitions.router_agent import get_router_agent
from agents.definitions.schema_resolver_agent import get_schema_resolver_agent
from agents.definitions.query_builder_agent import get_query_builder_agent
from agents.definitions.change_analyst_agent import get_change_analyst_agent
from agents.definitions.comparison_analyst_agent import get_comparison_analyst_agent
from agents.definitions.breakdown_analyst_agent import get_breakdown_analyst_agent
from agents.definitions.summary_analyst_agent import get_summary_analyst_agent
from agents.definitions.validator_agent import get_validator_agent
from agents.definitions.privacy_guard_agent import get_privacy_guard_agent
from agents.definitions.narrator_agent import get_narrator_agent
from foundation.semantic_layer.context import get_semantic_context

from config.settings import settings

def create_financial_crew(user_query: str, history_context: str = "") -> Crew:
    """
    Constructs the Hierarchical Master-Slave Workflow to process financial data orchestrating the niched agents.
    """
    
    reasoning_llm = get_llm("reasoning")
    fast_llm = get_llm("fast")
    creative_llm = get_llm("creative")
    manager_llm = reasoning_llm
    
    router = get_router_agent(fast_llm)
    schema_resolver = get_schema_resolver_agent(fast_llm)
    query_builder = get_query_builder_agent(reasoning_llm)
    change_analyst = get_change_analyst_agent(reasoning_llm)
    comparison_analyst = get_comparison_analyst_agent(reasoning_llm)
    breakdown_analyst = get_breakdown_analyst_agent(reasoning_llm)
    summary_analyst = get_summary_analyst_agent(reasoning_llm)
    validator = get_validator_agent(reasoning_llm)
    privacy_guard = get_privacy_guard_agent(fast_llm)
    narrator = get_narrator_agent(creative_llm)
    
    agents = [
        router,
        schema_resolver,
        query_builder,
        change_analyst,
        comparison_analyst,
        breakdown_analyst,
        summary_analyst,
        validator,
        privacy_guard,
        narrator
    ]
    
    # Construct schema bounds globally parsing semantic mapping representations 
    context = get_semantic_context()
    profile = context.get_profile()
    
    schema_summary = "No dataset is currently connected. You must strictly inform the user that they must upload a dataset before you can answer."
    
    if profile:
        col_list = []
        for c in profile.columns:
            roles = []
            if c.is_dimension: roles.append("Dimension")
            if c.is_measure: roles.append("Measure")
            pii_alert = " [WARNING: PII Exposed]" if c.is_pii else ""
            col_list.append(f"- {c.name} ({c.type_class}): {c.business_name}. {','.join(roles)}{pii_alert}")
            
        metric_list = [f"- {m.id} ({m.name}): {m.formula}" for m in profile.metrics]
        
        schema_summary = (
            f"Active Connected Dataset Table: '{profile.table_name}'\n"
            f"Total Rows limits: {profile.row_count}\n"
            f"Primary Date Column Mapping: {profile.primary_date_column}\n\n"
            "Columns Available:\n" + "\n".join(col_list) + "\n\n"
            "Available Pre-calculated Formulas:\n" + "\n".join(metric_list)
        )
    
    # Append the historical block securely if strings passed
    chat_block = ""
    if history_context:
        chat_block = f"### RECENT CONVERSATION HISTORY:\n{history_context}\n\nNote: Rely on the above history to resolve pronouns like 'that', 'it', or 'previous' implicitly mapping past context arrays!\n\n"
    
    master_task = Task(
        description=f"Address the user's analytical query: '{user_query}'.\n\n"
                    f"{chat_block}"
                    f"### ACTIVE DATASET SCHEMA CONTEXT:\n{schema_summary}\n\n"
                    f"You MUST delegate tasks to your specialized team to classify the intent, extract logical schema columns, "
                    f"generate optimal SQL utilizing the Exact Schema matching bounds above, execute the SQL queries via tools, analyze the data visually (change, comparison, breakdown), "
                    f"validate the numerical results structurally, guard for privacy, and write the final narrative report.",
        expected_output="A comprehensive, jargon-free, verified, and safe narrative report answering the user's analytical question based on underlying database schemas.",
        agent=None
    )

    embedder_config = {
        "provider": "ollama",
        "config": {
            "model": settings.OLLAMA_EMBEDDING_MODEL,
            "base_url": settings.OLLAMA_API_BASE
        }
    }

    return Crew(
        agents=agents,
        tasks=[master_task],
        process=Process.hierarchical,
        manager_llm=manager_llm,
        memory=True,
        embedder=embedder_config,
        verbose=True
    )
