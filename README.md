# AI Inference Gateway

A professional, asynchronous API gateway that wraps a local LLM execution layer into a scalable, production-grade web service. Built using **FastAPI** and the modern **Google GenAI SDK**, this gateway allows external client applications to reliably run inference using the Gemini 2.5 Flash engine over standard HTTP.

## 🚀 Key Features

*   **Strict Type Safety & Data Validation:** Utilizes Pydantic models to catch and reject malformed client inputs *before* triggering upstream compute/costs.
*   **Asynchronous Non-Blocking I/O:** Leverages FastAPI's event loop and `asyncio.to_thread` to process thousands of concurrent client interactions seamlessly while awaiting token generation.
*   **Ecosystem Resilience:** Implements native `try-except` filters converting raw internal failures into precise HTTP status codes (`503 Service Unavailable`, `504 Gateway Timeout`).
*   **Deterministic Safety Gate:** Enforces a strict **30-second** timeout limit via `asyncio.wait_for` to guarantee infrastructure responsiveness.

## 🛠️ Tech Stack

*   **Core Framework:** FastAPI
*   **ASGI Web Server:** Uvicorn
*   **Validation Layer:** Pydantic v2
*   **AI Engine:** Google GenAI SDK (`gemini-2.5-flash`)
*   **Environment Management:** Python-dotenv

## 🔧 Installation & Setup

1. **Clone the repository:**
```bash
   git clone [https://github.com/sanjayr123-4/ai_gateway.git](https://github.com/sanjayr123-4/ai_gateway.git)
   cd ai_gateway
