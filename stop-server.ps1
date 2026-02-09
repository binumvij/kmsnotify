# Stop KMS Notifier Server
# Run this script to stop all containers

Write-Host "🛑 Stopping KMS Notifier Server..." -ForegroundColor Yellow
Write-Host ""

# Stop containers
docker-compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ Server stopped successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "To start again, run: .\start-server.ps1" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "❌ Error stopping server!" -ForegroundColor Red
    Write-Host "Check the error messages above." -ForegroundColor Yellow
}

Write-Host ""
