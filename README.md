# Gen Astra AI 🚀

**Production-Ready AI-Powered Code Review SaaS Platform**

Gen Astra AI is an enterprise-grade Generative AI platform that helps developers understand, optimize, and execute code through advanced AI analysis.

## 🌟 Features

- **📝 Code Analysis**: AI-powered intent detection and complexity analysis
- **🔍 Error Detection**: Categorized error detection (Syntax, Logical, Runtime)
- **⚡ Code Optimization**: Automated code optimization with best practices
- **🤖 AI Chatbot**: Context-aware code assistance
- **▶️ Secure Execution**: Sandboxed code execution engine
- **📄 PDF Reports**: Professional code review reports
- **📚 History Tracking**: Persistent review history
- **🔐 Authentication**: Firebase Phone + OTP authentication

## 🛠️ Tech Stack

- **Frontend**: Streamlit with custom CSS
- **AI Engine**: Groq API (LLaMA 3.3 70B)
- **Authentication**: Firebase Phone Auth
- **Execution**: Sandboxed subprocess execution
- **PDF Generation**: ReportLab
- **Database**: SQLite
- **Deployment**: Streamlit Cloud

## 📋 Supported Languages

- 🐍 Python
- ☕ Java
- ⚙️ C/C++
- 🟨 JavaScript

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
```bash
cd gen_astra_ai
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**

Create a `.streamlit/secrets.toml` file:
```toml
GROQ_API_KEY = "your_groq_api_key_here"
FIREBASE_CREDENTIALS = "your_base64_encoded_firebase_credentials"
```

Or set environment variables:
```bash
# Windows PowerShell
$env:GROQ_API_KEY="your_groq_api_key"
$env:FIREBASE_CREDENTIALS="your_base64_credentials"

# Linux/Mac
export GROQ_API_KEY="your_groq_api_key"
export FIREBASE_CREDENTIALS="your_base64_credentials"
```

4. **Run the application**
```bash
streamlit run app.py
```

5. **Access the app**
Open your browser to `http://localhost:8501`

## 🔑 API Keys Setup

### Groq API Key

1. Go to https://console.groq.com
2. Sign up / Log in
3. Navigate to API Keys
4. Create a new API key
5. Copy and save the key

### Firebase Setup

1. Go to https://console.firebase.google.com
2. Create a new project
3. Enable Phone Authentication:
   - Go to Authentication > Sign-in method
   - Enable Phone provider
4. Get service account credentials:
   - Go to Project Settings > Service Accounts
   - Click "Generate new private key"
   - Download the JSON file
5. Convert to base64:
   ```bash
   # Linux/Mac
   base64 -w 0 firebase-credentials.json
   
   # Windows PowerShell
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("firebase-credentials.json"))
   ```
6. Use the base64 string as `FIREBASE_CREDENTIALS` environment variable

## 📦 Project Structure

```
gen_astra_ai/
├── app.py                      # Main application entry point
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── ARCHITECTURE.md             # System architecture documentation
├── UI_UX_DESIGN.md            # UI/UX design specifications
│
├── auth/                       # Authentication module
│   ├── __init__.py
│   └── firebase_auth.py       # Firebase phone auth
│
├── services/                   # Core services
│   ├── __init__.py
│   ├── groq_service.py        # AI analysis service
│   ├── executor.py            # Code execution engine
│   ├── pdf_generator.py       # PDF report generator
│   └── history.py             # History management
│
├── pages/                      # UI pages
│   ├── __init__.py
│   ├── landing.py             # Landing page
│   └── dashboard.py           # Main dashboard
│
├── utils/                      # Utilities
│   ├── __init__.py
│   ├── session.py             # Session management
│   └── language_detector.py   # Language detection
│
└── static/                     # Static assets
    └── css/
        └── styles.css          # Custom CSS styles
```

## 🌐 Deployment to Streamlit Cloud

