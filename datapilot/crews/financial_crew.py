import os
import tempfile
from crewai import Crew, Process, Task, Agent
from config.llm_config import get_llm
from config.settings import settings
from foundation.semantic_layer.context import get_semantic_context
from agents.tools.semantic_tools import semantic_lookup_tool
from agents.tools.sql_tools import sql_executor_tool
from agents.tools.privacy_tools import pii_scanner_tool

# Extended Mode Agent Imports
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
from crewai.memory.unified_memory import Memory


def _build_context_and_chart_rule(derived_metrics: list):
    context = get_semantic_context()
    profile = context.get_profile()
    
    schema_summary = "No dataset is currently connected. You must strictly inform the user that they must upload a dataset before you can answer."
    active_conn = None
    query_instruction = "generate optimal SQL utilizing the Exact Schema matching bounds"
    
    if profile:
        col_list = []
        for c in profile.columns:
            roles = []
            if c.is_dimension: roles.append("Dimension")
            if c.is_measure: roles.append("Measure")
            pii_alert = " [WARNING: PII Exposed]" if c.is_pii else ""
            col_list.append(f"- {c.name} ({c.type_class}): {c.business_name}. {','.join(roles)}{pii_alert}")
            
        metric_list = [f"- {m.id} ({m.name}): {m.formula}" for m in profile.metrics]
        
        from foundation.connectors.connector_factory import get_current_connector
        active_conn = get_current_connector()
        
        all_tables_block = ""
        if active_conn:
            try:
                tables = active_conn.get_tables()
                all_tables_block = f"All Discovered Datastore Tables/Collections: {', '.join(tables)}\n"
            except Exception:
                pass
                
        custom_logic_str = ""
        if derived_metrics:
            custom_metrics_list = [f"- {m.get('name', 'Custom')} [{m.get('id', '')}]: {m.get('formula', '')}" for m in derived_metrics]
            custom_logic_str = "User-Defined Custom derived metrics explicitly requested for analysis (APPLY THESE FORMULAS OVER SCHEMA RESOLUTIONS):\n" + "\n".join(custom_metrics_list) + "\n\n"

        schema_summary = (
            f"{all_tables_block}"
            f"Specifically Mapped Default Table Context: '{profile.table_name}'\n"
            f"Mapped Rows limit: {profile.row_count}\n"
            f"Primary Date Mapping: {profile.primary_date_column}\n\n"
            f"{custom_logic_str}"
            "Default Table Columns:\n" + "\n".join(col_list) + "\n\n"
            "Pre-calculated Default Metrics:\n" + "\n".join(metric_list)
        )

        if active_conn and active_conn.connector_type == "nosql":
            query_instruction = "generate optimal MONGODB AGGREGATION PIPELINES (as serialized JSON strings containing 'collection' and 'pipeline' keys) targeting ANY relevant available collection across the database"

    chart_rule = (
        "CRUCIAL RULE FOR OUTPUT:\n"
        "If the user query explicitly demands a chart, graph, or plot (e.g. 'plot the revenue', 'bar chart of sales', 'pie chart of categories'), "
        "you MUST wrap your FINAL ANSWER strictly in ONE SINGLE JSON OBJECT formatted as follows exactly (Do NOT output an array!):\n"
        "```json\n"
        "{\n"
        '  "narrative": "your markdown narrative string naturally describing the data here",\n'
        '  "chartType": "bar",\n'
        '  "chartData": [{"name": "Jan", "value": 100}, {"name": "Feb", "value": 200}]\n'
        "}\n"
        "```\n"
        'Valid chartType values: "bar", "line", "area", "pie", "donut"\n'
        "If NO chart/graph is requested, just output normal textual markdown as your final answer."
    )

    return schema_summary, query_instruction, chart_rule

