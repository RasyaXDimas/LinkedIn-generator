# Development script - Run both backend and frontend
param(
    [switch]$SkipBackend,
    [switch]$SkipFrontend
)

$ErrorActionPreference = "Stop"

Write-Host "╔══════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║       LinkedIn Generator - Development Mode             ║" -ForegroundColor Cyan
Write-Host "╚══════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$jobs = @()

try {
    # Start Backend
    if (-not $SkipBackend) {
        Write-Host "🚀 Starting Backend Server..." -ForegroundColor Green
        $backendJob = Start-Job -ScriptBlock {
            Set-Location $using:PWD\..
            .\venv\Scripts\Activate.ps1
            uvicorn linkedin_generator.api.main:app --reload --port 8000
        }
        $jobs += $backendJob
        Write-Host "   Backend starting at http://localhost:8000" -ForegroundColor Gray
        Write-Host "   API Docs at http://localhost:8000/docs" -ForegroundColor Gray
        Start-Sleep -Seconds 3
    }

    # Start Frontend
    if (-not $SkipFrontend) {
        Write-Host "🎨 Starting Frontend Server..." -ForegroundColor Green
        $frontendJob = Start-Job -ScriptBlock {
            Set-Location $using:PWD\..\frontend
            npm run dev
        }
        $jobs += $frontendJob
        Write-Host "   Frontend starting at http://localhost:3000" -ForegroundColor Gray
        Start-Sleep -Seconds 3
    }

    Write-Host ""
    Write-Host "✅ Both servers are running!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📍 URLs:" -ForegroundColor Cyan
    if (-not $SkipFrontend) {
        Write-Host "   Frontend: http://localhost:3000" -ForegroundColor White
    }
    if (-not $SkipBackend) {
        Write-Host "   Backend:  http://localhost:8000" -ForegroundColor White
        Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor White
    }
    Write-Host ""
    Write-Host "Press Ctrl+C to stop all servers" -ForegroundColor Yellow
    Write-Host ""

    # Monitor jobs
    while ($true) {
        foreach ($job in $jobs) {
            $output = Receive-Job -Job $job
            if ($output) {
                $output | ForEach-Object { Write-Host $_ }
            }
            
            if ($job.State -eq "Failed") {
                Write-Host "❌ A server crashed! Check errors above." -ForegroundColor Red
                break
            }
        }
        Start-Sleep -Milliseconds 100
    }
}
finally {
    # Cleanup
    Write-Host ""
    Write-Host "🛑 Stopping servers..." -ForegroundColor Yellow
    $jobs | Remove-Job -Force
    Write-Host "✅ Cleanup complete" -ForegroundColor Green
}
