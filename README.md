<div align="center">
  <h1>🚀 DataPilot</h1>
  <p><strong>Ask your data anything. Get trustworthy answers instantly.</strong></p>
  <p><em>A multi-agent AI system that turns plain English questions into verified analytics — no SQL skills required.</em></p>
  <p><a href="https://natwest-demo.vercel.app/"><strong>🌐 Live Demo</strong></a></p>
</div>

---

## The Problem

Companies sit on mountains of data but getting answers is painfully slow.

1. **Waiting on engineers:** Need a new dashboard metric? Submit a ticket, wait two weeks for the data team to build it in Tableau or Looker.
2. **ChatGPT-style tools lie:** Single-prompt AI wrappers hallucinate fake columns, write broken SQL, and force you to upload sensitive company data to third-party servers.

**The result:** Decision-makers either wait weeks or trust wrong numbers. Both are unacceptable.

## The Solution

**DataPilot** is not a single AI prompt. It is a **team of 10 specialized AI agents** that work together — each one responsible for a specific part of the analytics pipeline.

Think of it like a real data team: one agent understands your question, another finds the right tables, another writes the query, another double-checks the math, and another makes sure no private data leaks out. They collaborate internally before giving you a verified answer.

Your data never leaves your servers. DataPilot connects directly to your databases (SQL, MongoDB, CSV files) and runs everything locally.

### Key Features

🔀 **Two Execution Modes** — **Fast Mode** uses 2 agents for instant answers (~10s). **Deep Analysis Mode** activates all 10 agents for complex, cross-validated investigations (~30-60s). You pick the right tradeoff for every question.

🤖 **10 Specialized AI Agents** — Not one generic chatbot. A dedicated Router, Schema Resolver, Query Builder, Change Analyst, Comparison Analyst, Breakdown Analyst, Summary Analyst, Validator, Privacy Guard, and Narrator — each with a single, focused responsibility.

📐 **Custom Derived Metrics** — Define your own business formulas once (e.g. *"Adjusted EBITDA = Revenue - COGS - OpEx"*). DataPilot's agents automatically apply them on every query — no need to re-explain your KPIs.

📊 **Dynamic Interactive Charts** — Agents don't just return text. They decide the best chart type (bar, line, pie, area) and return structured data that renders as animated, interactive Recharts widgets on the frontend.

🛡️ **Built-in Privacy Guard** — A dedicated agent scans every response for emails, SSNs, and credit card numbers using regex-based PII detection and redacts them before anything reaches the user.

🔌 **Multi-Database Support** — Connect SQL databases (PostgreSQL), NoSQL stores (MongoDB), or just drag-and-drop CSV/Excel files. The agents auto-adapt their query language to match.

💬 **Multi-Thread Conversations** — Start a new chat anytime to keep different analyses separate. Each thread maintains its own conversation history so agents can resolve follow-up questions like "break that down further" without losing context.

---

## See It In Action

> *"What makes up total sales?"* — DataPilot breaks down revenue by product with percentages and unit counts.

<p align="center">
  <img src="docs/images/example_breakdown.png" alt="Sales breakdown example" width="700">
</p>

> *"Product A vs Product B performance"* — Side-by-side comparison with key takeaways auto-generated.

<p align="center">
  <img src="docs/images/example_comparison.png" alt="Product comparison example" width="700">
</p>

---

## What Makes DataPilot Different

| Feature | ChatGPT / Generic AI | DataPilot |
|---|---|---|
| Architecture | Single prompt, single model | 10 specialized agents collaborating |
| Accuracy | Hallucinations common | Validator agent double-checks before responding |
| Data privacy | Upload data to third-party | Connects directly to your own databases |
| Custom metrics | Re-explain formulas every time | Pre-configure once, auto-applied at runtime |
| Output format | Plain text | Interactive charts + markdown reports |
| Database support | Usually SQL only | SQL, MongoDB, CSV, Excel |

---

## How It Works (The Agent Team)

DataPilot runs in two modes depending on the complexity of your question.

### ⚡ Fast Mode (2 agents, ~10 seconds)

For straightforward questions like *"What was total revenue last quarter?"*

