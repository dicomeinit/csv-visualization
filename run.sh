#!/bin/bash

echo "🚀 Starting CSV Data Visualization Tool..."

if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔧 Activating virtual environment..."
source venv/bin/activate

if ! python -c "import streamlit, requests" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
fi

echo "▶️ Starting application..."
streamlit run app.py