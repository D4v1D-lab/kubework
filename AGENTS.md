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
  env.py        # resolve_subscription() — KUBEWORK_ENVIRONMENT or env var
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

`KUBEWORK_ENVIRONMENT=dev:sub1,prod:sub2` overrides `AZURE_SUBSCRIPTION_ID`.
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

  ---

# Kubernetes (`kubectl`) Operations & Authentication Rules

Use `kubectl` directly from the terminal to configure cluster access, inspect resources, and troubleshoot issues. Follow these mandatory rules on every interaction:

## 1. Registering New Clusters & Refreshing Tokens
If the user asks to connect a new cluster or `kubectl` returns an authentication error (`Unauthorized` / `token expired`):

1. **Request minimal details:** Ask the user for the **cluster identifier name** (e.g., `dev`, `prod`), the **API Server URL** (if new), and the **access token**.
2. **Protect the secret:** Never hardcode the token into project files or echo it back in plain text in your responses. Instruct the user to export it as a temporary environment variable in their shell (`export K8S_TOKEN="..."`) before running the setup commands.
3. **Run the 3-step `kubeconfig` registration:**
   ```bash
   kubectl config set-cluster <cluster-name> --server=<API_SERVER_URL>
   kubectl config set-credentials <user-name> --token="\$K8S_TOKEN"
   kubectl config set-context <context-name> --cluster=<cluster-name> --user=<user-name>
   ```
   *(Note: If the cluster uses self-signed certificates and the user confirms it, append `--insecure-skip-tls-verify=true` or `--certificate-authority=<path>` to the `set-cluster` command).*
4. **If refreshing an expired token** for an existing cluster, run only:
   ```bash
   kubectl config set-credentials <user-name> --token="\$K8S_TOKEN"
   ```
5. **Verify connectivity** immediately with:
   ```bash
   kubectl --context=<context-name> auth can-i get pods
   ```

## 2. Pre-Execution Context Validation (Mandatory)
* **Never assume the active cluster.** Before inspecting or modifying anything, check available contexts via `kubectl config get-contexts`.
* **Always pass `--context` explicitly:** Include `--context=<name>` and `-n <namespace>` in every `kubectl` command to prevent cross-cluster mistakes.
* If multiple contexts exist and the user has not specified which one to target, **stop and ask** before executing any command.

## 3. Safety & Change Prevention
* **Read-only by default:** Stick to inspection commands (`get`, `describe`, `logs`, `top`, `events`, `explain`, `auth can-i`).
* **No mutations without confirmation:** Never run `apply`, `delete`, `patch`, `edit`, `scale`, `rollout restart`, or `exec` without first displaying the exact command and receiving explicit user approval.
* **Production safeguard:** If the target context name contains `prod` or `production`, require double confirmation before executing any state-changing command.

## 4. Token-Efficient Output Handling
* Avoid dumping full `-o yaml` or `-o json` manifests for large resource lists; prefer `-o wide`, `--tail=100` for logs, or label/field selectors (`-l`, `--field-selector`) to avoid flooding the context window.
* Standard troubleshooting sequence for failing pods:
  1. `kubectl --context=<ctx> -n <ns> get pods`
  2. `kubectl --context=<ctx> -n <ns> describe pod <pod-name>`
  3. `kubectl --context=<ctx> -n <ns> logs <pod-name> --tail=100 --previous`

