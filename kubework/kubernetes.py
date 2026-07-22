import yaml

from kubework.models import ValidationResult


def _check_container(container):
    results = []

    image = container.get("image", "")
    container_name = container.get("name", "unknown")

    if "latest" in image:
        results.append(
            ValidationResult(f"Image tag ({image})", "warn", "Using 'latest' tag is not recommended")
        )
    else:
        results.append(ValidationResult(f"Image tag ({image})", "pass"))

    resources = container.get("resources")
    if resources and (resources.get("limits") or resources.get("requests")):
        results.append(ValidationResult(f"Resource limits ({container_name})", "pass"))
    else:
        results.append(
            ValidationResult(f"Resource limits ({container_name})", "warn", "No resource limits set")
        )

    probes = []
    if container.get("livenessProbe"):
        probes.append("liveness")
    if container.get("readinessProbe"):
        probes.append("readiness")

    if probes:
        results.append(
            ValidationResult(
                f"Probes ({container_name})", "pass", f"Configured: {', '.join(probes)}"
            )
        )
    else:
        results.append(
            ValidationResult(
                f"Probes ({container_name})", "warn", "No liveness or readiness probes configured"
            )
        )

    return results


def validate_manifest(path: str) -> list[ValidationResult]:
    try:
        with open(path) as f:
            data = yaml.safe_load(f)
        results = [ValidationResult("Valid YAML", "pass")]
    except FileNotFoundError:
        return [ValidationResult("Valid YAML", "fail", f"File not found: {path}")]
    except yaml.YAMLError as e:
        return [ValidationResult("Valid YAML", "fail", f"Invalid YAML: {e}")]

    if not isinstance(data, dict):
        return [ValidationResult("Valid YAML", "fail", "YAML root is not a mapping")]

    fields = [
        ("apiVersion", "apiVersion present"),
        ("kind", "kind present"),
    ]
    for key, label in fields:
        if data.get(key):
            results.append(ValidationResult(label, "pass"))
        else:
            results.append(ValidationResult(label, "fail", f"Missing {key}"))

    meta_name = data.get("metadata", {}).get("name")
    if meta_name:
        results.append(ValidationResult("metadata.name present", "pass"))
    else:
        results.append(ValidationResult("metadata.name present", "fail", "Missing metadata.name"))

    spec = data.get("spec")
    if spec:
        results.append(ValidationResult("spec present", "pass"))
    else:
        results.append(ValidationResult("spec present", "fail", "Missing spec"))
        return results

    kind = data.get("kind", "")
    if kind.lower() != "deployment":
        return results

    containers = (
        spec.get("template", {}).get("spec", {}).get("containers", [])
    )

    if containers:
        results.append(ValidationResult("Containers defined", "pass"))
    else:
        results.append(ValidationResult("Containers defined", "fail", "No containers found"))
        return results

    for container in containers:
        results.extend(_check_container(container))

    return results


def validate_live_deployments(namespace: str = "default") -> list[ValidationResult]:
    try:
        import kubernetes
    except ImportError:
        return [ValidationResult("Connect to cluster", "error", "kubernetes package not installed")]
    try:
        kubernetes.config.load_kube_config()
        apps_v1 = kubernetes.client.AppsV1Api()
        deployments = apps_v1.list_namespaced_deployment(namespace=namespace)
        results = [
            ValidationResult(
                "Connect to cluster", "pass", f"Connected to {kubernetes.config.list_kube_config_contexts()[1]['context']['cluster']}"
            )
        ]
    except Exception as e:
        return [ValidationResult("Connect to cluster", "fail", str(e))]

    if not deployments.items:
        results.append(ValidationResult("Deployments found", "pass", "No deployments in namespace"))
        return results

    results.append(ValidationResult("Deployments found", "pass", f"Found {len(deployments.items)} deployment(s)"))

    for dep in deployments.items:
        name = dep.metadata.name
        ready = dep.status.ready_replicas or 0
        desired = dep.spec.replicas or 0
        if ready == desired and desired > 0:
            results.append(ValidationResult(f"  {name} replicas", "pass", f"{ready}/{desired} ready"))
        else:
            results.append(ValidationResult(f"  {name} replicas", "warn", f"{ready}/{desired} ready"))

        containers = dep.spec.template.spec.containers
        for c in containers:
            if "latest" in c.image:
                results.append(ValidationResult(f"  {name}/{c.name} image tag", "warn", f"{c.image} uses 'latest'"))
            if not c.resources or not (c.resources.limits or c.resources.requests):
                results.append(ValidationResult(f"  {name}/{c.name} resources", "warn", "No resource limits set"))
            if not c.liveness_probe and not c.readiness_probe:
                results.append(ValidationResult(f"  {name}/{c.name} probes", "warn", "No probes configured"))

    return results