### Prerequisites
- GitHub account
- Streamlit Cloud account (free at https://streamlit.io/cloud)

### Steps

1. **Push code to GitHub**
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/gen-astra-ai.git
git push -u origin main
```

2. **Deploy on Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Click "New app"
   - Select your repository
   - Set main file path: `app.py`
   - Click "Advanced settings"

3. **Configure secrets** (in Advanced settings)
```toml
GROQ_API_KEY = "your_groq_api_key"
FIREBASE_CREDENTIALS = "your_base64_firebase_credentials"
```

4. **Deploy**
   - Click "Deploy!"
   - Wait for deployment to complete
   - Your app will be live at `https://yourapp.streamlit.app`

## 🔒 Security Features

- Sandboxed code execution with timeout limits
- Firebase Phone Authentication (production-grade)
- Environment variable storage for API keys
- No hardcoded credentials
- Input validation and sanitization
- Secure subprocess execution
- Session token management

## 🎯 Usage Guide

### 1. Authentication
- Enter phone number with country code (e.g., +1234567890)
- Receive OTP on your phone
- Enter 6-digit OTP to login

### 2. Upload Code
- Click "Upload Code File" or paste code directly
- Supported formats: .py, .java, .c, .cpp, .js

### 3. Analyze Code
- Click "Analyze Code" button
- View intent analysis, error detection, and optimizations
- Review categorized errors with fixes

### 4. Use AI Chatbot
- Ask questions about your code
- Get context-aware explanations
- Request optimizations or clarifications

### 5. Execute Code
- Click "Run Code" button
- Provide input if required
- View output or errors

### 6. Generate PDF Report
- Click "Generate PDF" button
- Download comprehensive review report
- Share with team or save for documentation

### 7. Access History
- View past reviews in sidebar
- Click any history item to reload
- Clear history when needed

## 🧪 Testing

### Manual Testing Checklist

- [ ] Landing page loads with proper styling
- [ ] Authentication flow works (phone + OTP)
- [ ] File upload accepts supported formats
- [ ] Code analysis produces results
- [ ] Error detection categorizes correctly
- [ ] Code optimization generates improved code
- [ ] Chatbot responds to queries
- [ ] Code execution works for all languages
- [ ] PDF generation creates valid reports
- [ ] History saves and loads correctly

### Test Code Samples

**Python (test_sample.py)**
```python
def calculate_sum(numbers):
    total = 0
    for num in numbers:
        total += num
    return total

print(calculate_sum([1, 2, 3, 4, 5]))
```

**Java (test_sample.java)**
```java
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
```

## 🐛 Troubleshooting

### Groq API Errors
- **Issue**: "API key not found"
- **Solution**: Set `GROQ_API_KEY` environment variable

### Firebase Authentication Errors
- **Issue**: "Firebase not initialized"
- **Solution**: Set `FIREBASE_CREDENTIALS` with valid base64-encoded JSON

### Code Execution Fails
- **Issue**: "Compiler not found"
- **Solution**: Install required compilers (gcc, g++, java, node)

### PDF Generation Errors
- **Issue**: "Module not found: reportlab"
- **Solution**: Run `pip install reportlab`

## 📊 Performance

- **Analysis Time**: ~2-5 seconds per code file
- **Execution Timeout**: 5 seconds (configurable)
- **Max Code Size**: No limit (reasonable files recommended)
- **Concurrent Users**: Scales with Streamlit Cloud tier

## 🤝 Contributing

This is a production-ready enterprise application. For contributions:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

Proprietary - All rights reserved

## 🔗 Links

- **Documentation**: See ARCHITECTURE.md and UI_UX_DESIGN.md
- **Groq API**: https://console.groq.com
- **Firebase**: https://firebase.google.com
- **Streamlit**: https://streamlit.io

## 📧 Support

For enterprise support and customization:
- Email: support@genastraai.com (example)
- Documentation: See included .md files

---

**Built with ❤️ for the developer community**

Gen Astra AI - Your AI-Powered Code Review Assistant
