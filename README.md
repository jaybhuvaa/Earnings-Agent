# Earnings Agent

A multi-agent pipeline that turns earnings call transcripts into structured analysis, blog posts, and Twitter threads — all in under 90 seconds.

Built at the **Agents of Tomorrow Hackathon** (Subconscious × ACM @ Northeastern University).

---

## What It Does

Enter a company name. Three AI agents do the rest:

| Agent | Role | Output |
|-------|------|--------|
| 🔍 Agent 1 — Analyst | Searches the web for latest earnings data and analyzes it | Structured financial breakdown (metrics, sentiment, bull/bear case, analyst Q&A) |
| ✍️ Agent 2 — Writer | Transforms the analysis into a readable article | Casual blog post for retail investors |
| 🐦 Agent 3 — Social | Converts insights into social media content | Copy-paste-ready Twitter/X thread with character counts |

```
Company Name → [Analyst Agent] → [Writer Agent] → [Social Agent] → Dashboard
```

---

## Demo

![Earnings Agent Demo](demo.gif)

---

## Tech Stack

- **Subconscious SDK** — AI agent engine (TIM-GPT) with web search, news search, and page reader tools
- **Pydantic** — Structured output schemas for all three agents
- **Streamlit** — Dashboard UI
- **Python** — Everything runs in Python, no frontend framework needed

---

## How It Works

Each agent is a single `client.run()` call to the Subconscious API:

```python
from subconscious import Subconscious
from pydantic import BaseModel

client = Subconscious(api_key="your-key")

class EarningsAnalysis(BaseModel):
    company: str
    revenue: str
    sentiment: str
    # ... structured fields

run = client.run(
    engine="tim-gpt",
    input={
        "instructions": "Analyze the latest earnings for NVIDIA...",
        "tools": [
            {"type": "platform", "id": "web_search"},
            {"type": "platform", "id": "news_search"},
            {"type": "platform", "id": "page_reader"},
        ],
        "answerFormat": EarningsAnalysis,
    },
    options={"await_completion": True},
)
```

The pipeline chains all three agents sequentially — each agent's output feeds into the next.

---

## Setup

```bash
# Clone
git clone https://github.com/jaykumar/earnings-agent.git
cd earnings-agent

# Install dependencies
pip install -r requirements.txt

# Add your Subconscious API key
cp .env.example .env
# Edit .env and add your key

# Run the dashboard
streamlit run app.py
```

---

## Project Structure

```
earnings-agent/
├── agent.py          # 3 agent functions + pipeline orchestrator
├── app.py            # Streamlit dashboard (4 tabs)
├── models.py         # Pydantic schemas
├── demo_data.py      # Cached demo results
├── requirements.txt  # Dependencies
├── .env.example      # API key template
└── README.md
```

---

## Requirements

```
subconscious-sdk
pydantic
streamlit
python-dotenv
```

---

## Features

- **Structured Output** — Every agent returns typed, validated JSON via Pydantic
- **Web Research** — Agent 1 uses web search, news search, and page reader to find real earnings data
- **Demo Mode** — Toggle offline mode for reliable demos with cached results
- **Download** — Export analysis as JSON, blog as Markdown, thread as plain text
- **Character Validation** — Twitter thread shows per-tweet character counts with warnings for over-limit tweets

---

## Built By

**Jaykumar** — MS Computer Science, Northeastern University

Built at the Agents of Tomorrow Hackathon, March 2026, hosted by Subconscious × ACM.

---

## License

MIT