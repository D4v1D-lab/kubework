import os
from unittest.mock import patch

from kubework.env import resolve_subscription


@patch("kubework.env._pick_from_environments")
def test_resolve_uses_congaops(mock_pick):
    with patch.dict(os.environ, {"KUBEWORK_ENVIRONMENT": "dev:sub1"}):
        resolve_subscription()
        mock_pick.assert_called_once_with("dev:sub1")


@patch.dict(os.environ, {"AZURE_SUBSCRIPTION_ID": "my-sub"}, clear=True)
def test_resolve_falls_back_to_sub_id():
    assert resolve_subscription() == "my-sub"


@patch.dict(os.environ, {}, clear=True)
def test_resolve_returns_none_when_not_set():
    assert resolve_subscription() is None


def test_pick_single_env():
    from kubework.env import _pick_from_environments
    result = _pick_from_environments("dev:my-sub")
    assert result == "my-sub"


def test_pick_empty():
    from kubework.env import _pick_from_environments
    assert _pick_from_environments("") is None
