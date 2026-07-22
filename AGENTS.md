# kubework – AGENTS.md

Azure validation infrastructure tool (Python). Interactive TUI for validating
Storage Accounts, Kubernetes manifests, Helm charts, and KeyVault secrets.

## Commands

- Run: `python -m kubework` (interactive menu)
- Direct dispatch: `python -m kubework storage|k8s|kubernetes|helm|keyvault|kv`
- Dev install: `pip install -e ".[dev]"`
- Test: `pytest`
- Lint: `ruff check .`
- There is no typecheck or codegen config yet.

## Architecture

```
kubework/
  __main__.py   # entry — delegates to cli.main() for arg dispatch
  cli.py        # interactive menu + slug dispatch + flow handlers
  auth/
    identity.py # get_credential() — ChainedTokenCredential factory
  env.py        # resolve_subscription() — CONGAOPS_ENVIRONMENT or env var
  models.py     # ValidationResult dataclass
  storage.py    # validate_storage() — Azure mgmt plane checks
  kubernetes.py # validate_manifest() — local YAML + validate_live_deployments()
  helm.py       # validate_chart() — local Helm chart checks
  keyvault.py   # validate_secret() — Azure KeyVault checks
  display.py    # rich Console — tables, status, spinner, sub masking
```

## Auth chain (kubework/auth/identity.py)

Priority:
1. `ManagedIdentityCredential` — **only** when `IDENTITY_ENDPOINT` env var is set
   (avoids 30-60s IMDS timeout on local machines)
2. `ClientSecretCredential` — only if all `AZURE_TENANT_ID`, `AZURE_CLIENT_ID`,
   `AZURE_CLIENT_SECRET` env vars are present AND non-placeholder
3. `AzureCliCredential` — fallback for local dev

`AZURE_SUBSCRIPTION_ID` env var required for Azure API validators (storage,
keyvault). Guarded in the CLI handler — missing var shows an error and returns
to menu.

## Environment selection

`CONGAOPS_ENVIRONMENT=dev:sub1,prod:sub2` overrides `AZURE_SUBSCRIPTION_ID`.
When multiple environments are defined, an interactive picker is shown before
the main menu. Single-entry sets are auto-selected.

## Validator notes

- **storage** — calls Azure Storage Management API. Subscription from env.
- **kubernetes/manifest** — validates a **local** YAML file. No cluster connection.
- **kubernetes/live** — connects to cluster via kubeconfig; checks replicas,
  image tags, resources, probes. Requires `kubernetes` package.
- **helm** — validates a **local** chart directory. No cluster connection.
- **keyvault** — calls Azure KeyVault API. Vault URL + secret name prompted.
- All validators return `list[ValidationResult]`.
- `ValidationResult` fields: `check_name` (str), `status` (pass/fail/warn/error),
  `message` (str, default ""), `details` (dict or None).

## Dependencies

- `azure-identity`, `azure-mgmt-storage`, `azure-keyvault-secrets`, `kubernetes`
  `PyYAML`, `rich`
- Dev: `pytest`, `ruff`
- Python >= 3.10

## Conventions

- No emojis in output — uses colored `PASS`/`FAIL`/`WARN`/`ERROR` labels.
- Avoid comments in code unless explaining non-obvious rationale.
- Interactive prompts via `rich.prompt.Prompt`.
- Styling kept in `display.py` — validators are display-agnostic.
- Subscription IDs masked in output via `display.mask_subscription()`.
