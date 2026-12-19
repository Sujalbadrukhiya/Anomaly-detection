#!/bin/bash
# 🚀 Run AI Cybersecurity Dashboard and Data Stream Simulator

# Navigate to project folder
cd "$(dirname "$0")"

# Activate virtual environment
source venv/bin/activate

# Start dashboard in background
echo "🧠 Starting Streamlit Dashboard..."
streamlit run security_dashboard.py &

# Start data simulator
echo "🌍 Starting Live Data Stream..."
python data_stream_simulator.py
