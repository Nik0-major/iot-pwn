#!/bin/bash
# IoT-PWN Learning Tracker - Development Start Script
# Starts both backend (FastAPI) and frontend (Vite) servers

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "======================================"
echo "  IoT-PWN Learning Tracker"
echo "  Development Server"
echo "======================================"

# Activate venv
if [ -f "$PROJECT_DIR/.venv/bin/activate" ]; then
    source "$PROJECT_DIR/.venv/bin/activate"
fi

# Ensure database is initialized
echo "[*] Initializing database..."
cd "$PROJECT_DIR"
python -c "
from server.database import Base, engine
from sqlalchemy import create_engine
from server.config import DATABASE_URL_SYNC
from server.models import *
sync_engine = create_engine(DATABASE_URL_SYNC)
Base.metadata.create_all(sync_engine)
from sqlalchemy.orm import Session
from server.services.seed import run_all_seeds
with Session(sync_engine) as s:
    run_all_seeds(s)
sync_engine.dispose()
print('[+] Database ready')
"

# Start backend
echo "[*] Starting backend (port 8000)..."
uvicorn server.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

# Start frontend
echo "[*] Starting frontend (port 5173)..."
cd "$PROJECT_DIR/web"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "[+] Backend:  http://127.0.0.1:8000"
echo "[+] Frontend: http://localhost:5173"
echo "[+] API Docs: http://127.0.0.1:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"

# Cleanup on exit
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM
wait
