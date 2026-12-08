import json
import re
import sys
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
DESERIALIZER = re.compile(
    r"^export function deserializeInto(?P<model>\w+)\([^\n]+\{\n(?P<body>.*?)^}",
    re.MULTILINE | re.DOTALL,
)
SERIALIZER = re.compile(
    r"^export function serialize(?P<model>\w+)\([^\n]+\{\n(?P<body>.*?)^}",
    re.MULTILINE | re.DOTALL,
)
SERIALIZED_FIELD = re.compile(
    rf'writer\.write(?:ObjectValue|CollectionOfObjectValues)<[^>\n]+>\((?P<field>{STRING}), '
    r"\w+\.\w+, serialize(?P<union>\w+)\);"
)
FIELD = re.compile(
    rf'^        (?P<field>{STRING}): n => {{ \w+\.\w+ = (?P<reader>n\.get[^;]+); }},$',
    re.MULTILINE,
)
IMPORT = re.compile(r"^import \{ (?P<names>[^\n]+) \} from '(?P<module>\.[^']+)'", re.MULTILINE)
METADATA_FACTORY = re.compile(r"^\s+responseBodyFactory: +create(\w+)FromDiscriminatorValue,", re.MULTILINE)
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


def rewrite_readers(source: str, factories: dict[str, Signature], pointers: dict[Signature, str]) -> str:
    bindings = {
        (serializer["model"], field["field"]): field["union"]
        for serializer in SERIALIZER.finditer(source)
        for field in SERIALIZED_FIELD.finditer(serializer["body"])
    }

    def rewrite_deserializer(deserializer: re.Match[str]) -> str:
        def rewrite_field(field: re.Match[str]) -> str:
            calls = field["reader"].split(" ?? ")
            if len(calls) == 1:
                return field[0]

            union = bindings.get((deserializer["model"], field["field"]))
            signature = factories.get(union) if union else None
            if signature is None:
                return field[0]

            parsed = [MEMBER.fullmatch(call) for call in calls]
            readers = {call["reader"] for call in parsed if call}
            members = {member for _, member in signature[1]}
            actual_members = {call["type"] for call in parsed if call}
            if None in parsed or len(readers) != 1 or actual_members != members or len(calls) != len(members):
                raise ValueError(f"{pointers[signature]}: Kiota member-factory chain disagrees with {union}")
            reader = readers.pop()
            replacement = f"n.{reader}<{union}>(create{union}FromDiscriminatorValue)"
            start, end = field.span("reader")
            return field[0][:start - field.start()] + replacement + field[0][end - field.start():]

        body = deserializer["body"]
        return deserializer[0].replace(body, FIELD.sub(rewrite_field, body), 1)

    return DESERIALIZER.sub(rewrite_deserializer, source)


def factory_calls(source: str) -> set[str]:
    readers = (MEMBER.fullmatch(field["reader"]) for field in FIELD.finditer(source))
    return {reader["type"] for reader in readers if reader} | set(METADATA_FACTORY.findall(source))


def resolve_calls(path: Path, source: str, local_factories: dict[str, Signature]) -> set[tuple[Path, str]]:
    called = factory_calls(source)
    resolved = {(path, name) for name in called & local_factories.keys()}
    for statement in IMPORT.finditer(source):
        if not statement["module"].endswith(".js"):
            continue
        imported_path = (path.parent / statement["module"]).with_suffix(".ts").resolve()
        imported_names = set(statement["names"].split(", "))
        resolved.update(
            (imported_path, name)
            for name in called
            if f"create{name}FromDiscriminatorValue" in imported_names
        )
    return resolved


def main() -> None:
    output, spec_path = map(Path, sys.argv[1:])
    pointers = {}
    for pointer, schema, discriminator in discriminators(json.loads(spec_path.read_text())):
        pointers.setdefault(signature_for(schema, discriminator), pointer)
    if not pointers:
        return

    sources = {path: path.read_text() for path in sorted(output.resolve().rglob("*.ts"))}
    factories = {
        path: {name: signature for signature, name in generated_factories(source) if signature in pointers}
        for path, source in sources.items()
    }
    found = {signature for local in factories.values() for signature in local.values()}
    for signature, pointer in pointers.items():
        if signature not in found:
            raise ValueError(f"{pointer}: no matching Kiota discriminator factory")

    updated = {path: rewrite_readers(source, factories[path], pointers) for path, source in sources.items()}
    called = set().union(*(resolve_calls(path, source, factories[path]) for path, source in updated.items()))
    for path, local in factories.items():
        for union, signature in local.items():
            if (path, union) not in called:
                raise ValueError(f"{pointers[signature]}: no matching Kiota reader for {union} in {path}")

    for path, source in updated.items():
        if source != sources[path]:
            path.write_text(source)


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from error
