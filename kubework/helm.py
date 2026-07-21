import os
import yaml

from kubework.models import ValidationResult


def validate_chart(path: str) -> list[ValidationResult]:
    chart_yaml = os.path.join(path, "Chart.yaml")
    if not os.path.exists(chart_yaml):
        return [ValidationResult("Chart.yaml exists", "fail", f"Not found: {chart_yaml}")]

    try:
        with open(chart_yaml) as f:
            chart = yaml.safe_load(f)
        results = [ValidationResult("Chart.yaml valid YAML", "pass")]
    except yaml.YAMLError as e:
        return [ValidationResult("Chart.yaml valid YAML", "fail", str(e))]

    if not isinstance(chart, dict):
        return [ValidationResult("Chart.yaml valid YAML", "fail", "Chart.yaml root is not a mapping")]

    for field, label in [("name", "Chart name"), ("version", "Chart version"), ("apiVersion", "API version")]:
        if chart.get(field):
            results.append(ValidationResult(f"{label} present", "pass"))
        else:
            results.append(ValidationResult(f"{label} present", "fail", f"Missing '{field}' in Chart.yaml"))

    templates_dir = os.path.join(path, "templates")
    if os.path.isdir(templates_dir):
        results.append(ValidationResult("templates/ directory", "pass"))
    else:
        results.append(ValidationResult("templates/ directory", "fail", "Missing templates/ directory"))

    values_yaml = os.path.join(path, "values.yaml")
    if os.path.exists(values_yaml):
        results.append(ValidationResult("values.yaml exists", "pass"))
    else:
        results.append(ValidationResult("values.yaml exists", "warn", "No values.yaml found"))

    return results
