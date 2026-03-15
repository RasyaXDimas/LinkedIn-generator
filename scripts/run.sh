#!/bin/bash
# Development runner script

set -e

echo "🚀 Starting LinkedIn Generator..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Warning: .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo "📝 Please edit .env and add your OPENCODE_API_KEY"
    exit 1
fi

# Check poetry installation
if ! command -v poetry &> /dev/null; then
    echo "❌ Poetry not found. Installing..."
    pip install poetry
fi

# Install dependencies
echo "📦 Installing dependencies..."
poetry install

# Run tests
echo "🧪 Running tests..."
poetry run pytest -v

# Start server
echo "🌐 Starting development server..."
poetry run uvicorn linkedin_generator.main:app --reload --host 0.0.0.0 --port 8000
