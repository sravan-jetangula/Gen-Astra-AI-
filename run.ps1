# Gen Astra AI - Windows PowerShell Setup and Run Script
# This script helps set up and run the application on Windows

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Gen Astra AI - Setup & Run Script" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python not found. Please install Python 3.9 or higher." -ForegroundColor Red
    Write-Host "Download from: https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check if virtual environment exists
if (Test-Path "venv") {
    Write-Host "Virtual environment found." -ForegroundColor Green
} else {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✓ Virtual environment created." -ForegroundColor Green
}

Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

Write-Host ""

# Install dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host ""
Write-Host "✓ Dependencies installed." -ForegroundColor Green

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Environment Variables Setup" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check for API keys
$groqKey = $env:GROQ_API_KEY
$firebaseCreds = $env:FIREBASE_CREDENTIALS

if (-not $groqKey) {
    Write-Host "⚠ GROQ_API_KEY not found in environment variables" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "To set it for this session, run:" -ForegroundColor Cyan
    Write-Host '$env:GROQ_API_KEY="your_api_key_here"' -ForegroundColor White
    Write-Host ""
    Write-Host "Get your Groq API key from: https://console.groq.com" -ForegroundColor Yellow
    Write-Host ""
    
    $setKey = Read-Host "Do you want to set GROQ_API_KEY now? (y/n)"
    if ($setKey -eq 'y' -or $setKey -eq 'Y') {
        $apiKey = Read-Host "Enter your Groq API key"
        $env:GROQ_API_KEY = $apiKey
        Write-Host "✓ GROQ_API_KEY set for this session" -ForegroundColor Green
    }
} else {
    Write-Host "✓ GROQ_API_KEY found" -ForegroundColor Green
}

Write-Host ""

if (-not $firebaseCreds) {
    Write-Host "⚠ FIREBASE_CREDENTIALS not found in environment variables" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Firebase authentication is optional for local testing." -ForegroundColor Cyan
    Write-Host "You can enable Demo Mode in the app to skip authentication." -ForegroundColor Cyan
    Write-Host ""
    Write-Host "To set Firebase credentials:" -ForegroundColor Yellow
    Write-Host '1. Download firebase-credentials.json from Firebase Console' -ForegroundColor White
    Write-Host '2. Convert to base64:' -ForegroundColor White
    Write-Host '   [Convert]::ToBase64String([IO.File]::ReadAllBytes("firebase-credentials.json"))' -ForegroundColor White
    Write-Host '3. Set environment variable:' -ForegroundColor White
    Write-Host '   $env:FIREBASE_CREDENTIALS="base64_string"' -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "✓ FIREBASE_CREDENTIALS found" -ForegroundColor Green
}

Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "   Starting Application" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Starting Gen Astra AI..." -ForegroundColor Yellow
Write-Host ""
Write-Host "The app will open in your default browser." -ForegroundColor Cyan
Write-Host "URL: http://localhost:8501" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the application." -ForegroundColor Yellow
Write-Host ""

# Run the app
streamlit run app.py

# Deactivate virtual environment on exit
deactivate
