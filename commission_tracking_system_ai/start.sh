#!/bin/bash

# Commission Tracking System - Startup Script
# This script starts all components of the system

echo "================================"
echo "Commission Tracking System"
echo "Starting all components..."
echo "================================"

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

# Function to check if port is in use
check_port() {
    if lsof -Pi :$1 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "Warning: Port $1 is already in use"
        return 1
    fi
    return 0
}

# Create logs directory
mkdir -p logs

echo ""
echo "Step 1: Installing Backend Dependencies..."
cd backend
pip install -r requirements.txt > ../logs/backend_install.log 2>&1

if [ $? -eq 0 ]; then
    echo "✓ Backend dependencies installed"
else
    echo "✗ Failed to install backend dependencies. Check logs/backend_install.log"
    exit 1
fi

echo ""
echo "Step 2: Installing Frontend Dependencies..."
cd ../frontend
pip install -r requirements.txt > ../logs/frontend_install.log 2>&1

if [ $? -eq 0 ]; then
    echo "✓ Frontend dependencies installed"
else
    echo "✗ Failed to install frontend dependencies. Check logs/frontend_install.log"
    exit 1
fi

echo ""
echo "Step 3: Installing AI Agent Dependencies..."
cd ../ai_agent
pip install -r requirements.txt > ../logs/ai_agent_install.log 2>&1

if [ $? -eq 0 ]; then
    echo "✓ AI Agent dependencies installed"
else
    echo "✗ Failed to install AI agent dependencies. Check logs/ai_agent_install.log"
    exit 1
fi

cd ..

echo ""
echo "Step 4: Starting Backend API..."
check_port 8000
if [ $? -eq 0 ]; then
    cd backend
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > ../logs/backend.log 2>&1 &
    BACKEND_PID=$!
    echo "✓ Backend API started (PID: $BACKEND_PID) on http://localhost:8000"
    echo "  API Docs: http://localhost:8000/docs"
    cd ..
else
    echo "✗ Cannot start backend - port 8000 is in use"
    echo "  Please stop the process using port 8000 and try again"
fi

echo ""
echo "Step 5: Waiting for backend to initialize..."
sleep 5

echo ""
echo "Step 6: Starting Frontend..."
check_port 8501
if [ $? -eq 0 ]; then
    cd frontend
    streamlit run app.py --server.port 8501 > ../logs/frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo "✓ Frontend started (PID: $FRONTEND_PID) on http://localhost:8501"
    cd ..
else
    echo "✗ Cannot start frontend - port 8501 is in use"
fi

echo ""
echo "Step 7: Starting AI Code Quality Checker..."
check_port 8502
if [ $? -eq 0 ]; then
    cd ai_agent
    streamlit run code_quality_checker.py --server.port 8502 > ../logs/ai_agent.log 2>&1 &
    AI_AGENT_PID=$!
    echo "✓ AI Agent started (PID: $AI_AGENT_PID) on http://localhost:8502"
    cd ..
else
    echo "✗ Cannot start AI agent - port 8502 is in use"
fi

echo ""
echo "================================"
echo "System Started Successfully!"
echo "================================"
echo ""
echo "Access the system at:"
echo "  • Frontend: http://localhost:8501"
echo "  • Backend API: http://localhost:8000"
echo "  • API Docs: http://localhost:8000/docs"
echo "  • AI Agent: http://localhost:8502"
echo ""
echo "Default Admin Credentials:"
echo "  Username: admin"
echo "  Password: admin123"
echo ""
echo "Process IDs:"
if [ ! -z "$BACKEND_PID" ]; then
    echo "  Backend: $BACKEND_PID"
fi
if [ ! -z "$FRONTEND_PID" ]; then
    echo "  Frontend: $FRONTEND_PID"
fi
if [ ! -z "$AI_AGENT_PID" ]; then
    echo "  AI Agent: $AI_AGENT_PID"
fi
echo ""
echo "To stop all services run: ./stop.sh"
echo "Logs are available in the logs/ directory"
echo ""
echo "Press Ctrl+C to view logs (processes will continue running)"
echo "================================"

# Save PIDs for stop script
echo "BACKEND_PID=$BACKEND_PID" > .pids
echo "FRONTEND_PID=$FRONTEND_PID" >> .pids
echo "AI_AGENT_PID=$AI_AGENT_PID" >> .pids

# Tail logs
tail -f logs/*.log
