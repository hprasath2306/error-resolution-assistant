#!/usr/bin/env bash

# ErrorResolve AI - Startup Script
# Works on Mac, Linux, and Windows (Git Bash / WSL)

set -e

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# Colors (works in most terminals)
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

print_banner() {
    echo ""
    echo -e "${CYAN}╔══════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║     ErrorResolve AI - Startup Script     ║${NC}"
    echo -e "${CYAN}╚══════════════════════════════════════════╝${NC}"
    echo ""
}

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

cleanup() {
    echo ""
    log_info "Shutting down services..."
    if [ -n "$BACKEND_PID" ]; then
        kill "$BACKEND_PID" 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill "$FRONTEND_PID" 2>/dev/null || true
    fi
    log_info "All services stopped."
    exit 0
}

trap cleanup SIGINT SIGTERM

detect_os() {
    case "$(uname -s)" in
        Darwin*)  OS="mac" ;;
        Linux*)   OS="linux" ;;
        MINGW*|MSYS*|CYGWIN*) OS="windows" ;;
        *)        OS="unknown" ;;
    esac
    log_info "Detected OS: $OS"
}

check_prerequisites() {
    log_info "Checking prerequisites..."

    if ! command -v python3 &>/dev/null && ! command -v python &>/dev/null; then
        log_error "Python 3 is not installed. Please install Python 3.10+ first."
        exit 1
    fi

    PYTHON_CMD="python3"
    if ! command -v python3 &>/dev/null; then
        PYTHON_CMD="python"
    fi

    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
    log_info "Python version: $PYTHON_VERSION"

    if ! command -v node &>/dev/null; then
        log_error "Node.js is not installed. Please install Node.js 18+ first."
        exit 1
    fi

    NODE_VERSION=$(node --version)
    log_info "Node.js version: $NODE_VERSION"

    if ! command -v npm &>/dev/null; then
        log_error "npm is not installed. Please install npm first."
        exit 1
    fi
}

setup_backend() {
    log_info "Setting up backend..."
    cd "$BACKEND_DIR"

    if [ ! -d "venv" ]; then
        log_info "Creating Python virtual environment..."
        $PYTHON_CMD -m venv venv
    fi

    if [ "$OS" = "windows" ]; then
        ACTIVATE="$BACKEND_DIR/venv/Scripts/activate"
    else
        ACTIVATE="$BACKEND_DIR/venv/bin/activate"
    fi

    source "$ACTIVATE"
    log_info "Virtual environment activated."

    log_info "Installing Python dependencies..."
    pip install -r requirements.txt --quiet

    if [ ! -f ".env" ]; then
        if [ -f ".env.example" ]; then
            cp .env.example .env
            log_warn "Created .env from .env.example — please add your GEMINI_API_KEY"
            echo ""
            echo -e "${YELLOW}┌─────────────────────────────────────────────────────────┐${NC}"
            echo -e "${YELLOW}│  IMPORTANT: Edit backend/.env and add your API key      │${NC}"
            echo -e "${YELLOW}│  GEMINI_API_KEY=your_key_here                           │${NC}"
            echo -e "${YELLOW}│  Get one free at: https://aistudio.google.com/apikey    │${NC}"
            echo -e "${YELLOW}└─────────────────────────────────────────────────────────┘${NC}"
            echo ""
        fi
    fi
}

setup_frontend() {
    log_info "Setting up frontend..."
    cd "$FRONTEND_DIR"

    if [ ! -d "node_modules" ]; then
        log_info "Installing Node.js dependencies..."
        npm install --silent
    fi
}

start_backend() {
    log_info "Starting backend server on http://localhost:5000..."
    cd "$BACKEND_DIR"

    if [ "$OS" = "windows" ]; then
        source "$BACKEND_DIR/venv/Scripts/activate"
    else
        source "$BACKEND_DIR/venv/bin/activate"
    fi

    $PYTHON_CMD app.py &
    BACKEND_PID=$!
    sleep 2

    if kill -0 "$BACKEND_PID" 2>/dev/null; then
        log_info "Backend started successfully (PID: $BACKEND_PID)"
    else
        log_error "Backend failed to start. Check logs above."
        exit 1
    fi
}

start_frontend() {
    log_info "Starting frontend server on http://localhost:5173..."
    cd "$FRONTEND_DIR"
    npm run dev &
    FRONTEND_PID=$!
    sleep 3

    if kill -0 "$FRONTEND_PID" 2>/dev/null; then
        log_info "Frontend started successfully (PID: $FRONTEND_PID)"
    else
        log_error "Frontend failed to start. Check logs above."
        exit 1
    fi
}

open_browser() {
    sleep 2
    URL="http://localhost:5173"
    log_info "Opening $URL in your browser..."

    case "$OS" in
        mac)    open "$URL" 2>/dev/null || true ;;
        linux)  xdg-open "$URL" 2>/dev/null || true ;;
        windows) start "$URL" 2>/dev/null || cmd.exe /c start "$URL" 2>/dev/null || true ;;
    esac
}

# ─── Main ───────────────────────────────────────────────

print_banner
detect_os
check_prerequisites
setup_backend
setup_frontend

echo ""
log_info "Starting services..."
echo ""

start_backend
start_frontend
open_browser

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ErrorResolve AI is running!                        ║${NC}"
echo -e "${GREEN}║                                                     ║${NC}"
echo -e "${GREEN}║  Frontend:  http://localhost:5173                    ║${NC}"
echo -e "${GREEN}║  Backend:   http://localhost:5000                    ║${NC}"
echo -e "${GREEN}║                                                     ║${NC}"
echo -e "${GREEN}║  Press Ctrl+C to stop all services                  ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

wait
