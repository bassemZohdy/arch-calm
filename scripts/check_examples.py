"""Check that every schema in the catalog accepts conforming data and rejects broken data."""
import json
import sys
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parent.parent
STANDARDS = ROOT / "standards"
EXAMPLES = ROOT / "decorators"
META = "https://calm.finos.org/release/1.4/meta/"


def read(path):
    return json.loads(path.read_text())


def sample(schema):
    """Build a minimal instance from the constants, defaults and types used in this catalog."""
    if "const" in schema:
        return deepcopy(schema["const"])
    if "default" in schema:
        return deepcopy(schema["default"])
    if "prefixItems" in schema:
        return [sample(item) for item in schema["prefixItems"]]
    if "properties" in schema:
        return {key: sample(schema["properties"][key]) for key in schema["required"]}
    return {"string": "example", "integer": schema.get("minimum")}[schema["type"]]


def require_rejection(rule, cases, name):
    for label, instance in cases.items():
        if rule.is_valid(instance):
            raise ValueError(f"{name} accepted {label}")


def check_controls(validator):
    paths = sorted((ROOT / "controls").rglob("*.requirement.json"))
    for path in paths:
        schema = read(path)
        rule = validator(schema)
        config = sample(schema)
        rule.validate(config)
        cases = {f"missing {key}": {k: v for k, v in config.items() if k != key} for key in config}
        cases["changed ID"] = {**config, "control-id": "XXX-000"}
        cases["blank owner"] = {**config, "owner": " "}
        cases["unknown field"] = {**config, "unexpected": True}
        for key in config["evidence"]:
            partial = {k: v for k, v in config["evidence"].items() if k != key}
            cases[f"missing evidence {key}"] = {**config, "evidence": partial}
        require_rejection(rule, cases, path.name)
    return len(paths)


def check_patterns(validator):
    paths = sorted((ROOT / "patterns").rglob("*.pattern.json"))
    for path in paths:
        schema = read(path)
        # The CALM dialect adds vocabularies; the constraints used here are plain Draft 2020-12.
        rule = validator({key: value for key, value in schema.items() if key != "$schema"})
        model = sample(schema)
        rule.validate(model)
        nodes = [node["unique-id"] for node in model["nodes"]]
        edges = [edge["unique-id"] for edge in model["relationships"]]
        if len({*nodes, *edges}) != len(nodes) + len(edges):
            raise ValueError(f"{path.name} repeats an identifier")
        connected = set()
        for edge in model["relationships"]:
            ends = edge["relationship-type"]["connects"]
            pair = ends["source"]["node"], ends["destination"]["node"]
            if edge["unique-id"] != "-to-".join(pair):
                raise ValueError(f"{path.name}: {edge['unique-id']} does not match its endpoints")
            connected.update(pair)
        if connected != set(nodes):
            raise ValueError(f"{path.name} has unknown or unconnected roles")
        renamed = deepcopy(model)
        for item in renamed["nodes"] + renamed["relationships"]:
            item.update({key: "Renamed" for key in ("name", "description") if key in item})
        rule.validate(renamed)
        retyped = deepcopy(model)
        retyped["nodes"][0]["node-type"] = "network"
        redirected = deepcopy(model)
        redirected["relationships"][0]["relationship-type"]["connects"]["destination"]["node"] = "other"
        require_rejection(rule, {
            "a missing role": {**model, "nodes": model["nodes"][:-1]},
            "an extra role": {**model, "nodes": [*model["nodes"], model["nodes"][0]]},
            "a missing connection": {**model, "relationships": model["relationships"][:-1]},
            "a redirected connection": redirected,
            "a changed type": retyped,
        }, path.name)
    return len(paths)


def check_attachments(validator, path, model):
    """Validate inline control configurations, which the CALM schema leaves open."""
    count = 0
    for item in (model, *model["nodes"], *model["relationships"]):
        for control in item.get("controls", {}).values():
            for requirement in control["requirements"]:
                schema = read((path.parent / requirement["requirement-url"]).resolve())
                validator(schema).validate(requirement["config"])
                count += 1
    return count


def check(meta):
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in map(read, meta.glob("*.json"))
    )

    def validator(schema):
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())

    controls = check_controls(validator)
    patterns = check_patterns(validator)

    models = {path: read(path) for path in sorted(EXAMPLES.glob("examples/*.architecture.json"))}
    attached = 0
    for path, model in models.items():
        validator({"$ref": META + "core.json"}).validate(model)
        attached += check_attachments(validator, path, model)
    if not attached:
        raise ValueError("No example attaches a control")
    architecture = EXAMPLES / "examples/cache-aside.architecture.json"
    flow = EXAMPLES / "examples/cache-miss.flow.json"
    journey = read(flow)
    validator({"$ref": META + "flow.json"}).validate(journey)
    if (flow.parent / journey["architecture-url"]).resolve() != architecture:
        raise ValueError("Flow targets a different architecture")
    edges = {edge["unique-id"] for edge in models[architecture]["relationships"]}
    for step in journey["transitions"]:
        if step["relationship-unique-id"] not in edges:
            raise ValueError(f"Unknown transition: {step}")

    used = set()
    for path in STANDARDS.glob("*/*.standard.json"):
        schema = read(path)
        key, = schema["required"]
        kind = schema["allOf"][0]["$ref"].split("/")[-1]
        instances = [item for model in models.values() for item in model[kind + "s"] if key in item]
        if not instances:
            raise ValueError(f"No example for {path.name}")
        rule = validator(schema)
        for item in instances:
            rule.validate(item)
            incomplete = deepcopy(item)
            field = schema["properties"][key]["required"][0]
            del incomplete[key][field]
            if rule.is_valid(incomplete):
                raise ValueError(f"{path.name} accepted missing {field}")
        used.add(path)

    targets = {
        **{path: ("architecture", {item["unique-id"] for item in model["nodes"] + model["relationships"]})
           for path, model in models.items()},
        flow: ("flow", {journey["unique-id"]}),
    }
    ids = set()
    for path in EXAMPLES.glob("*/*.decorator.json"):
        instance = read(path)
        schema_path = (path.parent / instance["$schema"]).resolve()
        rule = validator(read(schema_path))
        rule.validate(instance)
        if instance["unique-id"] in ids:
            raise ValueError(f"Duplicate decorator ID: {path.name}")
        ids.add(instance["unique-id"])
        for ref in instance["target"]:
            kind, available = targets[(path.parent / ref).resolve()]
            if [kind] != instance["target-type"] or not set(instance["applies-to"]) <= available:
                raise ValueError(f"Invalid decorator target: {path.name}")
        control = instance["data"].get("control-id")
        if control and not list((ROOT / "controls").rglob(f"{control.lower()}.requirement.json")):
            raise ValueError(f"Unknown control: {control}")
        for invalid in ({"type": "wrong-type"}, {"data": {"unexpected": True}}, {"applies-to": []}):
            if rule.is_valid({**instance, **invalid}):
                raise ValueError(f"{path.name} accepted {invalid}")
        used.add(schema_path)
    if used != set(STANDARDS.rglob("*.standard.json")):
        raise ValueError("Example coverage does not match the standards catalog")
    print(f"Verified {controls} controls, {patterns} patterns, {len(used)} standards, "
          f"{len(ids)} decorators and {attached} attached controls.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
