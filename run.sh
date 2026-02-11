#!/bin/bash

# Gen Astra AI - Linux/Mac Setup and Run Script

echo "================================================"
echo "   Gen Astra AI - Setup & Run Script"
echo "================================================"
echo ""

# Check Python installation
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✓ Python found: $PYTHON_VERSION"
else
    echo "✗ Python not found. Please install Python 3.9 or higher."
    exit 1
fi

echo ""

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Virtual environment found."
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created."
fi

echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✓ Dependencies installed."

echo ""
echo "================================================"
echo "   Environment Variables Setup"
echo "================================================"
echo ""

# Check for API keys
if [ -z "$GROQ_API_KEY" ]; then
    echo "⚠ GROQ_API_KEY not found in environment variables"
    echo ""
    echo "To set it for this session, run:"
    echo 'export GROQ_API_KEY="your_api_key_here"'
    echo ""
    echo "Get your Groq API key from: https://console.groq.com"
    echo ""
    read -p "Do you want to set GROQ_API_KEY now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "Enter your Groq API key: " api_key
        export GROQ_API_KEY="$api_key"
        echo "✓ GROQ_API_KEY set for this session"
    fi
else
    echo "✓ GROQ_API_KEY found"
fi

echo ""

if [ -z "$FIREBASE_CREDENTIALS" ]; then
    echo "⚠ FIREBASE_CREDENTIALS not found in environment variables"
    echo ""
    echo "Firebase authentication is optional for local testing."
    echo "You can enable Demo Mode in the app to skip authentication."
    echo ""
    echo "To set Firebase credentials:"
    echo "1. Download firebase-credentials.json from Firebase Console"
    echo "2. Convert to base64:"
    echo '   base64 -w 0 firebase-credentials.json'
    echo "3. Set environment variable:"
    echo '   export FIREBASE_CREDENTIALS="base64_string"'
    echo ""
else
    echo "✓ FIREBASE_CREDENTIALS found"
fi

echo ""
echo "================================================"
echo "   Starting Application"
echo "================================================"
echo ""
echo "Starting Gen Astra AI..."
echo ""
echo "The app will open in your default browser."
echo "URL: http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application."
echo ""

# Run the app
streamlit run app.py

# Deactivate virtual environment on exit
deactivate
