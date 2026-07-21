import os
from azure.identity import (
    ChainedTokenCredential,
    ManagedIdentityCredential,
    ClientSecretCredential,
    AzureCliCredential,
)


def get_credential():
    credentials = [ManagedIdentityCredential()]

    tenant_id = os.environ.get("AZURE_TENANT_ID")
    client_id = os.environ.get("AZURE_CLIENT_ID")
    client_secret = os.environ.get("AZURE_CLIENT_SECRET")

    if tenant_id and client_id and client_secret:
        credentials.append(
            ClientSecretCredential(tenant_id, client_id, client_secret)
        )

    credentials.append(AzureCliCredential())
    return ChainedTokenCredential(*credentials)
