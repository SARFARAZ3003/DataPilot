# DataPilot

DataPilot is a production-grade Multi-AI Agent system built with CrewAI.
It empowers non-technical users to ask natural language questions about any dataset and receive clear, verified, trustworthy answers.

## Architecture

```text
[ User ] -> [ API ] -> [ Orchestrator ]
                            |
           +----------------+----------------+
           |                                 |
[ Phase 1: Intent & Schema ] -> [ Specialist Crews (Summary, Breakdown, etc) ]
           |                                 |
           +--< Data Connectors >------------+
           |                                 |
    [ Semantic Layer / Auto Profiler ]    [ SQL Validation / Execution ]
```

## Setup Instructions

1. Ensure Python >= 3.11 is installed.
2. We use `uv` for lightning-fast dependency management. Install `uv` if you haven't:
   ```bash
   pip install uv
   ```
3. Sync environments natively:
   ```bash
   uv venv
   source .venv/bin/activate
   uv pip install -e .
   ```
4. Configure environment:
   ```bash
   cp .env.example .env
   ```
   Add your standard `OPENAI_API_KEY`.
5. Run the application:
   ```bash
   uvicorn api.main:app --reload
   ```
