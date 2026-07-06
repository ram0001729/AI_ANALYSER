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
