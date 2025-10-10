# PowerShell Installation Script for Voice Classification System
# =============================================================

Write-Host "🚀 Voice Classification System - Windows Installation" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ $pythonVersion detected" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

# Upgrade pip
Write-Host "`n📦 Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip

# Install packages
$packages = @(
    "setuptools",
    "wheel", 
    "numpy",
    "scipy",
    "torch",
    "transformers",
    "speechrecognition",
    "pyaudio",
    "librosa",
    "soundfile",
    "ffmpeg-python",
    "whisperx",
    "tqdm",
    "colorama"
)

$failedPackages = @()

foreach ($package in $packages) {
    Write-Host "`n📦 Installing $package..." -ForegroundColor Yellow
    try {
        python -m pip install $package
        Write-Host "✅ $package installed successfully" -ForegroundColor Green
    } catch {
        Write-Host "❌ Failed to install $package" -ForegroundColor Red
        $failedPackages += $package
    }
}

# Summary
Write-Host "`n" + "=" * 60 -ForegroundColor Green
Write-Host "📊 INSTALLATION SUMMARY" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

if ($failedPackages.Count -gt 0) {
    Write-Host "❌ $($failedPackages.Count) packages failed to install:" -ForegroundColor Red
    foreach ($package in $failedPackages) {
        Write-Host "  - $package" -ForegroundColor Red
    }
    Write-Host "`n🔧 You may need to install these manually:" -ForegroundColor Yellow
    foreach ($package in $failedPackages) {
        Write-Host "   pip install $package" -ForegroundColor Yellow
    }
} else {
    Write-Host "✅ All packages installed successfully!" -ForegroundColor Green
}

Write-Host "`n🎉 Installation complete!" -ForegroundColor Green
Write-Host "Run: python voice_classifier.py" -ForegroundColor Cyan

Read-Host "`nPress Enter to exit"

