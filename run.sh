#!/bin/bash

echo "🚀 Starting CSV Data Visualization Tool..."

if ! python3 -c "import streamlit, requests" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip3 install -r requirements.txt
fi

echo "▶️ Starting application..."
streamlit run app.py