# AI Chatbot with Token & Cost Analytics

![Chatbot Screenshot](screenshots/screenshots.png)

A FastAPI-based chatbot powered by Groq's LLM API (`openai/gpt-oss-120b`), with a built-in usage analytics layer that tracks token consumption, response latency, and estimated API cost for every conversation.

## Features

- **Async chatbot backend** – built with FastAPI, non-blocking request handling
- **Streaming responses** – replies stream word-by-word to the frontend (Server-Sent style via `StreamingResponse`)
- **Usage analytics** – every query logs input/output tokens, response time, and estimated cost to a local SQLite database
- **Live dashboard** – single-page UI with chat on one side and real-time analytics (total queries, tokens, cost, avg response time, recent query log) on the other, no manual refresh needed
- **No frontend framework** – plain HTML/CSS/JS, kept intentionally simple

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, SQLite
- **LLM:** Groq API (`openai/gpt-oss-120b`)
- **Frontend:** HTML, CSS, vanilla JavaScript (fetch API)

## How Analytics Work

| Endpoint | Token counting |
|---|---|
| `/chat` | Exact — read directly from Groq's response `usage` object |
| `/chat-stream` | Estimated — Groq doesn't return exact usage mid-stream, so tokens are approximated from word count (flagged as `is_estimated: true` in the logs) |

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/agnihotrikashish102005-dev/AI-Chatbot-Token-Analytics.git
   cd AI-Chatbot-Token-Analytics
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Add your Groq API key — copy `.env.example` to `.env` and fill in your key:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```
   (Get a free key at [console.groq.com](https://console.groq.com))

4. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

5. Open `http://127.0.0.1:8000` in your browser.

## API Endpoints

- `GET /` — chat + analytics dashboard (single page)
- `POST /chat` — non-streaming chat, returns full reply + exact token usage
- `POST /chat-stream` — streaming chat (used by the UI)
- `GET /analytics` — aggregated stats (total queries, tokens, cost, avg response time)
- `GET /analytics/recent?limit=N` — most recent N queries with per-query breakdown

## Why this project

Most beginner chatbot projects stop at "call an API, show the response." This one adds the layer that real production LLM applications actually need — visibility into how much a chatbot is costing and how fast it's responding, which is a common concern for teams running LLM features at scale.
