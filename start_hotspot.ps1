# Airport Alerts Hotspot System
# Run as Administrator

Write-Host "🚀 Starting Airport Alerts System..." -ForegroundColor Green

# Start hosted network
Write-Host "📡 Starting Wi-Fi hotspot..." -ForegroundColor Yellow
netsh wlan set hostednetwork mode=allow ssid=AirportAlerts key=12345678
netsh wlan start hostednetwork

# Wait for hotspot to initialize
Start-Sleep -Seconds 3

# Start Python web server
Write-Host "🌐 Starting local web server..." -ForegroundColor Yellow
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "-m http.server 80" -WorkingDirectory "C:\Users\georg\OneDrive\Desktop\CHRIST\PROJECTS\PA_FILTERING SYSTEM\HACKQUEST_PA_SYSTEM\notification_system"

# Start AI voice classifier
Write-Host "🎤 Starting AI voice classifier..." -ForegroundColor Yellow
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "voice_classifier_fallback.py" -WorkingDirectory "C:\Users\georg\OneDrive\Desktop\CHRIST\PROJECTS\PA_FILTERING SYSTEM\HACKQUEST_PA_SYSTEM"

# Start notification broadcaster
Write-Host "📢 Starting notification broadcaster..." -ForegroundColor Yellow
Start-Process -NoNewWindow -FilePath "python" -ArgumentList "notification_broadcaster.py" -WorkingDirectory "C:\Users\georg\OneDrive\Desktop\CHRIST\PROJECTS\PA_FILTERING SYSTEM\HACKQUEST_PA_SYSTEM\notification_system"

Write-Host "✅ Airport Alerts System running!" -ForegroundColor Green
Write-Host "📱 Connect to WiFi: AirportAlerts (Password: 12345678)" -ForegroundColor Cyan
Write-Host "🌐 Access portal: http://192.168.137.1" -ForegroundColor Cyan
Write-Host "🎤 Speak announcements to trigger alerts..." -ForegroundColor Cyan

# Keep script running
Write-Host "Press Ctrl+C to stop the system..." -ForegroundColor Red
try {
    while ($true) {
        Start-Sleep -Seconds 1
    }
} catch {
    Write-Host "Stopping Airport Alerts System..." -ForegroundColor Yellow
    netsh wlan stop hostednetwork
    Write-Host "✅ System stopped." -ForegroundColor Green
}
