# kubework

Azure validation infrastructure tool. Interactive TUI for validating storage
accounts, Kubernetes manifests, Helm charts, and KeyVault secrets.

## Quick start

```bash
pip install -e .
python -m kubework
```

An interactive menu lets you pick what to validate.

## Authentication

Requires `AZURE_SUBSCRIPTION_ID` for storage and KeyVault validators.

Credential chain (tries in order):

1. **ManagedIdentityCredential** — works automatically in Azure (VM, App Service, etc.)
2. **ClientSecretCredential** — used when `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, and
   `AZURE_CLIENT_SECRET` are all set
3. **AzureCliCredential** — falls back to `az login` session for local dev

## Validators

| Option | What it does | Needs Azure |
|--------|-------------|-------------|
| Storage Account | Checks existence, encryption, network rules, TLS, public access | Yes |
| K8s Manifest | Validates a local YAML deployment (fields, image tags, resources, probes) | No |
| Helm Chart | Validates Chart.yaml structure, required fields, templates/ and values.yaml | No |
| KeyVault Secret | Checks existence, enabled state, expiry date | Yes |

## Development

```bash
pip install -e ".[dev]"
pytest         # 11 tests
ruff check .   # lint
```
