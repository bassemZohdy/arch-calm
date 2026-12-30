"""Check the repository's CALM 1.4 standards and their local example bindings."""
import json
import sys
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource


ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT.parent / "decorators"
META = "https://calm.finos.org/release/1.4/meta/"


def read(path):
    return json.loads(path.read_text())


def check(meta):
    registry = Registry().with_resources(
        (schema["$id"], Resource.from_contents(schema))
        for schema in map(read, meta.glob("*.json"))
    )

    def validator(schema):
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())

    architecture = EXAMPLES / "examples/cache-aside.architecture.json"
    flow = EXAMPLES / "examples/cache-miss.flow.json"
    model = read(architecture)
    journey = read(flow)
    validator({"$ref": META + "core.json"}).validate(model)
    validator({"$ref": META + "flow.json"}).validate(journey)
    if (flow.parent / journey["architecture-url"]).resolve() != architecture:
        raise ValueError("Flow targets a different architecture")
    edges = {edge["unique-id"] for edge in model["relationships"]}
    for step in journey["transitions"]:
        if step["relationship-unique-id"] not in edges:
            raise ValueError(f"Unknown transition: {step}")

    used = set()
    for path in ROOT.glob("*/*.standard.json"):
        schema = read(path)
        key, = schema["required"]
        kind = schema["allOf"][0]["$ref"].split("/")[-1]
        instances = [item for item in model[kind + "s"] if key in item]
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
        architecture: ("architecture", edges | {node["unique-id"] for node in model["nodes"]}),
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
        if control and not list((ROOT.parent / "controls").rglob(f"{control.lower()}.requirement.json")):
            raise ValueError(f"Unknown control: {control}")
        for invalid in ({"type": "wrong-type"}, {"data": {"unexpected": True}}, {"applies-to": []}):
            if rule.is_valid({**instance, **invalid}):
                raise ValueError(f"{path.name} accepted {invalid}")
        used.add(schema_path)
    if used != set(ROOT.rglob("*.standard.json")):
        raise ValueError("Example coverage does not match the standards catalog")
    print(f"Verified {len(used)} standards, {len(ids)} decorators and their example targets.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
