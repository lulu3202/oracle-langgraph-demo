#!/bin/bash
# Quick Start Script for Oracle LangGraph Demo

set -e

echo "🚀 Oracle LangGraph Demo - Quick Start"
echo "======================================="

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
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Please edit .env and add your API keys:"
    echo "   - OPENAI_API_KEY"
    echo "   - LANGSMITH_API_KEY"
    echo ""
    read -p "Press enter after you've updated .env..."
fi

# Check if Oracle container is running
echo "🗄️  Checking Oracle Database..."
if ! docker ps | grep -q oracle26ai; then
    echo "Oracle container not running. Starting it..."
    if docker ps -a | grep -q oracle26ai; then
        docker start oracle26ai
    else
        echo "Oracle container not found. Please run:"
        echo "docker run -d --name oracle26ai -p 1521:1521 -e ORACLE_PWD=trial123 container-registry.oracle.com/database/free:latest"
        exit 1
    fi
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run the demo:"
echo "  python src/main.py"
echo ""
echo "To run tests:"
echo "  pytest tests/ -v"
echo ""
echo "View traces at: https://smith.langchain.com"