```mermaid
graph LR
    classDef agent fill:#312e81,stroke:#6366f1,stroke-width:2px,color:#fff;
    classDef tool fill:#1e3a5f,stroke:#3b82f6,stroke-width:1px,color:#fff;

    User([You]) --> A1[Query Specialist]:::agent
    A1 --> A2[Respondent & Data Guard]:::agent
    A2 --> User

    A1 -.- T1[Semantic Lookup]:::tool
    A1 -.- T2[Database Executor]:::tool
    A2 -.- T3[PII Scanner]:::tool
```

| Agent | What it does | AI Model |
|---|---|---|
| **Query Specialist** | Understands your question, finds the right tables, writes and runs the database query | GPT-4o Mini (fast) |
| **Respondent & Data Guard** | Checks the results for private data leaks, then writes a clean summary or chart | GPT-4o Mini (fast) |

---

### 🧠 Deep Analysis Mode (10 agents, ~30-60 seconds)

For complex questions like *"Why did enterprise churn spike last month compared to SMB?"*

A **Master Orchestrator** (powered by GPT-4o) reads your question and delegates work to the right specialists:

```mermaid
graph TD
    classDef user fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff;
    classDef manager fill:#7c3aed,stroke:#a78bfa,stroke-width:2px,color:#fff;
    classDef agent fill:#312e81,stroke:#6366f1,stroke-width:2px,color:#fff;
    classDef analyst fill:#1e3a5f,stroke:#38bdf8,stroke-width:2px,color:#fff;
    classDef guard fill:#991b1b,stroke:#f87171,stroke-width:2px,color:#fff;
    classDef tool fill:#064e3b,stroke:#34d399,stroke-width:1px,color:#fff;

    User([You]) --> Manager[Master Orchestrator]:::manager

    Manager --> R[1. Router Agent]:::agent
    Manager --> SR[2. Schema Resolver]:::agent
    Manager --> QB[3. Query Builder]:::agent

    Manager --> CA[4. Change Analyst]:::analyst
    Manager --> CMP[5. Comparison Analyst]:::analyst
    Manager --> BA[6. Breakdown Analyst]:::analyst
    Manager --> SA[7. Summary Analyst]:::analyst

    Manager --> VA[8. Validator]:::guard
    Manager --> PG[9. Privacy Guard]:::guard
    Manager --> NA[10. Narrator]:::agent

    NA --> User

    SR -.- SL[Semantic Lookup Tool]:::tool
    QB -.- DB[Database Executor Tool]:::tool
    CA -.- ST[Statistical Analyser Tool]:::tool
    PG -.- PII[PII Scanner Tool]:::tool
```

Here is what each agent does:

| # | Agent | Job | AI Model |
|---|---|---|---|
| — | **Master Orchestrator** | Reads your question and decides which agents to activate and in what order | GPT-4o (reasoning) |
| 1 | **Router** | Figures out what kind of question you asked (trend? comparison? breakdown?) | GPT-4o Mini (fast) |
| 2 | **Schema Resolver** | Translates your business words ("revenue", "churn") into actual database column names | GPT-4o Mini (fast) |
| 3 | **Query Builder** | Writes and executes the actual SQL or MongoDB query against your database | GPT-4o (reasoning) |
| 4 | **Change Analyst** | Investigates *why* a number went up or down — finds the root cause | GPT-4o (reasoning) |
| 5 | **Comparison Analyst** | Compares performance across time periods, segments, or benchmarks | GPT-4o (reasoning) |
| 6 | **Breakdown Analyst** | Splits totals into parts (e.g. revenue by region, sales by product line) | GPT-4o (reasoning) |
| 7 | **Summary Analyst** | Spots trends over time and generates high-level executive takeaways | GPT-4o (reasoning) |
| 8 | **Validator** | Double-checks the SQL logic and recalculates numbers before anything is shown | GPT-4o (reasoning) |
| 9 | **Privacy Guard** | Scans the final output for emails, SSNs, credit card numbers and redacts them | GPT-4o Mini (fast) |
| 10 | **Narrator** | Turns all the technical findings into a clear, easy-to-read answer with optional charts | GPT-4o (creative) |

---

## AI Models Used

DataPilot uses **three tiers** of OpenAI models, each chosen for a specific purpose:

