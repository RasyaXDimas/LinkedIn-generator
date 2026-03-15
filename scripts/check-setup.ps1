#!/usr/bin/env pwsh
# Script untuk diagnose setup issues (Windows)

$ErrorActionPreference = "Continue"

Write-Host "🔍 Checking LinkedIn Generator Setup..." -ForegroundColor Cyan
Write-Host ""

$issues = @()
$warnings = @()

# 1. Check Python
Write-Host "1. Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "   ✅ Python found: $pythonVersion" -ForegroundColor Green
    
    if ($pythonVersion -match "Python (\d+)\.(\d+)") {
        $major = [int]$matches[1]
        $minor = [int]$matches[2]
        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
            $warnings += "Python version $major.$minor detected. Python 3.10+ recommended."
        }
    }
} catch {
    $issues += "Python not found in PATH"
    Write-Host "   ❌ Python not found" -ForegroundColor Red
}

# 2. Check if in project directory
Write-Host ""
Write-Host "2. Checking project directory..." -ForegroundColor Yellow
$expectedFiles = @("pyproject.toml", "src", "tests", "README.md")
$missingFiles = @()
foreach ($file in $expectedFiles) {
    if (-not (Test-Path $file)) {
        $missingFiles += $file
    }
}

if ($missingFiles.Count -eq 0) {
    Write-Host "   ✅ Project directory structure OK" -ForegroundColor Green
} else {
    $issues += "Missing files in current directory: $($missingFiles -join ', ')"
    Write-Host "   ❌ Missing files: $($missingFiles -join ', ')" -ForegroundColor Red
}

# 3. Check virtual environment
Write-Host ""
Write-Host "3. Checking virtual environment..." -ForegroundColor Yellow
if ($env:VIRTUAL_ENV) {
    Write-Host "   ✅ Virtual environment active: $env:VIRTUAL_ENV" -ForegroundColor Green
} else {
    if (Test-Path ".venv") {
        $warnings += "Virtual environment exists but not activated. Run: .\venv-activate.ps1"
        Write-Host "   ⚠️  Virtual environment exists but NOT activated" -ForegroundColor Yellow
    } else {
        $issues += "Virtual environment not found. Run: .\scripts\setup-venv.ps1"
        Write-Host "   ❌ Virtual environment not found" -ForegroundColor Red
    }
}

# 4. Check package installation
Write-Host ""
Write-Host "4. Checking package installation..." -ForegroundColor Yellow
try {
    $pkgInfo = pip show linkedin-generator 2>&1
    if ($pkgInfo -match "Name: linkedin-generator") {
        Write-Host "   ✅ Package 'linkedin-generator' installed" -ForegroundColor Green
        if ($pkgInfo -match "Editable project location: (.+)") {
            $editablePath = $matches[1].Trim()
            $currentPath = (Get-Location).Path
            if ($editablePath -eq $currentPath) {
                Write-Host "   ✅ Editable install OK (points to current directory)" -ForegroundColor Green
            } else {
                $warnings += "Editable install points to different directory: $editablePath"
                Write-Host "   ⚠️  Editable install points to: $editablePath" -ForegroundColor Yellow
            }
        }
    } else {
        $issues += "Package 'linkedin-generator' not installed. Run: pip install -e ."
        Write-Host "   ❌ Package not installed" -ForegroundColor Red
    }
} catch {
    $issues += "Failed to check package installation"
    Write-Host "   ❌ Failed to check package" -ForegroundColor Red
}

# 5. Check imports
Write-Host ""
Write-Host "5. Checking imports..." -ForegroundColor Yellow
try {
    python -c "from linkedin_generator.config import Settings; print('OK')" 2>&1 | Out-Null
    Write-Host "   ✅ All imports working" -ForegroundColor Green
} catch {
    $issues += "Import test failed. Package may not be properly installed."
    Write-Host "   ❌ Import test failed" -ForegroundColor Red
}

# 6. Check environment variables
Write-Host ""
Write-Host "6. Checking environment variables..." -ForegroundColor Yellow
if ($env:OPENCODE_API_KEY) {
    $maskedKey = $env:OPENCODE_API_KEY.Substring(0, [Math]::Min(4, $env:OPENCODE_API_KEY.Length)) + "****"
    Write-Host "   ✅ OPENCODE_API_KEY set: $maskedKey" -ForegroundColor Green
} else {
    $warnings += "OPENCODE_API_KEY not set. Copy .env.example to .env and add your API key."
    Write-Host "   ⚠️  OPENCODE_API_KEY not set" -ForegroundColor Yellow
}

# 7. Check .env file
Write-Host ""
Write-Host "7. Checking .env file..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "   ✅ .env file exists" -ForegroundColor Green
} else {
    $warnings += ".env file not found. Run: copy .env.example .env"
    Write-Host "   ⚠️  .env file not found" -ForegroundColor Yellow
}

# Summary
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "SUMMARY" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

if ($issues.Count -eq 0 -and $warnings.Count -eq 0) {
    Write-Host "✅ All checks passed! Setup is correct." -ForegroundColor Green
    Write-Host ""
    Write-Host "You can now run tests:" -ForegroundColor Cyan
    Write-Host "  python -m pytest tests/ -v" -ForegroundColor White
} else {
    if ($issues.Count -gt 0) {
        Write-Host ""
        Write-Host "❌ ERRORS (Must fix):" -ForegroundColor Red
        foreach ($issue in $issues) {
            Write-Host "   • $issue" -ForegroundColor Red
        }
    }
    
    if ($warnings.Count -gt 0) {
        Write-Host ""
        Write-Host "⚠️  WARNINGS (Recommended to fix):" -ForegroundColor Yellow
        foreach ($warning in $warnings) {
            Write-Host "   • $warning" -ForegroundColor Yellow
        }
    }
    
    Write-Host ""
    Write-Host "Quick fixes:" -ForegroundColor Cyan
    if (-not $env:VIRTUAL_ENV -and (Test-Path ".venv")) {
        Write-Host "  1. Activate venv: .\venv-activate.ps1" -ForegroundColor White
    } elseif (-not (Test-Path ".venv")) {
        Write-Host "  1. Setup venv: .\scripts\setup-venv.ps1" -ForegroundColor White
    }
    
    $pkgCheck = pip show linkedin-generator 2>&1
    if ($pkgCheck -notmatch "Name: linkedin-generator") {
        Write-Host "  2. Install package: pip install -e ." -ForegroundColor White
    }
    
    if (-not (Test-Path ".env")) {
        Write-Host "  3. Create .env: copy .env.example .env" -ForegroundColor White
    }
}

Write-Host ""
