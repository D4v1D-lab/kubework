from datetime import datetime, timezone

from azure.keyvault.secrets import SecretClient

from kubework.models import ValidationResult


def validate_secret(
    vault_url: str, secret_name: str, credential
) -> list[ValidationResult]:
    if not vault_url.startswith("https://"):
        return [ValidationResult("KeyVault URL", "fail", "Vault URL must use HTTPS")]

    try:
        client = SecretClient(vault_url=vault_url, credential=credential)
    except Exception as e:
        return [ValidationResult("KeyVault accessible", "fail", str(e))]

    try:
        secret = client.get_secret(secret_name)
        results = [ValidationResult("Secret exists", "pass")]
    except Exception as e:
        return [
            ValidationResult("Secret exists", "fail", str(e)),
            ValidationResult("Secret enabled", "error", "Cannot check  secret not found"),
        ]

    enabled = secret.properties.enabled
    if enabled is False:
        results.append(ValidationResult("Secret enabled", "fail", "Secret is disabled"))
    else:
        results.append(ValidationResult("Secret enabled", "pass"))

    expires = secret.properties.expires_on
    if expires:
        now = datetime.now(timezone.utc)
        if expires < now:
            results.append(
                ValidationResult("Secret expiry", "fail", f"Expired: {expires.isoformat()}")
            )
        else:
            remaining = expires - now
            if remaining.days < 30:
                results.append(
                    ValidationResult(
                        "Secret expiry", "warn", f"Expires soon: {expires.isoformat()} ({remaining.days} days)"
                    )
                )
            else:
                results.append(
                    ValidationResult("Secret expiry", "pass", f"Expires: {expires.isoformat()}")
                )
    else:
        results.append(ValidationResult("Secret expiry", "warn", "No expiry date set"))

    return results
