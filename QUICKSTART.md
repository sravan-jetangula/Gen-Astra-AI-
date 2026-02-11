# 🚀 Gen Astra AI - Quick Start Guide

## What is Gen Astra AI?

Gen Astra AI is a production-ready, enterprise-grade AI-powered code review platform that helps developers:
- ✅ Understand code intent and complexity
- 🔍 Detect syntax, logical, and runtime errors
- ⚡ Optimize code with AI suggestions
- 🤖 Chat with AI about code
- ▶️ Execute code securely
- 📄 Generate professional PDF reports

## 📦 What You Need

1. **Python 3.9 or higher** - [Download here](https://www.python.org/downloads/)
2. **Groq API Key** - [Get free key](https://console.groq.com)
3. **Firebase Project** (optional, for auth) - [Create project](https://console.firebase.google.com)

## ⚡ Quick Start (3 Minutes)

### Option 1: Automated Setup (Recommended)

**Windows:**
```powershell
.\run.ps1
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

The script will:
- ✓ Check Python installation
- ✓ Create virtual environment
- ✓ Install dependencies
- ✓ Guide you through API key setup
- ✓ Start the application

### Option 2: Manual Setup

1. **Install dependencies**
```bash
pip install -r requirements.txt
```

2. **Set API key**
```bash
# Windows PowerShell
$env:GROQ_API_KEY="your_groq_api_key"

# Linux/Mac
export GROQ_API_KEY="your_groq_api_key"
```

3. **Run the app**
```bash
streamlit run app.py
```

4. **Open browser**
Navigate to http://localhost:8501

## 🔑 Getting API Keys

### Groq API Key (Required)

1. Go to https://console.groq.com
2. Sign up / Log in
3. Click "API Keys" in sidebar
4. Click "Create API Key"
5. Copy the key (starts with `gsk_`)

### Firebase (Optional - for Phone Auth)

1. Go to https://console.firebase.google.com
2. Create new project
3. Enable Phone Authentication
4. Download service account JSON
5. Convert to base64:
   ```bash
   # Linux/Mac
   base64 -w 0 firebase-credentials.json
   
   # Windows PowerShell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("firebase-credentials.json"))
   ```

**Note:** For local testing, you can use "Demo Mode" without Firebase!

## 📱 First Time Usage

1. **Landing Page**
   - Click "Get Started" button

2. **Authentication**
   - If Firebase configured: Enter phone + OTP
   - If not: Click "Continue in Demo Mode"

3. **Upload Code**
   - Click "Upload Code File" or paste directly
   - Supported: .py, .java, .c, .cpp, .js

4. **Analyze**
   - Click "Analyze Code"
   - View results in tabs

5. **Features**
   - 🔍 **Analyze**: Get AI insights
   - ▶️ **Run**: Execute code
   - 🤖 **Chat**: Ask questions
   - 📄 **PDF**: Download report
   - 📚 **History**: View past reviews

## 🎯 Example Workflow

```python
# 1. Upload this code or paste it in editor:

def calculate_factorial(n):
    if n = 1:  # Syntax error: should be ==
        return 1
    result = 1
    for i in range(2, n):  # Logical error: should be range(2, n+1)
        result *= i
    return result / 0  # Runtime error: division by zero

print(calculate_factorial(5))

# 2. Click "Analyze Code"
# - AI will detect all 3 error types
# - Get line numbers and fixes
# - Receive optimized version

# 3. Click "Run Code"
# - See execution errors

# 4. Use AI Chatbot
# - Ask: "Explain the errors"
# - Get detailed explanations

# 5. Download PDF
# - Professional review report
```

## 🌐 Deploy to Web (Optional)

See `DEPLOYMENT.md` for full guide to deploy on Streamlit Cloud for free!

Quick version:
1. Push code to GitHub
2. Go to https://share.streamlit.io
3. Connect repository
4. Add secrets (API keys)
5. Deploy!

## 🛠️ Troubleshooting

### "Module not found" error
```bash
pip install -r requirements.txt
```

### "API key not found" error
Make sure you've set the environment variable:
```bash
echo $env:GROQ_API_KEY  # Windows
echo $GROQ_API_KEY      # Linux/Mac
```

### App won't start
Check Python version (must be 3.9+):
```bash
python --version
```

### Port already in use
```bash
streamlit run app.py --server.port 8502
```

## 📚 Learn More

- **Full Documentation**: See README.md
- **Architecture**: See ARCHITECTURE.md
- **UI/UX Guide**: See UI_UX_DESIGN.md
- **Deployment**: See DEPLOYMENT.md
- **Sample Tests**: See SAMPLE_TESTS.md

## 🎓 Tips for Best Results

1. **Clear Code**: Format code properly before analysis
2. **Complete Files**: Upload full files, not fragments
3. **Context**: Use chatbot for specific questions
4. **History**: Review past analyses from sidebar
5. **PDF Reports**: Download for documentation

## 🔒 Security Notes

- All code execution is sandboxed
- API keys stored as environment variables
- No data sent to third parties (except AI API)
- Phone auth uses Firebase (industry standard)
- Session data cleared on logout

## 🚀 What's Next?

After setup:
1. ✅ Test with sample code from SAMPLE_TESTS.md
2. ✅ Explore all features (analyze, run, chat, PDF)
3. ✅ Save to history and reload
4. ✅ Deploy to web (optional)
5. ✅ Share with team!

## 📞 Need Help?

- Check README.md for detailed docs
- Review TROUBLESHOOTING section
- Check code comments for details

---

**You're ready to go! 🎉**

Start analyzing code with AI-powered insights!
