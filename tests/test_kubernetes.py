import tempfile
from pathlib import Path

from kubework.kubernetes import validate_manifest


def test_file_not_found():
    results = validate_manifest("/nonexistent/deploy.yaml")
    assert results[0].status == "fail"
    assert "not found" in results[0].message


def test_invalid_yaml():
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("{{{invalid yaml")
        path = f.name

    try:
        results = validate_manifest(path)
        assert results[0].status == "fail"
        assert "Invalid YAML" in results[0].message
    finally:
        Path(path).unlink()


def test_valid_deployment():
    yaml_content = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  template:
    spec:
      containers:
        - name: app
          image: myapp:1.0
          resources:
            limits:
              cpu: "500m"
          livenessProbe:
            httpGet:
              path: /health
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write(yaml_content)
        path = f.name

    try:
        results = validate_manifest(path)
        statuses = {r.check_name: r.status for r in results}
        assert statuses.get("Valid YAML") == "pass"
        assert statuses.get("apiVersion present") == "pass"
        assert statuses.get("kind present") == "pass"
        assert statuses.get("metadata.name present") == "pass"
        assert statuses.get("spec present") == "pass"
        assert statuses.get("Containers defined") == "pass"
    finally:
        Path(path).unlink()


def test_image_latest_warns():
    yaml_content = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
spec:
  template:
    spec:
      containers:
        - name: app
          image: myapp:latest
    """
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write(yaml_content)
        path = f.name

    try:
        results = validate_manifest(path)
        image_results = [r for r in results if "Image tag" in r.check_name]
        assert image_results
        assert image_results[0].status == "warn"
    finally:
        Path(path).unlink()
