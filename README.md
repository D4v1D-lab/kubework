# kubework

Azure validation infrastructure tool. Interactive TUI for validating storage
accounts, Kubernetes manifests, Helm charts, and KeyVault secrets.

## Quick start

```bash
pip install -e .
python -m kubework
```

Direct dispatch (skip menu):

```bash
python -m kubework storage
python -m kubework k8s
python -m kubework helm
python -m kubework kv
```

## Authentication

Requires `AZURE_SUBSCRIPTION_ID` (or `CONGAOPS_ENVIRONMENT`, see below).

Credential chain:

1. **ManagedIdentityCredential** — only used when `IDENTITY_ENDPOINT` env var is
   set (App Service, Functions, Container Apps). Avoids IMDS timeout on local
   machines.
2. **ClientSecretCredential** — used when `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`,
   and `AZURE_CLIENT_SECRET` are all present and non-placeholder.
3. **AzureCliCredential** — falls back to `az login` session for local dev.

## Multi-environment

```env
CONGAOPS_ENVIRONMENT=dev:sub1,prod:sub2
```

When multiple environments are defined, an interactive picker is shown at
startup. A single entry is auto-selected. Overrides `AZURE_SUBSCRIPTION_ID`.

## Validators

| Option | What it does | Needs Azure |
|--------|-------------|-------------|
| Storage Account | Checks existence, encryption, network rules, TLS, public access | Yes |
| K8s Manifest | Validates a local YAML deployment (fields, image tags, resources, probes) | No |
| K8s Live | Connects to cluster via kubeconfig; checks replicas, images, resources, probes | No (cluster) |
| Helm Chart | Validates Chart.yaml structure, required fields, templates/ and values.yaml | No |
| KeyVault Secret | Checks existence, enabled state, expiry date | Yes |

Subscription IDs are masked in output (`***1234`).

## Configuration

Copy `.env.example` and fill in your values.

## Development

```bash
pip install -e ".[dev]"
pytest         # 28 tests
ruff check .   # lint
```
