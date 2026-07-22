import os
import re
from azure.identity import (
    ChainedTokenCredential,
    ManagedIdentityCredential,
    ClientSecretCredential,
    AzureCliCredential,
)

_PLACEHOLDER_PATTERNS = [
    re.compile(r"^your[-_]", re.IGNORECASE),
    re.compile(r"^xxxx", re.IGNORECASE),
    re.compile(r"^\{?[#].*\}?$"),
    re.compile(r"changeme", re.IGNORECASE),
    re.compile(r"placeholder", re.IGNORECASE),
    re.compile(r"^\s*$"),
]


def _is_placeholder(val: str | None) -> bool:
    if not val:
        return True
    return any(p.search(val) for p in _PLACEHOLDER_PATTERNS)


def get_credential():
    credentials = []

    if os.environ.get("IDENTITY_ENDPOINT"):
        credentials.append(ManagedIdentityCredential())

    tenant_id = os.environ.get("AZURE_TENANT_ID")
    client_id = os.environ.get("AZURE_CLIENT_ID")
    client_secret = os.environ.get("AZURE_CLIENT_SECRET")

    if all(not _is_placeholder(v) for v in (tenant_id, client_id, client_secret)):
        credentials.append(
            ClientSecretCredential(tenant_id, client_id, client_secret)
        )

    credentials.append(AzureCliCredential())
    return ChainedTokenCredential(*credentials)
