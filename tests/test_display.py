from kubework.display import mask_subscription


def test_mask_subscription_full():
    result = mask_subscription("00000000-0000-0000-0000-000000001234")
    assert result.endswith("1234")
    assert result.startswith("***")


def test_mask_subscription_short():
    result = mask_subscription("abc")
    assert "abc" in result
