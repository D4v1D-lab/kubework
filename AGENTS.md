# kubework – AGENTS.md

Azure validation infrastructure tool (Python). Interactive TUI for validating
Storage Accounts, Kubernetes manifests, Helm charts, and KeyVault secrets.

## Commands

- Run: `python -m kubework`
- Dev install: `pip install -e ".[dev]"`
- Test: `pytest`
- Lint: `ruff check .`
- There is no typecheck or codegen config yet.

## Architecture

```
kubework/
  __main__.py   # entry: python -m kubework
  cli.py        # interactive menu loop
  auth/
    identity.py # get_credential() — ChainedTokenCredential factory
  models.py     # ValidationResult dataclass
  storage.py    # validate_storage() — Azure mgmt plane checks
  kubernetes.py # validate_manifest() — local YAML checks
  helm.py       # validate_chart() — local Helm chart checks
  keyvault.py   # validate_secret() — Azure KeyVault checks
  display.py    # rich Console — tables, status, spinner
```

## Auth chain (kubework/auth/identity.py)

Priority: `ManagedIdentityCredential` -> `ClientSecretCredential` (only if all
`AZURE_TENANT_ID`, `AZURE_CLIENT_ID`, `AZURE_CLIENT_SECRET` env vars set) ->
`AzureCliCredential`.

`AZURE_SUBSCRIPTION_ID` env var required for Azure API validators (storage,
keyvault). Guarded in the CLI handler — missing var shows an error and returns
to menu.

## Validator notes

- **storage** — calls Azure Storage Management API. Subscription set via env.
- **kubernetes** — validates a **local** YAML file. No cluster connection.
- **helm** — validates a **local** chart directory. No cluster connection.
- **keyvault** — calls Azure KeyVault API. Vault URL + secret name prompted.
- All validators return `list[ValidationResult]`.
- `ValidationResult` fields: `check_name` (str), `status` (pass/fail/warn/error),
  `message` (str, default ""), `details` (dict or None).

## Dependencies

- `azure-identity`, `azure-mgmt-storage`, `azure-keyvault-secrets`, `PyYAML`, `rich`
- Dev: `pytest`, `ruff`
- Python >= 3.10

## Conventions

- No emojis in output — uses colored `PASS`/`FAIL`/`WARN`/`ERROR` labels.
- Avoid comments in code unless explaining non-obvious rationale.
- Interactive prompts via `rich.prompt.Prompt`.
- Styling kept in `display.py` — validators are display-agnostic.
