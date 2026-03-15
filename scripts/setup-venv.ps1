#!/usr/bin/env pwsh
# Setup script untuk LinkedIn Generator dengan venv (Windows PowerShell)
# Usage: .\scripts\setup-venv.ps1

$ErrorActionPreference = "Stop"

Write-Host "🚀 Setting up LinkedIn Generator dengan Virtual Environment..." -ForegroundColor Cyan

# Colors
$Red = "Red"
$Green = "Green"
$Yellow = "Yellow"

# Check Python version
Write-Host "📋 Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($pythonVersion -match "Python (\d+)\.(\d+)") {
    $major = [int]$matches[1]
    $minor = [int]$matches[2]
    
    if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
        Write-Host "❌ Error: Python 3.10 or higher is required (found $pythonVersion)" -ForegroundColor $Red
        exit 1
    }
} else {
    Write-Host "❌ Error: Python not found" -ForegroundColor $Red
    exit 1
}

Write-Host "✅ Python version check passed" -ForegroundColor $Green

# Check if venv exists
if (Test-Path ".venv") {
    Write-Host "⚠️  Virtual environment already exists at .venv" -ForegroundColor $Yellow
    $response = Read-Host "Do you want to recreate it? (y/N)"
    if ($response -eq 'y' -or $response -eq 'Y') {
        Remove-Item -Recurse -Force .venv
        Write-Host "🗑️  Removed existing virtual environment" -ForegroundColor Yellow
    } else {
        Write-Host "Using existing virtual environment" -ForegroundColor Green
    }
}

# Create virtual environment
if (-not (Test-Path ".venv")) {
    Write-Host "📦 Creating virtual environment..." -ForegroundColor Yellow
    python -m venv .venv
    Write-Host "✅ Virtual environment created at .venv" -ForegroundColor $Green
}

# Activate virtual environment
Write-Host "🔄 Activating virtual environment..." -ForegroundColor Yellow
$venvPath = Join-Path $PSScriptRoot ".." ".venv\Scripts\Activate.ps1"
& $venvPath

# Verify activation
if ($env:VIRTUAL_ENV) {
    Write-Host "✅ Virtual environment activated: $env:VIRTUAL_ENV" -ForegroundColor $Green
} else {
    Write-Host "❌ Failed to activate virtual environment" -ForegroundColor $Red
    exit 1
}

# Upgrade pip
Write-Host "⬆️  Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install dependencies
Write-Host "📥 Installing dependencies..." -ForegroundColor Yellow
if (Test-Path "requirements-dev.txt") {
    pip install -r requirements-dev.txt
} elseif (Test-Path "requirements.txt") {
    pip install -r requirements.txt
} else {
    # Fallback: install from pyproject.toml
    pip install -e ".[dev]"
}

Write-Host "✅ Dependencies installed" -ForegroundColor $Green

# Setup environment file
if (-not (Test-Path ".env")) {
    Write-Host "📝 Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "⚠️  Please edit .env file and add your OPENCODE_API_KEY" -ForegroundColor $Yellow
} else {
    Write-Host "✅ .env file already exists" -ForegroundColor $Green
}

# Create activation script for future use
$activateScript = @"
# Activate script untuk LinkedIn Generator
# Usage: . .\venv-activate.ps1

`$venvPath = Join-Path `$PSScriptRoot ".venv\Scripts\Activate.ps1"
if (Test-Path `$venvPath) {
    & `$venvPath
    Write-Host "✅ Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "❌ Virtual environment not found. Run .\scripts\setup-venv.ps1 first" -ForegroundColor Red
}
"@

$activateScript | Out-File -FilePath "venv-activate.ps1" -Encoding UTF8
Write-Host "📝 Created venv-activate.ps1 untuk easy activation" -ForegroundColor Green

# Run tests
Write-Host "🧪 Running tests..." -ForegroundColor Yellow
python -m pytest tests/unit -v --tb=short

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor $Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env file dan tambahkan OPENCODE_API_KEY Anda" -ForegroundColor White
Write-Host "2. Run '.",,,"scripts\venv-activate.ps1' untuk activate venv" -ForegroundColor White
Write-Host "3. Run 'python -m uvicorn linkedin_generator.main:app --reload' untuk start server" -ForegroundColor White
Write-Host "4. Visit http://localhost:8000/docs untuk API documentation" -ForegroundColor White
Write-Host ""
Write-Host "Commands yang tersedia:" -ForegroundColor Cyan
Write-Host "  python -m pytest tests/         # Run tests" -ForegroundColor White
Write-Host "  python -m black src tests       # Format code" -ForegroundColor White
Write-Host "  python -m flake8 src tests      # Lint code" -ForegroundColor White
Write-Host ""

# Show Python path
Write-Host "Python: $(Get-Command python | Select-Object -ExpandProperty Source)" -ForegroundColor Gray
Write-Host "Pip: $(Get-Command pip | Select-Object -ExpandProperty Source)" -ForegroundColor Gray
