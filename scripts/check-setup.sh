#!/bin/bash
# Script untuk diagnose setup issues (Linux/Mac)

set -e

echo -e "\033[0;36m🔍 Checking LinkedIn Generator Setup...\033[0m"
echo ""

issues=()
warnings=()

# 1. Check Python
echo -e "\033[1;33m1. Checking Python...\033[0m"
if command -v python3 &> /dev/null; then
    pythonVersion=$(python3 --version)
    echo -e "\033[0;32m   ✅ Python found: $pythonVersion\033[0m"
elif command -v python &> /dev/null; then
    pythonVersion=$(python --version)
    echo -e "\033[0;32m   ✅ Python found: $pythonVersion\033[0m"
else
    issues+=("Python not found in PATH")
    echo -e "\033[0;31m   ❌ Python not found\033[0m"
fi

# 2. Check if in project directory
echo ""
echo -e "\033[1;33m2. Checking project directory...\033[0m"
expectedFiles=("pyproject.toml" "src" "tests" "README.md")
missingFiles=()
for file in "${expectedFiles[@]}"; do
    if [ ! -e "$file" ]; then
        missingFiles+=("$file")
    fi
done

if [ ${#missingFiles[@]} -eq 0 ]; then
    echo -e "\033[0;32m   ✅ Project directory structure OK\033[0m"
else
    issues+=("Missing files in current directory: ${missingFiles[*]}")
    echo -e "\033[0;31m   ❌ Missing files: ${missingFiles[*]}\033[0m"
fi

# 3. Check virtual environment
echo ""
echo -e "\033[1;33m3. Checking virtual environment...\033[0m"
if [ -n "$VIRTUAL_ENV" ]; then
    echo -e "\033[0;32m   ✅ Virtual environment active: $VIRTUAL_ENV\033[0m"
else
    if [ -d ".venv" ]; then
        warnings+=("Virtual environment exists but not activated. Run: source venv-activate.sh")
        echo -e "\033[1;33m   ⚠️  Virtual environment exists but NOT activated\033[0m"
    else
        issues+=("Virtual environment not found. Run: bash scripts/setup-venv.sh")
        echo -e "\033[0;31m   ❌ Virtual environment not found\033[0m"
    fi
fi

# 4. Check package installation
echo ""
echo -e "\033[1;33m4. Checking package installation...\033[0m"
if pip show linkedin-generator &> /dev/null; then
    echo -e "\033[0;32m   ✅ Package 'linkedin-generator' installed\033[0m"
    editablePath=$(pip show linkedin-generator | grep "Editable project location" | cut -d: -f2 | tr -d ' ')
    currentPath=$(pwd)
    if [ "$editablePath" == "$currentPath" ]; then
        echo -e "\033[0;32m   ✅ Editable install OK (points to current directory)\033[0m"
    else
        warnings+=("Editable install points to different directory: $editablePath")
        echo -e "\033[1;33m   ⚠️  Editable install points to: $editablePath\033[0m"
    fi
else
    issues+=("Package 'linkedin-generator' not installed. Run: pip install -e .")
    echo -e "\033[0;31m   ❌ Package not installed\033[0m"
fi

# 5. Check imports
echo ""
echo -e "\033[1;33m5. Checking imports...\033[0m"
if python3 -c "from linkedin_generator.config import Settings" 2>/dev/null || python -c "from linkedin_generator.config import Settings" 2>/dev/null; then
    echo -e "\033[0;32m   ✅ All imports working\033[0m"
else
    issues+=("Import test failed. Package may not be properly installed.")
    echo -e "\033[0;31m   ❌ Import test failed\033[0m"
fi

# 6. Check environment variables
echo ""
echo -e "\033[1;33m6. Checking environment variables...\033[0m"
if [ -n "$OPENCODE_API_KEY" ]; then
    maskedKey="${OPENCODE_API_KEY:0:4}****"
    echo -e "\033[0;32m   ✅ OPENCODE_API_KEY set: $maskedKey\033[0m"
else
    warnings+=("OPENCODE_API_KEY not set. Copy .env.example to .env and add your API key.")
    echo -e "\033[1;33m   ⚠️  OPENCODE_API_KEY not set\033[0m"
fi

# 7. Check .env file
echo ""
echo -e "\033[1;33m7. Checking .env file...\033[0m"
if [ -f ".env" ]; then
    echo -e "\033[0;32m   ✅ .env file exists\033[0m"
else
    warnings+=(".env file not found. Run: cp .env.example .env")
    echo -e "\033[1;33m   ⚠️  .env file not found\033[0m"
fi

# Summary
echo ""
echo -e "\033[0;36m========================================"
echo "SUMMARY"
echo "========================================\033[0m"

if [ ${#issues[@]} -eq 0 ] && [ ${#warnings[@]} -eq 0 ]; then
    echo -e "\033[0;32m✅ All checks passed! Setup is correct.\033[0m"
    echo ""
    echo -e "\033[0;36mYou can now run tests:\033[0m"
    echo "  python -m pytest tests/ -v"
else
    if [ ${#issues[@]} -gt 0 ]; then
        echo ""
        echo -e "\033[0;31m❌ ERRORS (Must fix):\033[0m"
        for issue in "${issues[@]}"; do
            echo -e "\033[0;31m   • $issue\033[0m"
        done
    fi
    
    if [ ${#warnings[@]} -gt 0 ]; then
        echo ""
        echo -e "\033[1;33m⚠️  WARNINGS (Recommended to fix):\033[0m"
        for warning in "${warnings[@]}"; do
            echo -e "\033[1;33m   • $warning\033[0m"
        done
    fi
    
    echo ""
    echo -e "\033[0;36mQuick fixes:\033[0m"
    if [ -z "$VIRTUAL_ENV" ] && [ -d ".venv" ]; then
        echo "  1. Activate venv: source venv-activate.sh"
    elif [ ! -d ".venv" ]; then
        echo "  1. Setup venv: bash scripts/setup-venv.sh"
    fi
    
    if ! pip show linkedin-generator &> /dev/null; then
        echo "  2. Install package: pip install -e ."
    fi
    
    if [ ! -f ".env" ]; then
        echo "  3. Create .env: cp .env.example .env"
    fi
fi

echo ""
