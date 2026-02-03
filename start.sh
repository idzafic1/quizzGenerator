#!/bin/bash
# Quiz Generator - Linux/Mac Start Script
# =========================================

echo ""
echo "  ========================================"
echo "    Quiz Generator - AI Quiz Generation"
echo "  ========================================"
echo ""
echo "  Starting services..."
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}[ERROR] Python3 not found. Please install Python 3.9+${NC}"
    exit 1
fi

# Check for Node.js
if ! command -v node &> /dev/null; then
    echo -e "${RED}[ERROR] Node.js not found. Please install Node.js${NC}"
    exit 1
fi

# Setup Backend
echo -e "${GREEN}[1/4]${NC} Setting up Python virtual environment..."
cd backend

if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

source venv/bin/activate

echo -e "${GREEN}[2/4]${NC} Installing Python dependencies..."
pip install -r requirements.txt --quiet 2>/dev/null

# Check for .env
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}[WARNING] No .env file found! Creating from example...${NC}"
    if [ -f ".env.example" ]; then
        cp .env.example .env
    else
        echo "AI_API_KEY=your_gemini_api_key_here" > .env
    fi
    echo -e "${YELLOW}[IMPORTANT] Please edit backend/.env and add your Gemini API key!${NC}"
    echo "           Get your free key at: https://aistudio.google.com/apikey"
fi

echo -e "${GREEN}[3/4]${NC} Starting backend server..."
python3 main.py &
BACKEND_PID=$!

cd ..

# Setup Frontend
echo -e "${GREEN}[4/4]${NC} Starting frontend..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "Installing npm dependencies..."
    npm install
fi

echo ""
echo "  ========================================"
echo "    Services Starting..."
echo "  ========================================"
echo ""
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:5173"
echo ""
echo "  Press Ctrl+C to stop all services"
echo ""

# Cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down services..."
    kill $BACKEND_PID 2>/dev/null
    exit 0
}
trap cleanup SIGINT SIGTERM

npm run dev
