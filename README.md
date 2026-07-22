<p align="center">
  <h1 align="center">kubework</h1>
  <p align="center">Azure validation infrastructure tool &mdash; interactive TUI for validating<br>
  Storage Accounts, Kubernetes deployments, Helm charts, and KeyVault secrets.</p>
  <p align="center">
    <a href="#"><img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"></a>
    <a href="#"><img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"></a>
    <a href="#"><img src="https://img.shields.io/badge/tests-28-passing-brightgreen" alt="28 tests passing"></a>
  </p>
</p>

---

## Quick start

```bash
pip install -e .
python -m kubework
```

Skip the menu with direct dispatch:

```bash
python -m kubework storage       # Storage Account validation
python -m kubework k8s            # Kubernetes (manifest or live cluster)
python -m kubework helm           # Helm chart validation
python -m kubework kv             # KeyVault secret validation
```

## Authentication

Requires `AZURE_SUBSCRIPTION_ID` (or `KUBEWORK_ENVIRONMENT`, see below).

| Priority | Credential | When it activates |
|----------|-----------|-------------------|
| 1st | `ManagedIdentityCredential` | Only when `IDENTITY_ENDPOINT` env var is set (Azure App Service / Functions / Container Apps). Avoids IMDS timeout on local machines. |
| 2nd | `ClientSecretCredential` | When `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and `AZURE_CLIENT_SECRET` are all present and contain real values (placeholder guard included). |
| 3rd | `AzureCliCredential` | Falls back to your `az login` session for local development. |

## Multi-environment

```env
KUBEWORK_ENVIRONMENT=dev:sub1,prod:sub2
```

When multiple environments are defined, an interactive picker is shown at startup. A single entry is auto-selected. Overrides `AZURE_SUBSCRIPTION_ID`.

## Validators

| Option | What it checks | Connection |
|--------|---------------|------------|
| **Storage Account** | Existence, encryption, network rules, minimum TLS version, blob public access | Azure Management API |
| **K8s Manifest** | Valid YAML, required fields, image tags (no `latest`), resource limits, liveness/readiness probes | Local file |
| **K8s Live** | Replica counts, image tags, resource limits, probes across cluster deployments | kubeconfig |
| **Helm Chart** | Chart.yaml structure, required fields (`name`, `version`, `apiVersion`), templates/ directory, values.yaml | Local directory |
| **KeyVault Secret** | Existence, enabled state, expiry date (certificate-style warnings at &lt;30 days) | Azure KeyVault API |

Subscription IDs are masked in terminal output (`***1234`).

## Architecture

```
kubework/
  __main__.py         # Entry point — dispatches to menu or direct slug
  cli.py              # Interactive menu, flow handlers, slug routing
  auth/identity.py    # ChainedTokenCredential (MSI → SP → CLI)
  env.py              # Subscription resolution with multi-env picker
  models.py           # ValidationResult dataclass
  storage.py          # Storage account checks via Azure mgmt plane
  kubernetes.py       # YAML manifest + live cluster deployment checks
  helm.py             # Helm chart structure validation
  keyvault.py         # KeyVault secret property checks
  display.py          # Rich Console — tables, status labels, sub masking
```

## Development

```bash
pip install -e ".[dev]"
pytest         # 28 tests
ruff check .   # lint
```
