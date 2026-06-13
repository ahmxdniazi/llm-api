<div align="center">

![Local LLM API Wrapper](banner.svg)

<br/>

[![Python](https://img.shields.io/badge/Python-3.14-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black?style=for-the-badge)](https://ollama.com)
[![Mistral](https://img.shields.io/badge/Mistral_7B-Model-FF7000?style=for-the-badge)](https://mistral.ai)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

**A production-ready REST API that wraps a locally running Mistral 7B model via Ollama.**  
Chat, summarize, and monitor — all running privately on your own machine. No cloud. No cost.

</div>

---

## What This Is

A clean FastAPI wrapper around [Ollama](https://ollama.com) that turns a local language model into a proper REST API with:

- **Three endpoints** — `/health`, `/chat`, `/summarize`
- **API key authentication** via `X-API-Key` header
- **Request latency tracking** logged on every call
- **Auto-generated Swagger UI** at `/docs`
- **CORS support** for browser-based clients

---

## Demo

> All responses come from Mistral 7B running locally — no internet required after setup.

### 1 · Install Ollama and pull the model
![Installing Ollama](screenshots/01_installing_ollama.png)

### 2 · Install Python dependencies
![Installing Python packages](screenshots/02_installing_python_packages.png)

### 3 · Start the server
![Server running](screenshots/03_server_running.png)

### 4 · Swagger UI — all endpoints visible
![Swagger UI](screenshots/04_swagger_ui.png)

### 5 · Test `/health` via PowerShell
![Health endpoint test](screenshots/05_health_endpoint_test.png)

### 6 · `/health` returns 200 OK in Swagger
![Health 200 OK](screenshots/06_health_200_ok.png)

### 7 · Send a prompt to `/chat`
![Chat request](screenshots/07_chat_request.png)

### 8 · Mistral responds with a full answer
![Chat response](screenshots/08_chat_response.png)

### 9 · Send text to `/summarize`
![Summarize request](screenshots/09_summarize_request.png)

### 10 · Summarized result returned in 36 seconds
![Summarize response](screenshots/10_summarize_response.png)

---

## Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `GET` | `/health` | None | Liveness check + Ollama ping |
| `POST` | `/chat` | `X-API-Key` | Free-form prompt → LLM response |
| `POST` | `/summarize` | `X-API-Key` | Long text → concise summary |
| `GET` | `/docs` | None | Auto-generated Swagger UI |

---

## Quick Start

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed

### 1 — Clone the repo

```bash
git clone https://github.com/niazi/llm-api.git
cd llm-api
```

### 2 — Install dependencies

```bash
pip install -r requirements.txt
```

### 3 — Pull the model

```bash
ollama pull mistral
```

### 4 — Set your API key

Copy `.env.example` to `.env` and set your key:

```bash
cp .env.example .env
```

```env
API_KEY=your-secret-key-here
```

### 5 — Run the server

```bash
python -m uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` to see the live Swagger UI.

---

## Usage Examples

**Health check:**
```bash
curl http://127.0.0.1:8000/health
# {"status":"ok","ollama_reachable":true}
```

**Chat:**
```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "X-API-Key: your-secret-key" \
  -H "Content-Type: application/json" \
  -d '{"text": "What is machine learning?"}'
```

**Summarize:**
```bash
curl -X POST http://127.0.0.1:8000/summarize \
  -H "X-API-Key: your-secret-key" \
  -H "Content-Type: application/json" \
  -d '{"text": "Paste your long text here..."}'
```

---

## Project Structure

```
llm-api/
├── main.py              ← FastAPI app (endpoints, auth, Ollama calls)
├── requirements.txt     ← Python dependencies
├── .env.example         ← Environment variable template
├── .gitignore
├── banner.svg           ← Repo banner
├── README.md
└── screenshots/         ← Step-by-step demo screenshots
    ├── 01_installing_ollama.png
    ├── 02_installing_python_packages.png
    ├── 03_server_running.png
    ├── 04_swagger_ui.png
    ├── 05_health_endpoint_test.png
    ├── 06_health_200_ok.png
    ├── 07_chat_request.png
    ├── 08_chat_response.png
    ├── 09_summarize_request.png
    └── 10_summarize_response.png
```

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **FastAPI** | REST API framework with auto docs |
| **Uvicorn** | ASGI server |
| **Ollama** | Local model runtime |
| **Mistral 7B** | Open-source language model |
| **python-dotenv** | Environment variable management |
| **Pydantic** | Request/response validation |

---

## Key Design Decisions

**Why FastAPI?** Auto-generates OpenAPI docs, handles async natively, and Pydantic models give free input validation — all with minimal boilerplate.

**Why Ollama?** Simplest way to run open-source models locally on CPU or GPU without Docker or complex setup.

**Why API key auth?** A simple but interview-relevant security layer. In production this would be replaced with OAuth2 or JWT tokens.

**Why log latency?** Local model speed varies by hardware. Latency data is the foundation for the benchmarking project (Project 3 in this series).

---

<div align="center">

Built by **niazi** · Part of the AI Automation Projects series

</div>
