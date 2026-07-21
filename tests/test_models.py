from kubework.models import ValidationResult


def test_defaults():
    result = ValidationResult(check_name="test", status="pass")
    assert result.check_name == "test"
    assert result.status == "pass"
    assert result.message == ""
    assert result.details is None


def test_full():
    result = ValidationResult(
        check_name="test",
        status="fail",
        message="something went wrong",
        details={"code": 500},
    )
    assert result.message == "something went wrong"
    assert result.details == {"code": 500}


def test_status_values():
    for status in ("pass", "fail", "warn", "error"):
        result = ValidationResult(check_name="x", status=status)
        assert result.status == status
