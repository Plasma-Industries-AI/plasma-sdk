import json
import re
import sys
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path


STRING = r'"(?:[^"\\]|\\.)*"'
FACTORY = re.compile(
    r"^export function create(?P<union>\w+)FromDiscriminatorValue\([^\n]+\{\n"
    rf"    const mappingValueNode = parseNode\?\.getChildNode\((?P<property>{STRING})\);\n"
    r"(?P<body>.*?)^}",
    re.MULTILINE | re.DOTALL,
)
CASE = re.compile(rf"^\s+case ({STRING}):\n\s+return deserializeInto(\w+);", re.MULTILINE)
MEMBER = re.compile(
    r"n\.(?P<reader>getObjectValue|getCollectionOfObjectValues)"
    r"<(?P<type>\w+)>\(create(?P=type)FromDiscriminatorValue\)"
)
Signature = tuple[str, frozenset[tuple[str, str]]]


def discriminators(node: object, pointer: str = "#") -> Iterator[tuple[str, dict, dict]]:
    if isinstance(node, dict):
        discriminator = node.get("discriminator")
        if isinstance(discriminator, dict) and "propertyName" in discriminator:
            yield f"{pointer}/discriminator", node, discriminator
        for key, value in node.items():
            token = key.replace("~", "~0").replace("/", "~1")
            yield from discriminators(value, f"{pointer}/{token}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from discriminators(value, f"{pointer}/{index}")


def component_name(ref: str) -> str:
    return ref.removeprefix("#/components/schemas/").replace("~1", "/").replace("~0", "~")


def signature_for(schema: dict, discriminator: dict) -> Signature:
    mapping = discriminator.get("mapping")
    if mapping is None:
        refs = [member["$ref"] for member in schema.get("oneOf", []) if "$ref" in member]
        mapping = {component_name(ref): ref for ref in refs}
    return discriminator["propertyName"], frozenset((tag, component_name(ref)) for tag, ref in mapping.items())


def generated_factories(source: str) -> Iterator[tuple[Signature, str]]:
    for factory in FACTORY.finditer(source):
        cases = frozenset((json.loads(tag), member) for tag, member in CASE.findall(factory["body"]))
        if cases:
            yield (json.loads(factory["property"]), cases), factory["union"]


def rewrite_union(source: str, union: str, members: set[str], pointer: str) -> str:
    owner, _, property_name = union.rpartition("_")
    if not owner:
        raise ValueError(f"{pointer}: cannot identify the Kiota property for {union}")
    target = f"{owner[0].lower()}{owner[1:]}.{property_name}"
    assignment = re.compile(
        rf'^        {STRING}: n => {{ {re.escape(target)} = (?P<chain>[^;]+); }},$',
        re.MULTILINE,
    )
    matches = list(assignment.finditer(source))
    if len(matches) != 1 or f"export type {union} =" not in source:
        raise ValueError(f"{pointer}: expected one Kiota field reader for {target}")

    match = matches[0]
    calls = [MEMBER.fullmatch(call) for call in match["chain"].split(" ?? ")]
    if any(call is None for call in calls):
        raise ValueError(f"{pointer}: expected a Kiota member-factory chain for {target}")
    readers = {call["reader"] for call in calls}
    if len(readers) != 1 or {call["type"] for call in calls} != members or len(calls) != len(members):
        raise ValueError(f"{pointer}: Kiota member-factory chain disagrees with the mapping for {target}")

    reader = readers.pop()
    call = f"n.{reader}<{union}>(create{union}FromDiscriminatorValue)"
    return source[:match.start("chain")] + call + source[match.end("chain"):]


def main() -> None:
    output, spec_path = map(Path, sys.argv[1:])
    schemas = list(discriminators(json.loads(spec_path.read_text())))
    if not schemas:
        return

    sources = {path: path.read_text() for path in sorted(output.rglob("*.ts"))}
    factories = defaultdict(list)
    for path, source in sources.items():
        for signature, union in generated_factories(source):
            factories[signature].append((path, union))

    updated = {}
    for pointer, schema, discriminator in schemas:
        signature = signature_for(schema, discriminator)
        candidates = factories[signature]
        if len(candidates) != 1:
            raise ValueError(f"{pointer}: expected one matching Kiota discriminator factory, found {len(candidates)}")
        path, union = candidates[0]
        members = {member for _, member in signature[1]}
        updated[path] = rewrite_union(updated.get(path, sources[path]), union, members, pointer)

    for path, source in updated.items():
        path.write_text(source)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from error
