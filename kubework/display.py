from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.box import ROUNDED

from kubework.models import ValidationResult


console = Console()

_STATUS_STYLES = {
    "pass": ("green", "PASS"),
    "fail": ("red", "FAIL"),
    "warn": ("yellow", "WARN"),
    "error": ("red bold", "ERROR"),
}


def mask_subscription(sub: str) -> str:
    clean = sub.replace("-", "")
    if len(clean) > 4:
        return f"***{clean[-4:]}"
    return "***" + clean[-min(len(clean), 4):]


def show_results(results: list[ValidationResult], title: str, subscription: str | None = None):
    if subscription:
        title = f"{title}  (sub: {mask_subscription(subscription)})"
    table = Table(title=title, box=ROUNDED, title_style="bold cyan")
    table.add_column("Check", style="cyan", width=30)
    table.add_column("Status", width=10)
    table.add_column("Detail", width=50)

    for r in results:
        style, label = _STATUS_STYLES[r.status]
        table.add_row(r.check_name, f"[{style}]{label}[/{style}]", r.message)

    console.print(table)


def show_error(message: str):
    console.print(f"[red]Error:[/red] {message}")


def show_menu():
    console.print(Panel.fit("kubework  --  Azure Validation Tool", style="bold cyan"))
    console.print("\n[bold]Select a validation option:[/bold]")
    console.print("  1. Storage Account Validation")
    console.print("  2. Kubernetes Deployment Validation")
    console.print("  3. Helm Chart Validation")
    console.print("  4. KeyVault Secret Validation")
    console.print("  5. Exit")
