#!/bin/bash
# Setup script untuk LinkedIn Generator
# Usage: ./scripts/setup.sh

set -e

echo "🚀 Setting up LinkedIn Generator..."

# Colors untuk output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo -e "${RED}❌ Error: Python $required_version or higher is required (found $python_version)${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python version check passed${NC}"

# Check Poetry installation
echo "📦 Checking Poetry installation..."
if ! command -v poetry &> /dev/null; then
    echo -e "${YELLOW}⚠️  Poetry not found. Installing...${NC}"
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
fi

echo -e "${GREEN}✅ Poetry is installed${NC}"

# Install dependencies
echo "📥 Installing dependencies..."
poetry install

echo -e "${GREEN}✅ Dependencies installed${NC}"

# Setup environment file
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env file and add your OPENCODE_API_KEY${NC}"
else
    echo -e "${GREEN}✅ .env file already exists${NC}"
fi

# Install pre-commit hooks
echo "🔧 Installing pre-commit hooks..."
poetry run pre-commit install

echo -e "${GREEN}✅ Pre-commit hooks installed${NC}"

# Run tests
echo "🧪 Running tests..."
poetry run pytest -v --tb=short

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your OPENCODE_API_KEY"
echo "2. Run 'make run' to start the development server"
echo "3. Visit http://localhost:8000/docs for API documentation"
echo ""
echo "For more information, see README.md"
