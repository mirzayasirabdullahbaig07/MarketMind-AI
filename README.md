![MarketMind AI](assets/banner.svg)

# MarketMind AI

An agentic business growth platform that helps small businesses manage leads, plan marketing, follow up and understand performance.

Built for **Problem Statement 02: AI-Powered Business Growth & Marketing Automation Platform**.

![Python](https://img.shields.io/badge/Python-3.10+-172033) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-5B3DF5) ![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-475067)

## Team
- **Hamna Munir**
- **Mirza Yasir Abdullah Baig**

## The problem
Small businesses often track leads, plan campaigns and follow up by hand across separate tools, so opportunities get missed.

## Features
| Module | What it does |
|---|---|
| Overview | KPIs with period comparison, acquisition trend, funnel, insights, recent leads |
| Leads | Add, search, filter, update and delete leads |
| Lead Intelligence | Predicts conversion probability and priority |
| Campaigns | Drafts campaigns and records status, spend and revenue |
| Content Planner | Post ideas, captions, hashtags and a dated calendar, with saved calendars |
| Follow-ups | Idle-day rule and batch drafting of messages (never sends them) |
| Analytics | Charts, report export and lead CSV download |
| AI Assistant | Routes a request to the relevant agents |
| Settings | Profile name, role and AI connection status |

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # Windows: copy .env.example .env
streamlit run app.py
```

**Demo mode:** without `GROQ_API_KEY`, scoring, analytics and storage still work. Written content comes from labelled templates and requests are routed by keywords.

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Enables AI-written content and AI routing |
| `GROQ_MODEL` | Defaults to `openai/gpt-oss-120b` |

## Architecture
```mermaid
flowchart LR
  UI[Streamlit app] --> O[Orchestrator]
  O --> L[Lead Intelligence]
  O --> S[Marketing Strategy]
  O --> C[Content Creation]
  O --> F[Follow-up]
  O --> A[Business Analytics]
  L --> M[scikit-learn model]
  L & F & A --> D[(SQLite)]
  S & C & F --> G[Groq API]
  O --> G
```

The orchestrator asks Groq (or keyword rules) which agents to run and in what order. Each agent works independently.

## Machine learning
- **Model:** logistic regression with scaled numeric features and one-hot encoded lead source.
- **Features:** budget, interactions, email opens, days since contact, source.
- **Training data:** 3,000 synthetic records, 75/25 stratified split.
- **Test results:** accuracy about 72%, ROC AUC about 0.79.
- **Priority:** High ≥ 70%, Medium 40–69%, Low < 40%.

> These results measure how well the model recovers a simulated pattern. They are **not** real-world accuracy. Retrain on your own won and lost leads before relying on scores.

## Sample data
On first run, `src/seed.py` generates fictional leads and 6 campaigns with illustrative spend and revenue. The figures are designed for demonstration and are not real business results.

## Project structure
```text
app.py             Pages and navigation
src/agents.py      Agents, orchestrator, Groq client
src/ml.py          Training and scoring
src/db.py          SQLite storage and validation
src/seed.py        Demo data generator
src/metrics.py     KPIs and insights
src/dash.py        Dashboard components
src/ui.py          Shared styles and widgets
data/              Local database
models/            Saved model
assets/            Banner
```

## Deployment (Streamlit Community Cloud)
1. Push this folder to GitHub, without `.env`.
2. Create an app with `app.py` as the main file.
3. Add `GROQ_API_KEY = "your-key"` under **Secrets**.

## Privacy and limitations
- No login: keep only fictional data on a public deployment.
- SQLite on Streamlit Cloud is not durable across restarts.
- With Groq enabled, lead details used for follow-ups, including notes, are sent to Groq.

## Roadmap
Training on real outcomes, user accounts, a hosted database, email and CRM integrations, per-campaign lead attribution.