| Tier | Model | Temperature | Used For |
|---|---|---|---|
| **Reasoning** | `gpt-4o` | 0.0 (deterministic) | Complex analytical tasks — query building, validation, root cause analysis. Zero randomness ensures reliable, repeatable results. |
| **Fast** | `gpt-4o-mini` | 0.0 (deterministic) | Simple tasks — intent routing, schema lookups, PII scanning. Optimized for speed and cost. |
| **Creative** | `gpt-4o` | 0.3 (slightly creative) | Final narrative writing. A small amount of creativity makes the output more readable and engaging. |

**Embeddings:** We use `all-MiniLM-L6-v2` (via Sentence Transformers) locally for semantic matching — mapping business terms like "profit" to database columns like `net_income`. This runs entirely on your machine, no API calls needed.

---

## The Tools (What Agents Use to Get Work Done)

Agents don't just "think" — they take actions using these built-in tools:

| Tool | What it does |
|---|---|
| **Semantic Lookup** | Uses NLP embeddings to match business terms to actual database columns (e.g., "revenue" → `total_sales_amt`) |
| **Database Executor** | Runs SQL queries or MongoDB aggregation pipelines against your connected data source |
| **Statistical Analyser** | Calculates mean, variance, standard deviation, and flags anomalies in numeric data |
| **PII Scanner** | Regex-based scanner that detects and redacts emails, SSNs, and credit card numbers |

---

## End-to-End Flow

Here's what happens when you ask a question:

```mermaid
sequenceDiagram
    participant U as You
    participant F as Frontend (React)
    participant B as Backend (FastAPI)
    participant C as AI Agent Team
    participant D as Your Database

    U->>F: "Show me monthly revenue by region"
    F->>B: POST /query
    B->>C: Start agent pipeline
    C->>C: Router classifies intent as "breakdown"
    C->>C: Schema Resolver maps "revenue" → total_sales_amt
    C->>D: Query Builder runs SQL query
    D-->>C: Raw data returned
    C->>C: Validator checks the numbers
    C->>C: Privacy Guard scans for PII
    C->>C: Narrator writes summary + picks chart type
    C-->>B: JSON response (markdown + chart config)
    B-->>F: API response
    F->>U: Rendered chart + written explanation
```

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 19, TypeScript, Vite, TailwindCSS 4, Recharts (interactive charts), Framer Motion (animations), React Markdown + GFM |
| **Backend** | Python 3.11, FastAPI, Uvicorn |
| **AI Engine** | CrewAI (multi-agent orchestration), LangChain, OpenAI GPT-4o / GPT-4o Mini |
| **Data Layer** | DuckDB (in-memory SQL for CSV/Excel), Pandas, PyMongo (MongoDB), Psycopg2 (PostgreSQL) |
| **Semantic Layer** | Sentence Transformers (local embeddings), Custom synonym engine, Auto-profiler |

---

## Quickstart

### 1. Start the Backend (DataPilot Engine)

```bash
cd datapilot

uv venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
uv pip install -e .

cp .env.example .env
# Add your OPENAI_API_KEY to the .env file

uvicorn api.main:app --reload
```

### 2. Start the Frontend

```bash
cd frontend

npm install
npm run dev
```

Open `http://localhost:5173` — the frontend talks to the API at `http://localhost:8000` automatically.

---

## Supported Data Sources

| Source | How to Connect |
|---|---|
| **CSV / Excel** | Upload directly through the web interface |
| **PostgreSQL** | Provide a connection string via the `/dataset/connect` endpoint |
| **MongoDB** | Provide a MongoDB URI — agents auto-generate aggregation pipelines |
| **DuckDB** | Used internally as the in-memory SQL engine for uploaded files |

---

## Limitations (Honest Assessment)

- **Read-only:** DataPilot will never run INSERT, UPDATE, or DELETE on your database. It only reads data.
- **Deep mode takes time:** Because 10 agents collaborate and cross-check each other, complex queries take 30-60 seconds. This is by design — accuracy over speed.

---

## The Vision

Dashboards are static. They show you what someone *thought* you'd ask last quarter.

DataPilot is a living analytics layer — you ask any question, in plain English, and get a verified answer with charts. No tickets. No waiting. No hallucinations.

**Built with rigor. Built for production.**
