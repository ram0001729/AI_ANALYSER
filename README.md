# AI Code Review Assistant

A modern, full-stack, AI-powered Code Review Assistant inspired by CodeRabbit, GitHub Copilot, and Cursor.

## Tech Stack

### Frontend
- **Framework**: React (Vite) + TypeScript
- **Styling**: Tailwind CSS + Framer Motion
- **State Management**: Zustand
- **Data Fetching**: React Query
- **Editor**: Monaco Editor

### Backend
- **Framework**: FastAPI (Async Python)
- **Database**: PostgreSQL + SQLAlchemy
- **Caching & Background Jobs**: Redis + Celery
- **AI Orchestration**: LiteLLM, LangChain
- **Code Parsing**: Tree-sitter

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js (v18+)
- Python (v3.10+)

### Local Development

1. Start background services (PostgreSQL, Redis):
   ```bash
   docker-compose up -d
   ```

2. Setup Backend:
   ```bash
   cd backend
   python -m venv venv
   # activate venv
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

3. Setup Frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## Fine-Tuned Qwen Model

The backend can use the optional Qwen2.5-Coder-1.5B QLoRA model for review agents, repository analysis, and chat. Training, adapter merging, and local serving instructions are in [`backend/fine_tuning/README.md`](backend/fine_tuning/README.md). Gemini remains the default unless `LLM_MODEL` is configured.
