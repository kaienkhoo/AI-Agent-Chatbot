# AI-Powered Customer Support & Ordering Agent

A full-stack AI customer support application that combines LLM tool calling with backend-controlled business operations and transactional PostgreSQL workflows.

The project explores how AI agents can interact with structured business data and assist with purchases while keeping validation, execution and transaction control within the backend.

## Features

- Conversational product availability and pricing queries
- Existing order lookup and status retrieval
- Backend-controlled, multi-step LLM tool calling
- Strict tool argument validation using Pydantic
- Human-in-the-loop order preparation and confirmation
- Expiring order drafts
- Transactional inventory updates
- Idempotent order confirmation
- Configurable demo ordering feature flag
- Automated regression tests and LLM tool-selection evaluations

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, JavaScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| AI | OpenAI Responses API |
| Database | PostgreSQL, Psycopg |
| Testing | Pytest, unittest.mock, FastAPI TestClient |
| Version control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    UI[React Frontend]
    API[FastAPI Routes]
    AGENT[Agent Orchestration]
    LLM[OpenAI Responses API]
    TOOLS[Tool Handlers]
    VALIDATION[Pydantic Schemas]
    DB[Database Access Layer]
    PG[(PostgreSQL)]

    UI <-->|HTTP / JSON| API
    API --> VALIDATION
    API -->|Chat| AGENT
    AGENT <-->|Model responses and tool results| LLM
    AGENT --> VALIDATION
    AGENT --> TOOLS
    TOOLS --> DB
    API -->|Direct order operations| DB
    DB <--> PG
```

The backend follows a modular monolith architecture, separating HTTP routing, validation, agent orchestration, tool execution and database access.

The LLM does not have direct access to PostgreSQL. It proposes structured tool calls, which the backend validates and executes using predefined handlers.

## Key Engineering Decisions

### Backend-Controlled Tool Calling

The agent uses the OpenAI Responses API directly rather than relying on a high-level agent framework.

The backend is responsible for:

- Defining available tools
- Parsing and validating tool arguments
- Dispatching approved tool handlers
- Returning tool results to the model
- Managing sequential tool execution
- Enforcing a maximum number of tool execution rounds

This approach provides explicit control over the agent execution lifecycle and makes the underlying orchestration mechanism easier to inspect.

### Human-in-the-Loop Ordering

Order preparation and confirmation are intentionally separated.

1. The customer expresses purchase intent.
2. The LLM requests the order preparation tool.
3. The backend validates the request and creates a pending order draft.
4. The frontend displays the product, quantity and total price.
5. The customer explicitly confirms the order.
6. The backend creates the order and deducts inventory within a database transaction.

The LLM cannot directly confirm an order.

Preparing a draft does not reserve or deduct inventory. Availability is checked again during confirmation.

### Transactional Consistency and Idempotency

Order confirmation uses PostgreSQL transactions, row-level locking and conditional inventory updates.

- Row-level locking serializes competing confirmation requests for the same draft.
- Conditional stock updates prevent inventory from being deducted when insufficient stock remains.
- Order creation, inventory deduction and draft confirmation occur within a single transaction.
- Repeated confirmation requests for a successfully confirmed draft return its existing order rather than creating another one.

These mechanisms are designed to address duplicate order creation and overselling. Dedicated concurrent integration testing remains future work.

### Validation and Execution Boundaries

Pydantic validates structured tool arguments before execution. PostgreSQL constraints provide an additional layer of data integrity protection.

Demo ordering is controlled through an environment-based feature flag and backend checks.

## Project Structure

```text
AI-Agent-Chatbot/
├── .env.example
├── backend/
│   ├── main.py
│   ├── agent.py
│   ├── agent_tools.py
│   ├── schemas.py
│   ├── db.py
│   ├── test_main.py
│   ├── eval_cases.py
│   ├── run_eval.py
│   ├── requirements.txt
│   └── scripts/
│       ├── schema.sql
│       ├── seed.sql
│       └── inspect_db.sql
└── frontend/
    ├── .env.example
    ├── package.json
    └── src/
        ├── App.jsx
        └── components/
            ├── ChatMessage.jsx
            ├── OrderDraftCard.jsx
            └── OrderConfirmation.jsx
