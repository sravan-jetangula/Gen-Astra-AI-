# Gen Astra AI — AI Code Review Workbench

Gen Astra AI is a developer-assistance portfolio prototype combining LLM-based code explanation, issue triage, optimization suggestions, contextual chat, execution previews, local review history and PDF reports.

> **Maturity notice:** This is not a certified production code-scanning product. LLM findings are suggestions, not proof. Execution is disabled unless the Docker sandbox is available. Demo authentication is not suitable for real accounts or sensitive data.

## Capabilities
- Explain code intent, expected inputs/outputs and complexity with uncertainty.
- Review potential syntax, logic, runtime and security issues.
- Generate alternative implementations with explanations.
- Ask contextual questions about source code.
- Store review history in local SQLite and export PDF reports.
- Run code only in an ephemeral Docker container with no network, resource limits and a read-only source mount.

## Architecture
- UI: Streamlit.
- LLM: Groq Chat Completions; model/key configurable through environment.
- Execution: Docker CLI plus separately built gen-astra-sandbox image. No host execution fallback.
- History: SQLite under the current user's home directory.
- Reports: ReportLab.

## Quick start (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GROQ_API_KEY = "your-key"
$env:GENASTRA_DEMO_AUTH = "true" # local UI demo only
streamlit run app.py
```
If py is unavailable, use the Python executable that created the virtual environment.

## Enable isolated code execution
Install and start Docker Desktop, then build the runner image from the repository root:
```powershell
docker build -f Dockerfile.sandbox -t gen-astra-sandbox:latest .
```
The app launches a fresh container per submission with network disabled, 128 MiB memory, 0.5 CPU, PID cap, read-only root/source, dropped capabilities and no-new-privileges. The image includes Python, Java, C/C++ and Node.js.
If Docker is missing, execution fails closed. Submitted code is never run directly on the Streamlit host.

**Deployment warning:** Docker isolation is defense-in-depth, not a guarantee against all container escapes. For public multi-tenant use, move execution to a dedicated sandbox service/VM pool with hardened runtime, quotas, monitoring and an authenticated job API. Never mount the Docker socket into an untrusted application container.

## Configuration
| Variable | Purpose |
|---|---|
| GROQ_API_KEY | Groq API key; store in deployment secrets |
| GROQ_MODEL | Optional model override; defaults to llama-3.3-70b-versatile |
| GENASTRA_SANDBOX_IMAGE | Optional Docker image tag |
| GENASTRA_DEMO_AUTH | Set to true only for local non-sensitive demos |

Never commit API keys, service-account files, user code or database files.

## Authentication
The former OTP flow generated a local verification ID and accepted any six digits; it was not real Firebase phone verification. It has been removed. The current prototype provides only explicitly gated local demo identity. Before production use, integrate Firebase Authentication/OIDC and verify signed ID tokens server-side. Do not describe demo mode as secure authentication.

## Tests
```powershell
python -m unittest discover -s tests -v
```
Validation tests cover executor inputs and fail-closed behavior. Run Docker integration tests only in a disposable development environment.

## Production roadmap
- PostgreSQL, migrations and strict per-user/tenant authorization.
- Real identity provider and server-side token verification.
- Dedicated isolated execution service for public workloads.
- Rate limits, quotas, audit events, request IDs and retention controls.
- Automated contract tests for LLM schemas and provider failures.
- Human review before applying generated changes; LLM output is untrusted.
