# Gen Astra AI — AI Code Review Workbench

Gen Astra AI is a developer-assistance workbench for explaining, reviewing, improving and safely previewing code. It combines a Streamlit interface, email/password accounts, xAI Grok-first structured analysis (with optional Groq compatibility), user-scoped review history, PDF exports and an isolated Docker execution runner.

> **Maturity and security notice:** This is a portfolio-grade MVP, not a certified SAST product or production multi-tenant SaaS. Account passwords are stored as salted PBKDF2-HMAC-SHA256 hashes. Account and history stores use local SQLite for single-instance deployments. Do not upload secrets, proprietary source or regulated data.

## Product capabilities
- Create an account using a name, email address and password.
- Sign in using email and password.
- Upload supported source files or edit code in the in-browser editor.
- Explain code intent, inputs, outputs and estimated complexity.
- Review potential syntax, logic, runtime and security issues.
- Generate an alternative implementation with a rationale.
- Ask contextual questions about the current source.
- Execute supported languages in short-lived Docker containers.
- Keep review history scoped to the authenticated user.
- Export PDF reports.

## Architecture
| Layer | Implementation |
|---|---|
| Web application | Streamlit |
| Identity | Local email/password registration; PBKDF2-HMAC-SHA256 password hashing |
| AI analysis | xAI Grok Chat Completions (preferred), with optional Groq compatibility; one request per full review |
| Execution | Docker runner with no network, non-root UID and resource limits |
| Persistence | SQLite with user-scoped history and account records |
| Reporting | ReportLab |

## Quick start — Windows PowerShell
Run from the repository root:
1. Create and activate a Python virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Set `XAI_API_KEY` in your environment (or `GROQ_API_KEY` for compatibility mode).
4. (Optional, for code execution) Start Docker Desktop and build the sandbox image: `docker build -f Dockerfile.sandbox -t gen-astra-sandbox:latest .`.
5. Start the app with `python -m streamlit run app.py`.
6. Open http://localhost:8501 and use **Create account**.

The AI analysis and code assistant use xAI Grok when `XAI_API_KEY` is configured (default model: `grok-4.7`). Set the key in your environment or hosting secret manager. A full review requests intent, findings, optimized code and a model-written summary in one provider call. If no xAI key is configured, the app uses `GROQ_API_KEY` with `GROQ_MODEL` as a compatibility provider. If Groq returns a structured project/organization model-permission 403, the app makes one retry using `GROQ_FALLBACK_MODEL` (default `openai/gpt-oss-20b`). The fallback must also be enabled for the Groq key's project; if both models are blocked, a clear permissions message is shown. The dashboard reports provider configuration and Docker sandbox readiness. Provider credentials are never stored in source code.

Code execution requires a working Docker daemon and the `gen-astra-sandbox:latest` image on the same host that runs Streamlit. Managed Streamlit hosts commonly do not expose a Docker daemon. On those hosts, execution remains safely unavailable; install the app on a Docker-capable server or integrate a separately hosted isolated sandbox service. Do not replace this with unsandboxed `subprocess` execution. PDF export does not require Docker.

Never put API keys in source code or commit them to Git.

## Account storage and limitations
Accounts are stored in `~/.gen_astra_ai/users.db`. Passwords are salted and hashed with PBKDF2-HMAC-SHA256; plaintext passwords are never stored. This implementation is for local or single-instance use. It does not yet provide email verification, password reset, MFA or cross-device session management. Before public multi-instance deployment, migrate identity to a managed authentication service and use a shared managed database with backups and monitoring.

## Isolated code execution
Install Docker Desktop and build the sandbox image with `docker build -f Dockerfile.sandbox -t gen-astra-sandbox:latest .`. Execution fails closed if Docker or the image is unavailable. The runner applies network isolation, memory/CPU/PID limits, a read-only filesystem, non-root execution, bounded I/O and a timeout.

Docker isolation reduces risk but is not a guarantee against container escapes. Do not expose the Docker socket to an untrusted app container. Public execution should move to a dedicated isolated service or microVM pool.

## Configuration
- `XAI_API_KEY`: xAI API key; when present, Grok is used first.
- `XAI_MODEL`: Optional Grok model override (default `grok-4.7`).
- `GROQ_API_KEY`: Groq compatibility API key when xAI is not configured.
- `GROQ_MODEL`: Primary Groq model (default `openai/gpt-oss-120b`).
- `GROQ_FALLBACK_MODEL`: One-time fallback after a model-permission 403 (default `openai/gpt-oss-20b`). It must be allowed by the same project.
- `GENASTRA_SANDBOX_IMAGE`: Optional Docker image tag.

## Tests
Run `python -m unittest discover -s tests -v`. The regression suite covers account authentication, Grok single-request review behavior, Groq compatibility/error diagnostics, PDF export with Unicode/markup, sandbox readiness diagnostics and Docker execution integration. GitHub Actions builds the sandbox image and runs unit and Docker integration tests.

## Remaining production work
- Managed identity with email verification, password reset, MFA and session controls.
- Managed PostgreSQL, migrations, backups and retention policies.
- Tenant/workspace roles and audit events.
- Dedicated sandbox service or microVMs with quotas and monitoring.
- Observability, rate limiting, deployment hardening and independent security review.

Generated analysis and optimized code must be reviewed and tested by a developer before adoption.