def create_normal_crew(user_query: str, history_context: str = "", derived_metrics: list = []) -> Crew:
    """
    Constructs a lightweight sequential crew for fast answers.
    Combines 10 agents into 2, disables memory, and uses the fast LLM.
    Target execution: < 15 seconds.
    """
    fast_llm = get_llm("fast")
    schema_summary, query_instruction, chart_rule = _build_context_and_chart_rule(derived_metrics)

    chat_block = ""
    if history_context:
        chat_block = f"### RECENT CONVERSATION HISTORY:\n{history_context}\n\nNote: Rely on the above history to resolve pronouns like 'that', 'it', or 'previous' implicitly mapping past context arrays!\n\n"

    # Agent 1: Query Specialist
    query_specialist = Agent(
        role="Database Query Specialist",
        goal="Extract intent, map schema terms, and generate/execute the optimal data query instantaneously.",
        backstory="You are a brilliant database tuning and schema mapping expert. You bypass unnecessary planning and immediately find out what data the user needs, map their business terms to actual schema tables using semantic tools, write the SQL or NoSQL query, and execute it using your tools.",
        tools=[semantic_lookup_tool, sql_executor_tool],
        verbose=True,
        allow_delegation=False,
        llm=fast_llm
    )

    # Agent 2: Respondent
    respondent = Agent(
        role="Analytical Respondent & Data Guard",
        goal="Take raw query results, ensure they contain no PII, and synthesize a clear markdown or JSON narrative.",
        backstory="You are a lightning-fast data narrator and privacy guard. You look at raw JSON results from database queries, scan them for sensitive data leaks, and immediately formulate a concise, jargon-free executive summary. You also handle charting formats if requested.",
        tools=[pii_scanner_tool],
        verbose=True,
        allow_delegation=False,
        llm=fast_llm
    )

    # Task 1: Fetch the Data
    task_fetch = Task(
        description=f"Address the user's analytical query: '{user_query}'.\n\n"
                    f"{chat_block}"
                    f"### ACTIVE DATASET SCHEMA CONTEXT:\n{schema_summary}\n\n"
                    f"Map the user parameters to the schema. Then write and execute a query ({query_instruction}) to get the data.",
        expected_output="JSON array of the raw query results",
        agent=query_specialist
    )

    # Task 2: Synthesize and Safeguard
    task_respond = Task(
        description=f"Use the raw data extracted by the Query Specialist to answer the user's query: '{user_query}'.\n"
                    f"Validate that no PII is exposed. Translate the result into a clean summary.\n\n"
                    f"{chart_rule}",
        expected_output="A comprehensive, jargon-free, verified, and safe narrative report answering the user's question. Format exactly as instructed.",
        agent=respondent
    )

    return Crew(
        agents=[query_specialist, respondent],
        tasks=[task_fetch, task_respond],
        process=Process.sequential,
        verbose=True
        # Memory is omitted for speed
    )

def create_extended_crew(user_query: str, history_context: str = "", thread_id: str = "default", derived_metrics: list = []) -> Crew:
    """
    Constructs the Hierarchical Master-Slave Workflow to process financial data orchestrating the niched agents.
    Provides deep analysis but is slower.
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
    
    schema_summary, query_instruction, chart_rule = _build_context_and_chart_rule(derived_metrics)
    
    chat_block = ""
    if history_context:
        chat_block = f"### RECENT CONVERSATION HISTORY:\n{history_context}\n\nNote: Rely on the above history to resolve pronouns like 'that', 'it', or 'previous' implicitly mapping past context arrays!\n\n"
        
    master_task = Task(
        description=f"Address the user's analytical query: '{user_query}'.\n\n"
                    f"{chat_block}"
                    f"### ACTIVE DATASET SCHEMA CONTEXT:\n{schema_summary}\n\n"
                    f"DEEP ANALYSIS MODE ACTIVE.\n"
                    f"You MUST delegate tasks to your specialized team to classify the intent, extract logical schema columns, "
                    f"{query_instruction} above, execute the queries via tools, analyze the data visually (change, comparison, breakdown), "
                    f"validate the numerical results structurally, guard for privacy, and write the final narrative report.\n\n"
                    f"{chart_rule}",
        expected_output="A comprehensive, jargon-free, verified, and safe narrative report answering the user's analytical question based on underlying database schemas. Format exactly as instructed.",
        agent=None
    )

    # Initialize memory only if there's history, otherwise we can start fresh to save time
    # Local embeddings so memory works regardless of which LLM provider is configured.
    embedder_config = {
        "provider": "sentence-transformer",
        "config": {
            "model_name": settings.MEMORY_EMBEDDING_MODEL
        }
    }
    
    storage_path = os.path.join(tempfile.gettempdir(), f"datapilot_memory_{thread_id}")
    crew_memory = Memory(llm=manager_llm, embedder=embedder_config, storage=storage_path)

    return Crew(
        agents=agents,
        tasks=[master_task],
        process=Process.hierarchical,
        manager_llm=manager_llm,
        memory=crew_memory,
        verbose=True
    )

def create_crew(mode: str, user_query: str, history_context: str = "", thread_id: str = "default", derived_metrics: list = []) -> Crew:
    """
    Dispatcher to construct the correct crew based on the requested mode.
    """
    if mode == "extended":
        return create_extended_crew(user_query, history_context, thread_id, derived_metrics)
    else:
        # Default to normal mode for lightning-fast responses
        return create_normal_crew(user_query, history_context, derived_metrics)
