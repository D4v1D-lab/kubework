import tempfile
from pathlib import Path

from kubework.helm import validate_chart


def test_missing_chart_dir():
    results = validate_chart("/nonexistent/chart")
    assert results[0].status == "fail"


def test_valid_chart():
    with tempfile.TemporaryDirectory() as tmp:
        chart_yaml = Path(tmp) / "Chart.yaml"
        chart_yaml.write_text("name: my-chart\nversion: 1.0.0\napiVersion: v2\n")
        (Path(tmp) / "templates").mkdir()
        (Path(tmp) / "values.yaml").write_text("key: value\n")

        results = validate_chart(tmp)
        statuses = {r.check_name: r.status for r in results}
        assert statuses.get("Chart.yaml valid YAML") == "pass"
        assert statuses.get("Chart name present") == "pass"
        assert statuses.get("Chart version present") == "pass"
        assert statuses.get("API version present") == "pass"
        assert statuses.get("templates/ directory") == "pass"
        assert statuses.get("values.yaml exists") == "pass"


def test_missing_templates():
    with tempfile.TemporaryDirectory() as tmp:
        chart_yaml = Path(tmp) / "Chart.yaml"
        chart_yaml.write_text("name: my-chart\nversion: 1.0.0\napiVersion: v2\n")

        results = validate_chart(tmp)
        statuses = {r.check_name: r.status for r in results}
        assert statuses.get("templates/ directory") == "fail"
