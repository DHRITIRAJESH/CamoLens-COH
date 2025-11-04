# Start Flask Frontend Server
# Make sure FastAPI is running first (run start-api.ps1 in another terminal)

Write-Host "🎯 Starting CamoLens Flask Frontend..." -ForegroundColor Green
Write-Host ""

# Check if FastAPI is running
Write-Host "Checking if FastAPI backend is running..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -Method GET -TimeoutSec 2 -ErrorAction Stop
    Write-Host "✅ FastAPI backend is running!" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Warning: FastAPI backend not detected at http://localhost:8000" -ForegroundColor Yellow
    Write-Host "   Flask will run with fallback detection mode" -ForegroundColor Yellow
    Write-Host "   To enable full detection, start FastAPI first using: .\start-api.ps1" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Starting Flask on http://localhost:5000" -ForegroundColor Cyan
Write-Host ""

C:/Python313/python.exe app.py
