#!/bin/bash

# Admin AI Chatbot - Startup Script

echo "========================================"
echo "Admin AI Chatbot for Commission System"
echo "========================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

echo "✓ Python 3 found"
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "Error: app.py not found"
    echo "Please run this script from the admin_ai_chatbot directory"
    exit 1
fi

echo "Step 1: Installing dependencies..."
pip install -r requirements.txt > install.log 2>&1

if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed successfully"
else
    echo "✗ Failed to install dependencies"
    echo "Check install.log for details"
    exit 1
fi

echo ""
echo "Step 2: Checking database connection..."

# Try to find database
DB_FOUND=false
POSSIBLE_PATHS=(
    "../backend/commission_tracking.db"
    "../../backend/commission_tracking.db"
    "../commission_tracking.db"
    "./commission_tracking.db"
)

for path in "${POSSIBLE_PATHS[@]}"; do
    if [ -f "$path" ]; then
        echo "✓ Database found at: $path"
        DB_FOUND=true
        break
    fi
done

if [ "$DB_FOUND" = false ]; then
    echo "⚠ Warning: Database not found in common locations"
    echo "The chatbot will attempt to connect when started"
    echo ""
    echo "If database is in a different location, set DATABASE_URL:"
    echo "export DATABASE_URL='sqlite:///path/to/commission_tracking.db'"
fi

echo ""
echo "Step 3: Starting Admin AI Chatbot..."
echo ""
echo "The chatbot will start on: http://localhost:8503"
echo ""
echo "Press Ctrl+C to stop the chatbot"
echo "========================================"
echo ""

# Start Streamlit
streamlit run app.py --server.port 8503 --server.address 0.0.0.0

echo ""
echo "Chatbot stopped."
echo "========================================"
