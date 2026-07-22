import os
from unittest.mock import patch

from kubework.auth.identity import _is_placeholder


def test_placeholder_none():
    assert _is_placeholder(None)


def test_placeholder_empty():
    assert _is_placeholder("")


def test_placeholder_your_prefix():
    assert _is_placeholder("your-client-id")
    assert _is_placeholder("Your-Tenant")


def test_placeholder_xxxx():
    assert _is_placeholder("xxxx")
    assert _is_placeholder("XXXX")


def test_placeholder_changeme():
    assert _is_placeholder("changeme")
    assert _is_placeholder("CHANGEME123")


def test_placeholder_placeholder():
    assert _is_placeholder("placeholder")


def test_valid_uuid_not_placeholder():
    assert not _is_placeholder("00000000-0000-0000-0000-000000000000")


def test_valid_client_id_not_placeholder():
    assert not _is_placeholder("abc123def")


@patch.dict(os.environ, {}, clear=True)
def test_credential_no_msi_no_sp():
    from kubework.auth.identity import get_credential
    from azure.identity import ChainedTokenCredential, AzureCliCredential

    cred = get_credential()
    assert isinstance(cred, ChainedTokenCredential)
    # Should have exactly AzureCliCredential (no MSI, no SP)
    assert len(cred.credentials) == 1
    assert isinstance(cred.credentials[0], AzureCliCredential)


@patch.dict(os.environ, {"IDENTITY_ENDPOINT": "http://localhost"}, clear=True)
def test_credential_with_msi():
    from kubework.auth.identity import get_credential
    from azure.identity import ChainedTokenCredential, ManagedIdentityCredential

    cred = get_credential()
    assert isinstance(cred, ChainedTokenCredential)
    assert isinstance(cred.credentials[0], ManagedIdentityCredential)
