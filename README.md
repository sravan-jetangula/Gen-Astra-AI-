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
| AI analysis | Groq Chat Completions with bounded input and validated JSON |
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

The AI analysis and code assistant require a valid `GROQ_API_KEY`. Set it in your environment or the hosting provider's secret manager, then restart/redeploy the app. `GROQ_MODEL` is optional; if set, it must name a model available to that Groq account. The app now reports provider status codes (including quota and model errors) rather than masking them behind a generic message.

Code execution requires a working Docker daemon and the `gen-astra-sandbox:latest` image on the same host that runs Streamlit. Many managed app hosts do not expose a Docker daemon; on those hosts, execution will remain safely unavailable until a separate sandbox service is configured. PDF export does not require Docker.

Never put API keys in source code or commit them to Git.

## Account storage and limitations
Accounts are stored in `~/.gen_astra_ai/users.db`. Passwords are salted and hashed with PBKDF2-HMAC-SHA256; plaintext passwords are never stored. This implementation is for local or single-instance use. It does not yet provide email verification, password reset, MFA or cross-device session management. Before public multi-instance deployment, migrate identity to a managed authentication service and use a shared managed database with backups and monitoring.

## Isolated code execution
Install Docker Desktop and build the sandbox image with `docker build -f Dockerfile.sandbox -t gen-astra-sandbox:latest .`. Execution fails closed if Docker or the image is unavailable. The runner applies network isolation, memory/CPU/PID limits, a read-only filesystem, non-root execution, bounded I/O and a timeout.

Docker isolation reduces risk but is not a guarantee against container escapes. Do not expose the Docker socket to an untrusted app container. Public execution should move to a dedicated isolated service or microVM pool.

## Configuration
- `GROQ_API_KEY`: Groq API key.
- `GROQ_MODEL`: Optional model override.
- `GENASTRA_SANDBOX_IMAGE`: Optional Docker image tag.

## Tests
Run `python -m unittest discover -s tests -v`. The regression suite covers account authentication, Groq request compatibility/error diagnostics, PDF export with Unicode/markup, and the explicit Docker-unavailable path. GitHub Actions builds the sandbox image and runs unit and Docker integration tests.

## Remaining production work
- Managed identity with email verification, password reset, MFA and session controls.
- Managed PostgreSQL, migrations, backups and retention policies.
- Tenant/workspace roles and audit events.
- Dedicated sandbox service or microVMs with quotas and monitoring.
- Observability, rate limiting, deployment hardening and independent security review.

Generated analysis and optimized code must be reviewed and tested by a developer before adoption.