#!/bin/bash
# Setup script untuk LinkedIn Generator dengan venv (Linux/Mac)
# Usage: ./scripts/setup-venv.sh

set -e

echo "🚀 Setting up LinkedIn Generator dengan Virtual Environment..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
required_version="3.10"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then 
    echo -e "${RED}❌ Error: Python $required_version or higher is required (found $python_version)${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python version check passed${NC}"

# Check if venv exists
if [ -d ".venv" ]; then
    echo -e "${YELLOW}⚠️  Virtual environment already exists at .venv${NC}"
    read -p "Do you want to recreate it? (y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        rm -rf .venv
        echo -e "${YELLOW}🗑️  Removed existing virtual environment${NC}"
    else
        echo "Using existing virtual environment"
    fi
fi

# Create virtual environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
    echo -e "${GREEN}✅ Virtual environment created at .venv${NC}"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source .venv/bin/activate

# Verify activation
if [ -z "$VIRTUAL_ENV" ]; then
    echo -e "${RED}❌ Failed to activate virtual environment${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Virtual environment activated: $VIRTUAL_ENV${NC}"

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📥 Installing dependencies..."
if [ -f "requirements-dev.txt" ]; then
    pip install -r requirements-dev.txt
elif [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    # Fallback: install from pyproject.toml
    pip install -e ".[dev]"
fi

echo -e "${GREEN}✅ Dependencies installed${NC}"

# Setup environment file
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env file and add your OPENCODE_API_KEY${NC}"
else
    echo -e "${GREEN}✅ .env file already exists${NC}"
fi

# Create activation script for future use
cat > venv-activate.sh << 'EOF'
#!/bin/bash
# Activate script untuk LinkedIn Generator
# Usage: source ./venv-activate.sh

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
    echo -e "\033[0;32m✅ Virtual environment activated\033[0m"
else
    echo -e "\033[0;31m❌ Virtual environment not found. Run ./scripts/setup-venv.sh first\033[0m"
fi
EOF
chmod +x venv-activate.sh
echo -e "${GREEN}📝 Created venv-activate.sh untuk easy activation${NC}"

# Run tests
echo "🧪 Running tests..."
python -m pytest tests/unit -v --tb=short

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Edit .env file dan tambahkan OPENCODE_API_KEY Anda"
echo "2. Run 'source ./venv-activate.sh' untuk activate venv"
echo "3. Run 'python -m uvicorn linkedin_generator.main:app --reload' untuk start server"
echo "4. Visit http://localhost:8000/docs untuk API documentation"
echo ""
echo -e "${YELLOW}Commands yang tersedia:${NC}"
echo "  python -m pytest tests/         # Run tests"
echo "  python -m black src tests       # Format code"
echo "  python -m flake8 src tests      # Lint code"
echo ""

# Show Python path
echo -e "${GRAY}Python: $(which python)${NC}"
echo -e "${GRAY}Pip: $(which pip)${NC}"
