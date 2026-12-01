# Gen Astra AI — AI Code Review Workbench

Gen Astra AI is a developer-assistance workbench for explaining, reviewing, improving and safely previewing code. It combines a Streamlit interface, Groq-powered structured analysis, user-scoped review history, PDF exports and an isolated Docker execution runner.

> **Maturity and security notice:** This is a portfolio-grade MVP, not a certified SAST product or a production multi-tenant SaaS. LLM findings are suggestions, not proof. Do not upload secrets, proprietary source or regulated data. Public execution should move to a dedicated sandbox service or microVM pool before launch.

## Product capabilities

- Upload supported source files or edit code in the in-browser editor.
- Explain code intent, inputs, outputs and estimated complexity.
- Review potential syntax, logic, runtime and security issues.
- Generate an alternative implementation with a rationale.
- Ask contextual questions about the current source.
- Execute supported languages in short-lived Docker containers.
- Keep review history scoped to the authenticated user.
- Export a PDF report containing the analysis and findings.

## Architecture

| Layer | Implementation |
|---|---|
| Web application | Streamlit |
| Identity | Streamlit OpenID Connect (OIDC); explicit local demo mode |
| AI analysis | Groq Chat Completions with bounded input and validated JSON |
| Execution | Docker runner with no network, non-root UID, resource limits and bounded output |
| Persistence | SQLite with WAL and user-scoped reads/deletes for local single-instance use |
| Reporting | ReportLab PDF generation |

## Quick start — Windows PowerShell

Run these commands from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

$env:GROQ_API_KEY = "YOUR_REAL_GROQ_API_KEY"
$env:GENASTRA_DEMO_AUTH = "true" # local testing only
python -m streamlit run app.py
```

Open http://localhost:8501. Never paste your API key into source code or commit it to Git.

### Configure real sign-in (OIDC)

The app supports Streamlit's OIDC authentication. For Google, copy the example and replace its placeholders:

```powershell
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

In your identity provider console:
1. Create an OAuth/OIDC web application.
2. Add `http://localhost:8501/oauth2callback` as an authorized redirect URI for local development.
3. Put the client ID, client secret and a long random cookie secret in `.streamlit/secrets.toml`.
4. Restart Streamlit and leave `GENASTRA_DEMO_AUTH` unset or set it to `false`.

For deployment, register the deployment's exact HTTPS callback URL and store secrets in the hosting provider's secret manager. Never commit `.streamlit/secrets.toml`.

Local demo mode is intentionally not a real identity provider and must not be used with real accounts or sensitive information.

## Enable isolated code execution

Install and start Docker Desktop. From the repository root, build the runner image:

```powershell
docker build -f Dockerfile.sandbox -t gen-astra-sandbox:latest .
```

The runner launches a new container per submission with:
- Network disabled.
- 128 MiB memory, 0.5 CPU and a PID limit.
- Read-only root filesystem and read-only source mount.
- Non-root UID, dropped Linux capabilities and no-new-privileges.
- Bounded source/input sizes, bounded output capture and a hard timeout.
- Python, Java, C, C++ and JavaScript runtimes.

If Docker is missing or the image is unavailable, execution fails closed. Submitted code is not run directly on the Streamlit host.

**Important:** Docker isolation reduces risk but is not a guarantee against container escapes. Do not expose the Docker socket to an untrusted app container. Before accepting public workloads, move execution to a dedicated isolated service/VM pool with authenticated job submission, quotas, monitoring and cleanup.

## Configuration

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Groq API key; store in environment/deployment secrets |
| `GROQ_MODEL` | Optional model override; defaults to `llama-3.3-70b-versatile` |
| `GENASTRA_SANDBOX_IMAGE` | Optional Docker image tag |
| `GENASTRA_DEMO_AUTH` | Set to `true` only for local non-sensitive demos |

## Tests

Run unit tests:

```powershell
python -m unittest discover -s tests -v
```

Docker integration tests run in GitHub Actions after the sandbox image is built. To run them locally after building the image:

```powershell
$env:GENASTRA_DOCKER_INTEGRATION = "1"
python -m unittest discover -s tests -v
```

## Remaining production work

- Managed PostgreSQL with schema migrations, backups and retention policies.
- Tenant/workspace roles, organization-level access control and audit events.
- Dedicated sandbox service or microVMs, signed job requests and per-tenant quotas.
- Rate limiting, observability, request IDs, metrics and alerting.
- More comprehensive language-specific test suites and SAST/DAST validation.
- Deployment hardening, threat modelling and independent security review.

Generated analysis and optimized code must be reviewed and tested by a developer before adoption.
