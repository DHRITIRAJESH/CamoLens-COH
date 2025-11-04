# Start FastAPI Backend Server
# Run this first before starting Flask

Write-Host "🚀 Starting CamoLens FastAPI Backend..." -ForegroundColor Green
Write-Host ""

# Check if models directory exists
if (-Not (Test-Path "models")) {
    Write-Host "⚠️  Warning: 'models' directory not found" -ForegroundColor Yellow
    Write-Host "   Please create it and add your trained models:" -ForegroundColor Yellow
    Write-Host "   - models/unet_camouflage.pth" -ForegroundColor Yellow
    Write-Host "   - models/yolo_camouflage.pt" -ForegroundColor Yellow
    Write-Host ""
}

# Start FastAPI
Write-Host "Starting FastAPI on http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Documentation will be available at http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""

C:/Python313/python.exe -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
