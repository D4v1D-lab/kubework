import sys

from rich.prompt import Prompt

from kubework.auth import get_credential
from kubework.display import console, show_menu, show_results, show_error
from kubework.env import resolve_subscription
from kubework.storage import validate_storage
from kubework.kubernetes import validate_manifest
from kubework.helm import validate_chart
from kubework.keyvault import validate_secret


SLUG_HANDLERS: dict[str, tuple[str, str]] = {
    "storage": ("Storage Account", "storage"),
    "st": ("Storage Account", "storage"),
    "kubernetes": ("Kubernetes", "k8s"),
    "k8s": ("Kubernetes", "k8s"),
    "helm": ("Helm", "helm"),
    "keyvault": ("KeyVault", "kv"),
    "kv": ("KeyVault", "kv"),
}


def _resolve_sub() -> str | None:
    sub = resolve_subscription()
    if not sub:
        Prompt.ask("\nPress Enter to continue")
    return sub


def _handle_storage(sub: str):
    name = Prompt.ask("Storage account name")
    rg = Prompt.ask("Resource group name")

    with console.status("[bold green]Validating storage account..."):
        credential = get_credential()
        results = validate_storage(name, rg, credential, sub)

    show_results(results, f"Storage Account: {name}", subscription=sub)
    Prompt.ask("\nPress Enter to continue")


def _handle_kubernetes():
    console.print("[bold]Kubernetes validation mode:[/bold]")
    console.print("  1. Local manifest file")
    console.print("  2. Live cluster (list deployments)")
    mode = Prompt.ask("Mode", choices=["1", "2"])

    if mode == "1":
        path = Prompt.ask("Path to deployment YAML file")
        with console.status("[bold green]Validating Kubernetes manifest..."):
            results = validate_manifest(path)
        show_results(results, f"Kubernetes Manifest: {path}")
    else:
        from kubework.kubernetes import validate_live_deployments
        namespace = Prompt.ask("Namespace", default="default")
        with console.status("[bold green]Checking live cluster..."):
            results = validate_live_deployments(namespace)
        show_results(results, f"Live Deployments (namespace: {namespace})")

    Prompt.ask("\nPress Enter to continue")


def _handle_helm():
    path = Prompt.ask("Path to Helm chart directory")

    with console.status("[bold green]Validating Helm chart..."):
        results = validate_chart(path)

    show_results(results, f"Helm Chart: {path}")
    Prompt.ask("\nPress Enter to continue")


def _handle_keyvault(sub: str):
    vault_url = Prompt.ask("KeyVault URL (e.g. https://myvault.vault.azure.net)")
    secret_name = Prompt.ask("Secret name")

    with console.status("[bold green]Validating KeyVault secret..."):
        credential = get_credential()
        results = validate_secret(vault_url, secret_name, credential)

    show_results(results, f"KeyVault Secret: {secret_name}", subscription=sub)
    Prompt.ask("\nPress Enter to continue")


def dispatch(slug: str):
    slug = slug.lower()
    entry = SLUG_HANDLERS.get(slug)
    if not entry:
        show_error(f"Unknown command: {slug}")
        console.print("Available: storage (st), kubernetes (k8s), helm, keyvault (kv)")
        return

    label, kind = entry
    if kind in ("storage",):
        sub = _resolve_sub()
        if sub:
            _handle_storage(sub)
    elif kind == "helm":
        _handle_helm()
    elif kind == "k8s":
        _handle_kubernetes()
    elif kind == "kv":
        sub = _resolve_sub()
        if sub:
            _handle_keyvault(sub)


def interactive_menu():
    sub = resolve_subscription()

    while True:
        show_menu()
        choice = Prompt.ask("Option", choices=["1", "2", "3", "4", "5"])

        if choice == "1":
            if sub:
                _handle_storage(sub)
        elif choice == "2":
            _handle_kubernetes()
        elif choice == "3":
            _handle_helm()
        elif choice == "4":
            if sub:
                _handle_keyvault(sub)
        elif choice == "5":
            console.print("[yellow]Goodbye![/yellow]")
            break


def main():
    if len(sys.argv) > 1:
        dispatch(sys.argv[1])
    else:
        interactive_menu()
