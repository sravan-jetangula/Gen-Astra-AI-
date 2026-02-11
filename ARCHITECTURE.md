# Gen Astra AI - System Architecture

## 1. Architecture Overview

Gen Astra AI is a production-grade, enterprise-ready Generative AI SaaS platform built with a modular, scalable architecture.

### System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  (Streamlit UI with Custom CSS, Responsive Design)          │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   Authentication Layer                       │
│        (Firebase Phone Auth + OTP Verification)             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    Application Layer                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Code Analyzer│  │  AI Chatbot  │  │Code Executor │     │
│  │    Module    │  │    Module    │  │   Module     │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     Service Layer                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Groq AI API  │  │  PDF Service │  │History Store │     │
│  │   (LLaMA)    │  │ (ReportLab)  │  │   (SQLite)   │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                     Data Layer                               │
│        (Session State, File Storage, Database)               │
└─────────────────────────────────────────────────────────────┘
```

## 2. Component Architecture

### 2.1 Frontend Components

**Landing Page (`pages/landing.py`)**
- Hero section with branding
- Feature highlights
- Call-to-action navigation
- Responsive design with custom CSS

**Authentication Flow (`auth/firebase_auth.py`)**
- Phone number input validation
- Firebase OTP verification
- Session management
- Security token handling

**Dashboard (`pages/dashboard.py`)**
- Protected route with session validation
- File upload interface
- Code editor with syntax highlighting
- History sidebar (toggleable)
- AI chatbot integration
- Results display panel

### 2.2 Backend Services

**AI Analysis Service (`services/groq_service.py`)**
- Code intent detection
- Error categorization (Syntax, Logical, Runtime)
- Code optimization
- Natural language explanations
- Context-aware responses

**Execution Engine (`services/executor.py`)**
- Sandboxed code execution
- Language-specific runtime handling
- Input/output management
- Error capturing and formatting
- Security restrictions

**PDF Generator (`services/pdf_generator.py`)**
- Professional report formatting
- Multi-section layout
- Code syntax highlighting
- Error annotations
- Execution results inclusion

**History Manager (`services/history.py`)**
- SQLite database operations
- CRUD operations for code reviews
- User-specific history filtering
- Timestamp management

## 3. Data Flow

### Code Review Flow
```
User Upload → Language Detection → AI Analysis → Error Detection
     ↓                                                    ↓
File Parser                                        Categorization
     ↓                                                    ↓
Code Editor Display ← ─────────────────────── Review Report
     ↓
User Interaction → Chatbot Query → Context-Aware Response
     ↓
Optimization Request → AI Optimization → Execution → Results
     ↓
PDF Generation → Download
     ↓
History Storage
```

### Authentication Flow
```
Phone Number Input → Firebase Verification Request
         ↓
    OTP Sent to Phone
         ↓
    User Enters OTP
         ↓
Firebase Validation → Session Token Creation
         ↓
   Dashboard Access
```

## 4. Security Architecture

### Authentication Security
- Firebase Phone Auth (production-grade)
- Session token encryption
- Automatic session expiration
- HTTPS enforcement on deployment

### Code Execution Security
- Sandboxed subprocess execution
- Timeout limits (5 seconds default)
- No file system write access
- Limited memory allocation
- Process isolation

### API Security
- Environment variable storage for keys
- No hardcoded credentials
- Rate limiting considerations
- Error message sanitization

## 5. Database Schema

### Users Table (Firebase handles this)
```sql
-- Managed by Firebase Auth
users {
  uid: string (primary key)
  phone_number: string
  created_at: timestamp
  last_login: timestamp
}
```

### History Table (SQLite)
```sql
CREATE TABLE code_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    filename TEXT,
    language TEXT,
    original_code TEXT,
    review_summary TEXT,
    errors TEXT,
    optimized_code TEXT,
    execution_output TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## 6. Technology Stack Details

### Frontend
- **Streamlit**: v1.28+ for rapid UI development
- **Custom CSS**: Gradient backgrounds, card layouts, animations
- **Responsive Design**: Mobile-first approach

### AI/ML
- **Groq API**: Latest LLaMA model (llama-3.3-70b-versatile)
- **Prompt Engineering**: Multi-shot learning with examples
- **Context Management**: Conversation history tracking

### Backend
- **Python**: 3.9+
- **Firebase Admin SDK**: Authentication management
- **SQLite3**: Lightweight, serverless database
- **ReportLab**: PDF generation library

### Execution
- **subprocess**: Sandboxed execution
- **Language Support**: Python, Java, C++, C, JavaScript
- **Security**: Resource limits, timeout enforcement

## 7. Deployment Architecture

### Streamlit Cloud Deployment
```
GitHub Repository
      ↓
Streamlit Cloud Auto-Deploy
      ↓
Environment Variables Configuration
      ↓
Production Application
```

### Environment Variables
```
GROQ_API_KEY=<your_groq_key>
FIREBASE_CREDENTIALS=<base64_encoded_json>
```

## 8. Scalability Considerations

### Current Scale
- Single-instance Streamlit deployment
- SQLite for lightweight storage
- Session-based state management

### Future Scaling Options
- PostgreSQL for multi-user support
- Redis for session caching
- Kubernetes for horizontal scaling
- CDN for static assets
- Background job queue for execution

## 9. Error Handling Strategy

### User-Facing Errors
- Clear, actionable error messages
- Graceful degradation
- Fallback UI states

### System Errors
- Comprehensive logging
- API retry logic with exponential backoff
- Circuit breaker patterns for external services

### Code Execution Errors
- Syntax errors highlighted with line numbers
- Runtime errors with stack traces
- Logical errors explained in plain language

## 10. Performance Optimization

### Frontend
- Lazy loading of components
- Cached API responses
- Debounced user inputs

### Backend
- Connection pooling for database
- API response caching (when applicable)
- Asynchronous operations where possible

### Code Execution
- Compiled language caching
- Process pooling for repeated executions
- Resource cleanup after execution

## 11. Monitoring & Observability

### Metrics to Track
- User authentication success rate
- API response times
- Code execution times
- Error rates by category
- PDF generation success rate

### Logging Strategy
- Structured logging with timestamps
- User action tracking (privacy-compliant)
- Error stack traces
- Performance metrics

## 12. Compliance & Best Practices

### Code Quality
- PEP 8 compliance for Python
- Modular design with single responsibility
- Comprehensive docstrings
- Type hints where applicable

### Security Best Practices
- Input validation and sanitization
- No eval() or exec() for user code execution
- Secrets management via environment variables
- Regular dependency updates

### Documentation
- Inline code comments
- Architecture documentation (this file)
- API documentation
- Deployment guides
