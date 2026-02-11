AI-Powered Code Review & Execution Platform

Gen Astra AI is a production-ready Generative AI SaaS platform designed to help developers analyze, optimize, understand, and execute code securely using advanced Large Language Models.

It combines AI-driven code intelligence with secure multi-language execution and professional reporting — all within a clean web interface.

🌟 Key Features
🧠 AI Code Analysis

Intent detection

Complexity evaluation

Structured code explanation

Best-practice suggestions

🐛 Intelligent Error Detection

Syntax errors

Logical errors

Runtime issues

Categorized feedback with fixes

⚡ Code Optimization

Refactored, improved code output

Performance improvements

Clean code recommendations

💬 Context-Aware AI Chatbot

Ask questions about uploaded code

Get explanations, improvements, or clarifications

Interactive developer assistance

▶️ Secure Code Execution

Sandboxed execution engine

Timeout protection

Multi-language support

📄 Professional PDF Reports

Downloadable code review report

Structured documentation format

Shareable with teams or evaluators

📚 History Tracking

Persistent review history

Reload previous analyses

Session management

🔐 Secure Authentication

Firebase Phone + OTP authentication

Production-grade login system

🛠️ Tech Stack
Layer	Technology
Frontend	Streamlit
AI Engine	Groq API (LLaMA 3.3 70B)
Authentication	Firebase Phone Auth
Execution Engine	Sandboxed Subprocess
Database	SQLite
PDF Generation	ReportLab
Deployment	Streamlit Cloud
💻 Supported Languages

Python

Java

C

C++

JavaScript

📂 Project Structure
gen_astra_ai/
│
├── app.py
├── requirements.txt
├── README.md
├── ARCHITECTURE.md
├── UI_UX_DESIGN.md
│
├── auth/
│   └── firebase_auth.py
│
├── services/
│   ├── groq_service.py
│   ├── executor.py
│   ├── pdf_generator.py
│   └── history.py
│
├── pages/
│   ├── landing.py
│   └── dashboard.py
│
├── utils/
│   ├── session.py
│   └── language_detector.py
│
└── static/
    └── css/
        └── styles.css🔒 Security Features

Sandboxed execution with timeout limits

No hardcoded credentials

Environment variable-based configuration

Secure subprocess execution

Firebase authentication

Input validation

📊 Performance

AI analysis time: ~2–5 seconds

Execution timeout: 5 seconds (configurable)

Designed for cloud deployment

🌐 Deployment
Streamlit Cloud Deployment

Push code to GitHub

Go to https://share.streamlit.io

Connect repository

Set app.py as main file

Add secrets in Advanced Settings

Deploy

🧪 Testing Checklist

Authentication flow works

Code upload supports all languages

AI analysis returns structured output

Error detection categorizes properly

Execution works securely

PDF report generates successfully

History loads and persists correctly

🎯 Use Cases

Developer productivity tool

Educational code assistant

Technical interview preparation

Code review automation

AI SaaS prototype

📈 Future Enhancements

Docker-based isolated execution

PostgreSQL for scalable database

Usage-based billing (Stripe integration)

Role-based access control

REST API layer (FastAPI backend)

React-based frontend for scalability

📄 License

Proprietary – All Rights Reserved

🤝 Contributing

Contributions are welcome for improvements and enhancements.

Fork the repository

Create a feature branch

Commit changes

Submit pull request

👨‍💻 Author

Gen Astra AI
AI-Powered Code Review Assistant
Jetangula Sravan Kumar
