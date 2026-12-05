<div align="center">

# AI-based Weather Agent

**Daily personalised weather emails, written by Google Gemini and orchestrated with n8n.**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![n8n](https://img.shields.io/badge/n8n-EA4B71?style=flat&logo=n8n&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=flat&logo=googlegemini&logoColor=white)
![Gmail API](https://img.shields.io/badge/Gmail%20API-EA4335?style=flat&logo=gmail&logoColor=white)
![OpenWeatherMap](https://img.shields.io/badge/OpenWeatherMap-EB6E4B?style=flat&logo=openweathermap&logoColor=white)

</div>

## Overview

The Weather AI Agent is a small backend plus automation pipeline that delivers a personalised weather update to each registered user every morning. A FastAPI service backed by PostgreSQL stores users (name, email, city), and an n8n workflow fetches that list on a schedule and hands it to a Gemini-powered AI agent. The agent calls OpenWeatherMap for each user's city, writes a short professional weather summary, and sends it through Gmail.

## Features

- **User registration** via a REST endpoint or a built-in HTML form (name, email, city).
- **PostgreSQL storage** with a `/users` endpoint that returns all registered users as JSON (via psycopg2 and pandas).
- **Scheduled automation**: an n8n Schedule Trigger runs the pipeline daily at 08:00.
- **Tool-using AI agent**: a LangChain agent in n8n, backed by Google Gemini, decides when to call its OpenWeatherMap and Gmail tools.
- **Personalised emails**: one email per user, containing only their city's weather, with the subject `Today's Weather Update for <City>`.
- **External access**: the FastAPI service is exposed to n8n through an ngrok tunnel.

## Architecture

```mermaid
flowchart LR
    U[User] -->|"POST /register"| API[FastAPI service]
    API -->|INSERT| DB[(PostgreSQL users)]

    subgraph n8n["n8n workflow"]
        T["Schedule Trigger (08:00)"] --> H["HTTP Request GET /users"]
        H --> A[AI Agent]
        M[Google Gemini Chat Model] -. model .-> A
        MEM[Simple Memory] -. memory .-> A
        W[OpenWeatherMap tool] -. tool .-> A
        G[Gmail send tool] -. tool .-> A
    end

    H -->|"via ngrok"| API
    API -->|SELECT| DB
    W --> OWM[(OpenWeatherMap API)]
    G --> R[Recipient inbox]
```

## Tech Stack

| Layer | Technology |
| --- | --- |
| API | FastAPI (Python) |
| Database | PostgreSQL, accessed with psycopg2 and pandas |
| Orchestration | n8n (Schedule Trigger, HTTP Request, AI Agent) |
| LLM | Google Gemini (n8n Google Gemini Chat Model node) |
| Weather data | OpenWeatherMap (n8n OpenWeatherMap tool) |
| Email delivery | Gmail API (n8n Gmail tool, OAuth2) |
| Tunnelling | ngrok |

## Project Structure

```
AI-based-Weather-Agent/
├── fastapi_datacollection.py   # FastAPI app: registration form, /register, /users
├── n8n_workflow.json           # Exported n8n workflow (schedule -> fetch users -> AI agent)
├── workflow_diagram.png        # Visual of the n8n workflow
└── README.md
```

## Getting Started

### Prerequisites

- Python 3 with `pip`
- PostgreSQL running locally
- An n8n instance (self-hosted or n8n Cloud)
- ngrok (or another way to make the FastAPI service reachable from n8n)
- Accounts/keys for Google Gemini, OpenWeatherMap and a Gmail account with OAuth2 access

### 1. Database

Create a database named `mydatabase` and a `users` table. The code inserts `name`, `email` and `city`, and the agent prompt also reads an `id` field, so a minimal schema is:

```sql
CREATE TABLE users (
    id    SERIAL PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL,
    city  TEXT NOT NULL
);
```

### 2. FastAPI service

There is no `requirements.txt` yet; install the packages the code imports (`python-multipart` is required by FastAPI for form parsing):

```bash
pip install fastapi uvicorn psycopg2-binary pandas python-multipart
```

Database settings are currently constants at the top of `fastapi_datacollection.py` (no environment variables are read): `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`. Update them to match your PostgreSQL setup, then run:

```bash
uvicorn fastapi_datacollection:app --reload --port 8000
```

| Method | Path | Description |
| --- | --- | --- |
| GET | `/` | Health message |
| GET | `/register` | HTML registration form |
| POST | `/register` | Form fields `name`, `email`, `city`; inserts a user |
| GET | `/users` | Returns all rows of `users` as JSON |

Expose the service so n8n can reach it:

```bash
ngrok http 8000
```

### 3. n8n workflow

1. In n8n, choose **Import from File** and select `n8n_workflow.json`.
2. Open the **HTTP Request** node and replace the URL with your own public URL followed by `/users`.
3. Create and attach these credentials (the IDs in the export belong to the original instance and will not resolve):
   - **Google Gemini (PaLM) API** on the *Google Gemini Chat Model* node
   - **OpenWeatherMap API** on the *OpenWeatherMap* node
   - **Gmail OAuth2** on the *Send a message in Gmail* node
4. Check the **Schedule Trigger** time and timezone, then activate the workflow.

## How it works

**Scheduling.** The Schedule Trigger fires at 08:00 (in the n8n instance's timezone) and calls `GET /users`. n8n turns the returned JSON array into one item per user, so the AI Agent runs once for each registered user.

**Agent and tool routing.** The AI Agent receives each user's `name`, `city`, `email` and `id` through n8n expressions in its prompt. It has two tools, and their parameters are filled by the model through `$fromAI(...)`:

- *OpenWeatherMap*: the agent supplies `City` (and `Language`) to fetch current conditions.
- *Send a message in Gmail*: the agent supplies `To`, `Subject` and `Message`.

The model therefore decides the tool order itself: look up the weather, compose the text, then send the email.

**Prompt design.** The prompt frames the agent as an email-reporting assistant and constrains it to fetch today's weather (temperature, condition, humidity), write a short professional message, send it only to that record's address, and use the fixed subject line `Today's Weather Update for <City>`.

**Memory.** A Simple Memory (window buffer) node is attached with a fixed session key, so recent agent context is shared across runs rather than kept per user.

## Roadmap

- Move database settings and the API base URL into environment variables and add a `requirements.txt`.
- Validate input and enforce unique emails on registration; add an unsubscribe endpoint.
- Add a per-user preferred send time and timezone instead of a single global 08:00 run.
- Containerise FastAPI, PostgreSQL and n8n with Docker Compose so ngrok is no longer needed.

## Author

**Devin Shiv** — M.Sc. Computer Science (AI/ML)
GitHub: [@DevinSH436](https://github.com/DevinSH436)
