# Smart Concierge Agent

A full-stack intelligent workflow assistant with modular AI agents for task management, summarization, email drafting, and reminders.

## Tech Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy, SQLite
- **Frontend**: React (Vite), plain CSS
- **LLM**: Abstracted client with mock/OpenAI support
- **DevOps**: Docker + docker-compose

## Quick Start

### Local Development

#### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
cp ../.env.example ../.env
# Edit .env with your configuration
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Docker

```bash
cp .env.example .env
# Edit .env with your configuration
docker-compose up --build
```

Access:

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Environment Variables

Create `.env` from `.env.example`:

- `LLM_PROVIDER`: `mock`, `groq` (recommended), or `openai`
- `LLM_API_KEY`: Your Groq or OpenAI API key (depending on provider)
- `LLM_MODEL`: Model name (Groq examples: `llama-3.1-8b-instant`, `llama-3.1-70b-versatile`, `mixtral-8x7b-32768`)
- `DATABASE_URL`: SQLite connection string (default: `sqlite:///./concierge.db`)
- `API_KEY`: Backend API authentication key
- `FRONTEND_URL`: Frontend origin for CORS (default: `http://localhost:5173`)

## Switching LLM Provider

### Using Groq (Recommended - Fast & Free)

1. Set `LLM_PROVIDER=groq` in `.env`
2. Get your free API key from https://console.groq.com
3. Add your `LLM_API_KEY=gsk_...`
4. Set `LLM_MODEL=llama-3.1-8b-instant` (safe default). You can switch to `llama-3.1-70b-versatile` or `mixtral-8x7b-32768`.

### Using OpenAI

1. Set `LLM_PROVIDER=openai` in `.env`
2. Add your `LLM_API_KEY=sk-...`
3. (Optional) Edit `backend/app/llm_client.py` to change model (gpt-3.5-turbo, gpt-4, etc.)

## API Authentication

All protected endpoints require header:

```
x-api-key: <your API_KEY from .env>
```

## Testing

```bash
cd backend
pytest app/tests/
```

## Project Structure

```
smart-concierge/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── agents.py       # AI agent implementations
│   │   ├── llm_client.py   # LLM abstraction layer
│   │   ├── main.py         # FastAPI routes
│   │   └── tests/          # Pytest tests
├── frontend/         # React application
└── docker-compose.yml
```

## Agents

- **TaskManager**: CRUD operations + AI-powered prioritization
- **Summarizer**: Text summarization via LLM
- **EmailAssistant**: Generate email reply drafts
- **ReminderAgent**: Create time-based reminders
