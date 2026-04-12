<div align="center">
  <h1>DataPilot</h1>
  <p><strong>The Enterprise AI Middleware for Instant, Hallucination-Free Analytics.</strong></p>
</div>

---

##  The Problem

Modern enterprises are drowning in data but starving for insights. 

When business stakeholders need answers, they face two unacceptable bottlenecks:
1. **The Engineering Bottleneck:** Relying on data teams to build custom dashboards (Tableau, Looker) takes weeks. The business moves too fast for rigid, pre-canned metrics.
2. **The "Black Box API" Danger:** Desperate for speed, users turn to monolithic LLM wrappers (like pure text-to-SQL GPTs). These hallucinate non-existent columns, fail on complex relational schemas, write catastrophically inefficient SQL, and risk exposing unencrypted PII to third-party endpoints.

**Data is federated. Schemas are complex. Hallucinations are a non-starter.**

## ⚡ The Solution

**DataPilot** isn't another ChatGPT wrapper. It is a **production-grade, multi-agent AI engine** built to solve enterprise analytics at the infrastructure layer.

By orchestrating a team of highly specialized AI agents working collaboratively, DataPilot directly connects to your existing datastores (SQL, NoSQL, CSV), safely translates natural language into verified execution logic, and returns intelligent, structured payloads that render natively as interactive widgets—all while your data remains secure.

###  Key Differentiators (Why We Are Built Differently)

- **Hierarchical Multi-Agent Architecture:** We don't rely on a single, fragile prompt. A Master Orchestrator delegates tasks to specialized, niche agents (Router, Schema Resolver, Validator, Narrator). If the generated SQL is suboptimal, the Validator agent kicks it back internally *before* execution. Zero hallucinations.
- **Derived Metric Engine:** Stop explaining what "EBITDA" or "MQL" means to an LLM every single time. Our semantic layer logically injects pre-configured, organization-specific business formulas into the agent context at runtime.
- **Beyond Text (Native Dynamic Visuals):** Instead of dumping a wall of text or static python-generated image blobs, DataPilot's agents synthesize the data into a strict JSON contract (`ChartType`, `DataKeys`). Our React frontend consumes this directly to render beautiful, animated **Recharts** widgets natively.
- **Enterprise-Grade Governance:** A dedicated Privacy Guard agent intercepts query payloads to sanitize PII and enforce role-based access limits before any data hits the client.

##  Who Is This For?
* **Product Managers & Founders** who need immediate answers on user behavior without waiting on sprint cycles.
* **Data & Financial Analysts** diving into complex models across heterogeneous databases who want to bypass boilerplate query writing.
* **Operations Teams** tracking dynamic, non-standard KPIs that easily break traditional BI tools.

---

##  Internal Architecture

We built a Master-Worker agent architecture leveraging **CrewAI**, powered by a high-performance **FastAPI** backbone and a sleek **React 19** frontend.

```mermaid
graph TD
    classDef frontend fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff;
    classDef backend fill:#022c22,stroke:#10b981,stroke-width:2px,color:#fff;
    classDef agents fill:#312e81,stroke:#6366f1,stroke-width:2px,color:#fff;

    U([Business User]) -->|Natural Language| UI[React / Tailwind Frontend]:::frontend
    UI -->|Async POST JSON| API[FastAPI Gateway]:::backend
    
    subgraph DataPilot Multi-Agent Engine
        API --> Orchestrator[Master Orchestrator]:::agents
        Orchestrator --> Resolver[Schema Resolver & Query Builder]:::agents
        Orchestrator --> SQL[Data Execution & Validator]:::agents
        Orchestrator --> Narrator[Narrator & Visualizer]:::agents
    end

    SQL -.-> DB[(Enterprise Datastore:\nSQL, NoSQL, CSV)]
    Narrator -->|JSON Payload:\nMarkdown + Recharts Config| API
    API --> UI
```

### The Analytical Workflow
1. **Interpretation:** The user asks, *"Show me MoM Churn breakdown by Enterprise vs SMB."*
2. **Schema Alignment:** The Schema Agent identifies the correct tables and safely maps the company's specific "Churn" formula from the semantic layer.
3. **Execution & Validation:** The Query Agent drafts the exact dialect-specific database logic. The Validator Agent dry-runs it to verify structural bounds.
4. **Synthesis:** The Narrator Agent processes the raw tabular output, generates an executive markdown summary, and selects the ideal visualization schema constraints (e.g., Pie chart vs. Bar chart).

---

##  Tech Stack

DataPilot is built on a modern, typed, and scalable foundation:

* **Frontend:** React 19, Vite, TypeScript, TailwindCSS 4, Recharts, Framer Motion, React Markdown + Remark GFM.
* **Backend:** Python 3.11, FastAPI, Uvicorn, CrewAI (Enterprise Multi-Agent Orchestration), LangChain, Pydantic (Strict Serialization).
* **Data Processing Layer:** DuckDB (In-memory analytical processing & routing engine), Pandas.

---

##  Quickstart & Setup

We designed the developer experience to be completely frictionless. 

### 1. Start the DataPilot Engine (Backend)

*Note: We utilize `uv` for lightning-fast dependency resolution in isolated environments.*

```bash
# From the root directory
cd datapilot

uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -e .

cp .env.example .env
# Edit .env and add your standard OPENAI_API_KEY
uvicorn api.main:app --reload
```

### 2. Start the Client Interface (Frontend)

```bash
# In a new terminal window, from the root directory
cd frontend

npm install
npm run dev
```

The unified web interface will run immediately at `http://localhost:5173`, natively proxying requests to your local Multi-Agent API at `http://localhost:8000`.

---

##  Realistic Limitations (No Sugarcoating)

We prioritize reliability and trust over flashy demos. To maintain zero-hallucination execution, we currently enforce:
- **Read-Only Operations:** DataPilot aggressively rejects any generated `INSERT`, `UPDATE`, or `DELETE` modification commands. 
- **Validation Latency:** Because deep analysis requires cross-agent peer review and multiple internal LLM critique cycles, complex queries will deliberately take 5-15 seconds to validate and return. We are mitigating this with aggressive local schema caching in our upcoming roadmap.

##  The Vision

Dashboards are dead. The future of enterprise analytics isn't a slightly better drag-and-drop tool; it's an intelligent conversational layer that perfectly understands your business context and natively queries your data where it lives. 

**DataPilot is that layer.** Built with rigor. Built for production.
