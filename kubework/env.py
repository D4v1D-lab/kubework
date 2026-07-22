import os
from rich.prompt import Prompt
from kubework.display import console


def resolve_subscription() -> str | None:
    raw = os.environ.get("KUBEWORK_ENVIRONMENT")
    if raw:
        return _pick_from_environments(raw)

    sub = os.environ.get("AZURE_SUBSCRIPTION_ID")
    if not sub:
        console.print("[red]AZURE_SUBSCRIPTION_ID environment variable is not set[/red]")
        return None
    return sub


def _pick_from_environments(raw: str) -> str | None:
    pairs = [p.strip() for p in raw.split(",") if p.strip()]
    environments: dict[str, str] = {}
    for pair in pairs:
        if ":" not in pair:
            continue
        name, sub = pair.split(":", 1)
        environments[name.strip()] = sub.strip()

    if not environments:
        console.print("[red]KUBEWORK_ENVIRONMENT is set but has no valid name:sub pairs[/red]")
        return None

    if len(environments) == 1:
        name, sub = next(iter(environments.items()))
        console.print(f"[cyan]Using environment:[/cyan] {name}")
        return sub

    console.print("[bold]Select an environment:[/bold]")
    names = list(environments.keys())
    for i, name in enumerate(names, 1):
        console.print(f"  {i}. {name}")

    choice = Prompt.ask("Environment", choices=[str(i) for i in range(1, len(names) + 1)])
    selected = names[int(choice) - 1]
    console.print(f"[cyan]Using environment:[/cyan] {selected}")
    return environments[selected]
