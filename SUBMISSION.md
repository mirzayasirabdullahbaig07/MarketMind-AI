# Competition documentation: MarketMind AI
**Overview:** One dashboard for leads, scoring, campaigns, content, follow-ups and analytics.

**Problem statement:** PS 02. Small businesses lose opportunities because lead tracking, marketing and follow-up are manual and scattered.

**Proposed solution:** Specialized agents over one lead database, coordinated by an orchestrator.

**Architecture, methodology, ML model, dataset:** see README.md.

**Technologies:** Python, Streamlit, Pandas, NumPy, scikit-learn, Plotly, SQLite.

**Implementation:** data layer and validation, scoring model, agents, orchestrator, interface.

**API integration:** Groq chat completions (`openai/gpt-oss-120b`, set by `GROQ_MODEL`). Lead details used in a follow-up are sent to Groq when a key is set.

**Screenshots:** to be captured from your run: Dashboard, Leads, AI assistant, Analytics.

**Challenges:** no real conversion history (synthetic data used); keeping LLM text separate from computed numbers; working without an API key.

**Future enhancements:** train on real outcomes, login, hosted database, email/CRM integration, campaign-level result tracking.
