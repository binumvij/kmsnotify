# Start KMS Notifier Server on Windows
# Run this script to start your app and get access URLs

Write-Host "🚀 Starting KMS Notifier Server..." -ForegroundColor Green
Write-Host ""

# Check if Docker is running
try {
    docker ps | Out-Null
} catch {
    Write-Host "❌ Docker is not running!" -ForegroundColor Red
    Write-Host "Please start Docker Desktop and try again." -ForegroundColor Yellow
    exit 1
}

# Get local IP addresses
$wifiIP = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -like "*Wi-Fi*"} | Select-Object -First 1).IPAddress
$ethernetIP = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {$_.InterfaceAlias -like "*Ethernet*"} | Select-Object -First 1).IPAddress

$localIP = if ($wifiIP) { $wifiIP } elseif ($ethernetIP) { $ethernetIP } else { "Unable to detect" }

Write-Host "📍 Your PC's IP Address: $localIP" -ForegroundColor Cyan
Write-Host ""

# Start containers
Write-Host "🐳 Starting Docker containers..." -ForegroundColor Yellow
docker-compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "❌ Failed to start containers!" -ForegroundColor Red
    Write-Host "Check the error messages above." -ForegroundColor Yellow
    exit 1
}

# Wait for services to start
Write-Host ""
Write-Host "⏳ Waiting for services to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 8

# Check container status
Write-Host ""
Write-Host "📊 Container Status:" -ForegroundColor Cyan
docker-compose ps

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Green
Write-Host "✅ KMS Notifier Server is Running!" -ForegroundColor Green
Write-Host "=" * 70 -ForegroundColor Green
Write-Host ""

# Access from this PC
Write-Host "🖥️  Access from THIS PC:" -ForegroundColor Cyan
Write-Host "   Frontend:    http://localhost" -ForegroundColor White
Write-Host "   API Docs:    http://localhost:8000/api/docs" -ForegroundColor White
Write-Host "   Admin Panel: http://localhost:8000/admin/" -ForegroundColor White
Write-Host ""

# Access from other devices
if ($localIP -ne "Unable to detect") {
    Write-Host "📱 Access from OTHER DEVICES on your WiFi:" -ForegroundColor Cyan
    Write-Host "   Frontend:    http://$localIP" -ForegroundColor White
    Write-Host "   API Docs:    http://$localIP:8000/api/docs" -ForegroundColor White
    Write-Host "   Admin Panel: http://$localIP:8000/admin/" -ForegroundColor White
    Write-Host ""
    Write-Host "   💡 Share this URL with others on your WiFi: http://$localIP" -ForegroundColor Yellow
} else {
    Write-Host "⚠️  Could not detect local IP address" -ForegroundColor Yellow
    Write-Host "   Run 'ipconfig' to find your IPv4 address manually" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=" * 70 -ForegroundColor Green
Write-Host ""

# Useful commands
Write-Host "📝 Useful Commands:" -ForegroundColor Cyan
Write-Host "   View logs:       docker-compose logs -f" -ForegroundColor White
Write-Host "   Stop server:     docker-compose down" -ForegroundColor White
Write-Host "   Restart server:  docker-compose restart" -ForegroundColor White
Write-Host "   Check status:    docker-compose ps" -ForegroundColor White
Write-Host ""

# Show recent logs
Write-Host "📋 Recent Logs:" -ForegroundColor Cyan
Write-Host "-" * 70 -ForegroundColor Gray
docker-compose logs --tail=15
Write-Host "-" * 70 -ForegroundColor Gray
Write-Host ""

Write-Host "🎉 Server is ready! Open your browser and visit the URLs above." -ForegroundColor Green
Write-Host ""
