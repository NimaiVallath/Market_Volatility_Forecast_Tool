#!/bin/bash

# Market Volatility Forecast Tool - Startup Script

echo "🚀 Starting Market Volatility Forecast Tool..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

# Start the Flask server
echo ""
echo "✅ Starting Flask server..."
echo "🌐 Open your browser to: http://localhost:5000"
echo ""
python app.py

