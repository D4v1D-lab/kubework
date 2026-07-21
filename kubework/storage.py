from azure.mgmt.storage import StorageManagementClient

from kubework.models import ValidationResult


def validate_storage(
    name: str, rg: str, credential, subscription_id: str
) -> list[ValidationResult]:
    try:
        client = StorageManagementClient(credential, subscription_id)
        account = client.storage_accounts.get_properties(rg, name)
        results = [ValidationResult("Account exists", "pass")]
    except Exception as e:
        return [ValidationResult("Account exists", "fail", str(e))]

    if account.encryption and account.encryption.services:
        blob = account.encryption.services.blob
        if blob and blob.enabled:
            results.append(ValidationResult("Encryption enabled", "pass"))
        else:
            results.append(
                ValidationResult("Encryption enabled", "fail", "Blob encryption not enabled")
            )
    else:
        results.append(
            ValidationResult("Encryption enabled", "fail", "No encryption configuration")
        )

    if account.network_rule_set:
        results.append(ValidationResult("Network rules configured", "pass"))
    else:
        results.append(
            ValidationResult(
                "Network rules configured", "warn", "No network restrictions found"
            )
        )

    tls = getattr(account, "minimum_tls_version", None)
    if tls and tls >= "TLS1_2":
        results.append(ValidationResult("Minimum TLS version", "pass"))
    else:
        results.append(
            ValidationResult(
                "Minimum TLS version", "warn", f"TLS version: {tls or 'not set'}"
            )
        )

    public_access = getattr(account, "allow_blob_public_access", None)
    if not public_access:
        results.append(ValidationResult("Blob public access blocked", "pass"))
    else:
        results.append(
            ValidationResult(
                "Blob public access blocked", "warn", "Blob public access is allowed"
            )
        )

    return results
