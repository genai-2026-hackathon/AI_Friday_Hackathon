#!/bin/bash

# Commission Tracking System - Stop Script
# This script stops all running components

echo "================================"
echo "Stopping Commission Tracking System"
echo "================================"

# Read PIDs from file
if [ -f .pids ]; then
    source .pids
    
    echo ""
    echo "Stopping processes..."
    
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✓ Backend stopped (PID: $BACKEND_PID)"
        fi
    fi
    
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✓ Frontend stopped (PID: $FRONTEND_PID)"
        fi
    fi
    
    if [ ! -z "$AI_AGENT_PID" ]; then
        kill $AI_AGENT_PID 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✓ AI Agent stopped (PID: $AI_AGENT_PID)"
        fi
    fi
    
    rm .pids
    echo ""
    echo "All services stopped successfully!"
else
    echo "No running processes found (.pids file not found)"
    echo ""
    echo "To manually stop processes:"
    echo "  pkill -f 'uvicorn app.main:app'"
    echo "  pkill -f 'streamlit run app.py'"
    echo "  pkill -f 'streamlit run code_quality_checker.py'"
fi

echo "================================"
