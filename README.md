# 🚀 DataPilot - Intelligent Enterprise Analytics Middleware (Talk2Data)

DataPilot is an enterprise-grade, Multi-Agent AI system that empowers non-technical users to query disparate, complex data sources using natural language. It generates rigorously validated analytical insights, safe tabular data, and dynamic visual charts.

[👉 **View Live Production App (Placeholder)**](https://talk2data-production.example.com)

---

## 🎯 The Problem Statement

Organizations possess vast amounts of data stored across incompatible silos—relational databases (PostgreSQL, MySQL), document stores (MongoDB), and flat files (CSV, Excel). 

When business stakeholders require insights, they face two critical bottlenecks:
1. **The Engineering Bottleneck:** Relying on Data Engineering teams to continually build and augment custom dashboards (e.g., Looker, Tableau), which can introduce multi-week deployment lag times.
2. **The "Black Box" AI Trap:** Utilizing single-prompt LLM solutions (like generic Text-to-SQL wrappers or ChatGPT Data Analysis) that suffer from severe enterprise drawbacks:
    - **Hallucinations:** Monolithic prompts frequently invent columns or write syntactically invalid queries.
    - **No Governance:** Unfiltered outputs readily expose Personally Identifiable Information (PII) to unauthorized users.
    - **Data Duplication & Privacy:** Standard tools force enterprises to upload massive quantities of unencrypted data into external SaaS platforms, violating internal privacy compliance.

## ⚡ The DataPilot Solution (Our Differentiator)

DataPilot solves these problems not by relying on a single monolithic prompt, but by orchestrating a **Specialized System of Collaborative AI Agents**. 

### Key Capabilities
- **Universal Database Agnostic:** Connect directly to the source. DataPilot securely interfaces with SQL databases, NoSQL stores (generating native MongoDB aggregations), in-memory processors (DuckDB), and static unstructured files (CSV/Excel). Your data never leaves your secure environment.
- **Derived Metric Builder:** Unlike basic wrappers, DataPilot allows organizations to configure custom business logic (e.g., "Adjusted EBITDA", "Customer Churn formulas"). The agents automatically identify and apply these derived metric frameworks over the raw base schema at runtime.
- **Hierarchical Governance:** A Master Orchestrator oversees a specialized team of AI agents. Multiple models critique, validate, and construct queries collaboratively, driving hallucination rates down to near zero.
- **Dynamic Visual Synthesis:** Output is not a static image blob. DataPilot natively returns strictly structured JSON that drives interactive, animated Recharts directly on the React frontend.

---

## 🧠 Workflows & Multi-Agent Architecture

DataPilot operates in two distinct execution modes depending on the complexity of the analytical task and the requested latency profile.

### Mode 1: Fast Execution (Sequential Workflow)
Designed for low-latency (< 15s), high-throughput business data retrieval.
- **Database Query Specialist:** Immediately interprets statistical intent, semantically maps business terminology to raw schema definitions, and efficiently writes/executes the underlying data query.
- **Analytical Respondent & Privacy Guard:** Intercepts the raw database JSON result payload, masks any exposed PII, and rapidly synthesizes a clean executive markdown summary alongside the optimal frontend charting configuration.

### Mode 2: Deep Analysis (Hierarchical Master Orchestrator Workflow)
Designed for deep operational audits and cross-dimensional reporting. A Master Orchestrator dynamically evaluates the query and delegates tasks to ten highly-specialized niche agents:

1. **Router Agent:** Classifies the prompt intent and determines the required analytical and visualization trajectory.
2. **Schema Resolver Agent:** Semantically aligns user terminology terminology against complex enterprise data dictionaries.
3. **Query Builder Agent:** Constructs highly optimized, dialect-specific execution logic.
4. **Change Analyst Agent:** Dedicated exclusively to identifying temporal trends, anomalies, and period-over-period deltas.
5. **Comparison Analyst Agent:** Dedicated to contextual benchmarking and peer-entity comparisons.
6. **Breakdown Analyst Agent:** Isolates structural dataset distributions and market-share partitions.
7. **Summary Analyst Agent:** Dedicated to calculating and refining high-level aggregate metrics.
8. **Validator Agent:** A rigid QA enforcement layer that independently recalculates metrics and verifies SQL constraint logic *prior* to database execution.
9. **Privacy Guard Agent:** Scans final payload data for sensitive structures (PII/PHI) and enforces redaction protocols.
10. **Narrator Agent:** Consolidates all sub-agent findings into a cohesive, creative, markdown-compliant executive summary embedded within the structured UI JSON interface.

---

## 🏗 System Architecture Diagram

```mermaid
graph TD
    %% Define Styles
    classDef frontend fill:#3b82f6,stroke:#1e3a8a,stroke-width:2px,color:#fff,font-family:sans-serif;
    classDef backend fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff,font-family:sans-serif;
    classDef agents fill:#8b5cf6,stroke:#4c1d95,stroke-width:2px,color:#fff,font-family:sans-serif;
    classDef db fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#fff,font-family:sans-serif;

    User([Business User]) -->|Natural Language| UI[Talk2Data React Dashboard]:::frontend
    UI -->|Async HTTP JSON| API[FastAPI Gateway]:::backend
    
    subgraph DataPilot Multi-Agent Engine
        API --> Orchestrator[Master Orchestrator Agent]:::agents
        Orchestrator -->|Delegates| Resolver[Schema Resolver & Query Builder]:::agents
        Orchestrator -->|Delegates| Analytics[Specialized Analytics Agents]:::agents
        Orchestrator -->|Delegates| Governance[Validator & Privacy Guard]:::agents
        Orchestrator -->|Delegates| Synthesis[Narrator Agent]:::agents
    end

    Resolver -.-> DB[(Heterogeneous Datastores:\nSQL, NoSQL, CSV)]:::db
    Analytics --> Engine[Data Processing Execution]:::backend
    Governance --> Engine
    Synthesis -->|Constructs JSON Interface| API
    
    API -->|Sends ChartData Payload| UI
    UI --> UI_Render[Renders Recharts + GFM]:::frontend
```

---

## ⚙️ Operational Flowchart

```mermaid
sequenceDiagram
    participant U as Business User
    participant F as Frontend (Talk2Data)
    participant B as Backend (FastAPI Gateway)
    participant C as CrewAI Orchestrator
    participant D as Enterprise Datastore

    U->>F: "Calculate MoM Churn breakdown by Enterprise vs SMB."
    F->>B: POST /query {prompt}
    B->>C: Trigger Deep Analysis Workflow
    C->>D: Schema Mappings & Profiling Lookup
    D-->>C: Returns Semantic Definitions
    C->>C: Apply Pre-Configured Derived Metrics
    C->>C: Query Builder drafts Dialect-Specific Query
    C->>C: Validator checks syntactic & dimensional bounds
    C->>D: Execute Secure Extraction
    D-->>C: Raw Tabular Delivery
    C->>C: PII Scan & Markdown Synthesis
    C->>C: Analytics designates Chart Type (e.g., Pie vs Line)
    C-->>B: Return App-structured Dashboard JSON Payload
    B-->>F: HTTPS API Delivery
    F->>U: Render Natively Interactive Visual Analytics
```

---

## 🛠 Technology Stack

**Frontend Presentation Layer (Talk2Data):**
- **React 19** + **TypeScript**
- **Vite** + **TailwindCSS 4**
- **Recharts** (Dynamic Client-Side Graphing)
- **Framer Motion** (Layout Transitions and Micro-Animations)
- **React Markdown** + **Remark GFM** (Seamless rich text and structured table rendering)

**Backend AI Middleware (DataPilot):**
- **FastAPI** + **Uvicorn** (High-performance Async API Gateway)
- **CrewAI** (Industrial Multi-Agent Orchestration Framework)
- **LangChain** + **OpenAI** (LLM Cognitive Engine Routing)
- **DuckDB** / **Pandas** (In-memory analytical processing & routing engine)
- **Pydantic** (Strict data typing and payload serialization)

---

## 🚀 Deployment / Setup Guide

### 1. Backend Engine (DataPilot)
We utilize `uv` for lighting fast Python package resolution in isolated environments.
```bash
cd datapilot
uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -e .
cp .env.example .env       # Required: Update with your OPENAI_API_KEY
uvicorn api.main:app --reload
```

### 2. Frontend Interface (Talk2Data)
```bash
cd Talk2Data
npm install
npm run dev
```

The unified web interface will run at `http://localhost:5173` natively brokering requests to the Multi-Agent API at `http://localhost:8000`.

---
*Architected for the next generation of Enterprise Data Interaction.*