```

## Getting Started

### Prerequisites

- Python
- Node.js and npm
- PostgreSQL
- OpenAI API key with access to the model configured in `backend/agent.py`

### 1. Configure Environment Variables

From the project root:

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
```

Update the root `.env` with your OpenAI API key and PostgreSQL connection details.

```dotenv
OPENAI_API_KEY=your_api_key_here
DATABASE_URL=postgresql://your_username@localhost:5432/ai_agent_db
ENABLE_DEMO_ORDERS=false
```

Set `ENABLE_DEMO_ORDERS=true` to enable the local demonstration ordering workflow.

The frontend configuration is:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

Actual environment files should not be committed to version control.

### 2. Initialize PostgreSQL

Create a database named `ai_agent_db`.

Run the following commands from the project root, replacing `YOUR_POSTGRES_USER` with your PostgreSQL username. Adjust the port if your PostgreSQL installation uses a different one.

```bash
createdb -h localhost -p 5432 -U YOUR_POSTGRES_USER ai_agent_db

psql -h localhost -p 5432 -U YOUR_POSTGRES_USER \
  -d ai_agent_db -v ON_ERROR_STOP=1 \
  -f backend/scripts/schema.sql

psql -h localhost -p 5432 -U YOUR_POSTGRES_USER \
  -d ai_agent_db -v ON_ERROR_STOP=1 \
  -f backend/scripts/seed.sql
```

The schema script creates the required tables and constraints. The seed script initializes demonstration products and orders without overwriting existing records.

### 3. Start the Backend

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate

cd backend
pip install -r requirements.txt

uvicorn main:app --reload --port 8000
```

FastAPI documentation is available at:

`http://localhost:8000/docs`

### 4. Start the Frontend

In a separate terminal, from the project root:

```bash
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

Open `http://localhost:5173`.

## Example Interactions

Try asking:

- Is product 102 in stock?
- What is the price of product 101?
- What is the status of order 5001?
- What product is included in order 5001?
- I would like to order two units of product 101.

For ordering, enable demo ordering and confirm the generated draft using the frontend.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/chat` | Process a conversation through the agent |
| GET | `/products` | Retrieve available product records |
| GET | `/products/{product_id}` | Retrieve a specific product |
| POST | `/order-drafts` | Prepare an order draft |
| POST | `/order-drafts/{draft_id}/confirm` | Confirm an existing draft |

## Testing and Evaluation

### Automated Regression Tests

From the backend directory with the virtual environment activated:

```bash
python -m pytest -q
```

The regression suite covers agent orchestration, tool argument validation, failure handling, tool execution limits and order preparation safeguards.

External dependencies are mocked where appropriate to provide predictable test inputs. Some existing tests require an initialized PostgreSQL database.

### LLM Tool-Selection Evaluation

```bash
python run_eval.py
```

The evaluation suite checks whether the model produces the expected tool execution sequences for predefined customer requests. This may consume OpenAI API credits.

### Latest Verification

| Verification | Result |
|---|---|
| Automated regression tests | 22/22 passed |
| Agent tool-sequence evaluations | 4/4 passed |
| Frontend production build | Successful |
| Fresh database initialization | Successful |
| Manual end-to-end ordering workflow | Verified |

## Known Limitations

This application is a local demonstration MVP, not a production commerce platform.

Current limitations include:

- No customer authentication or resource-level authorization
- No payment or actual order fulfillment integration
- No inventory reservation during draft preparation
- No guaranteed price reservation between preparation and confirmation
- No persistent conversation history
- No automated expired-draft cleanup
- No comprehensive concurrent integration test suite
- Limited AI evaluation coverage
- No public production deployment

## Future Improvements

- Authentication and order ownership authorization
- Expanded AI evaluations and execution tracing
- RAG-based retrieval for store policies and product documentation
- Dedicated database integration and concurrency testing
- Comparison with higher-level agent orchestration frameworks
- Containerized deployment and CI/CD

## Learning Objectives

This project was developed to gain hands-on experience in full-stack AI application engineering, with an emphasis on understanding LLM orchestration, API design, database transactions, validation, testing and architectural trade-offs before adopting higher-level abstractions.