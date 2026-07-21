import os

from rich.prompt import Prompt

from kubework.auth import get_credential
from kubework.display import console, show_menu, show_results, show_error
from kubework.storage import validate_storage
from kubework.kubernetes import validate_manifest
from kubework.helm import validate_chart
from kubework.keyvault import validate_secret


def _get_subscription():
    sub = os.environ.get("AZURE_SUBSCRIPTION_ID")
    if not sub:
        show_error("AZURE_SUBSCRIPTION_ID environment variable is not set")
    return sub


def _handle_storage():
    sub = _get_subscription()
    if not sub:
        Prompt.ask("\nPress Enter to continue")
        return

    name = Prompt.ask("Storage account name")
    rg = Prompt.ask("Resource group name")

    with console.status("[bold green]Validating storage account..."):
        credential = get_credential()
        results = validate_storage(name, rg, credential, sub)

    show_results(results, f"Storage Account: {name}")
    Prompt.ask("\nPress Enter to continue")


def _handle_kubernetes():
    path = Prompt.ask("Path to deployment YAML file")

    with console.status("[bold green]Validating Kubernetes manifest..."):
        results = validate_manifest(path)

    show_results(results, f"Kubernetes Manifest: {path}")
    Prompt.ask("\nPress Enter to continue")


def _handle_helm():
    path = Prompt.ask("Path to Helm chart directory")

    with console.status("[bold green]Validating Helm chart..."):
        results = validate_chart(path)

    show_results(results, f"Helm Chart: {path}")
    Prompt.ask("\nPress Enter to continue")


def _handle_keyvault():
    sub = _get_subscription()
    if not sub:
        Prompt.ask("\nPress Enter to continue")
        return

    vault_url = Prompt.ask("KeyVault URL (e.g. https://myvault.vault.azure.net)")
    secret_name = Prompt.ask("Secret name")

    with console.status("[bold green]Validating KeyVault secret..."):
        credential = get_credential()
        results = validate_secret(vault_url, secret_name, credential)

    show_results(results, f"KeyVault Secret: {secret_name}")
    Prompt.ask("\nPress Enter to continue")


def interactive_menu():
    while True:
        show_menu()
        choice = Prompt.ask("Option", choices=["1", "2", "3", "4", "5"])

        if choice == "1":
            _handle_storage()
        elif choice == "2":
            _handle_kubernetes()
        elif choice == "3":
            _handle_helm()
        elif choice == "4":
            _handle_keyvault()
        elif choice == "5":
            console.print("[yellow]Goodbye![/yellow]")
            break
