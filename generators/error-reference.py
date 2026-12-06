import argparse
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CATALOG = "x-plasma-error-codes"


def render_reference(spec):
    catalog = spec.get("components", {}).get(CATALOG)
    if not isinstance(catalog, list) or not catalog:
        raise ValueError(f"OpenAPI spec must supply a nonempty components.{CATALOG}")

    rows = {}
    for entry in catalog:
        if not isinstance(entry, dict):
            raise ValueError("Expected an object in the error catalog")
        code, status, message = (entry.get(field) for field in ("code", "status", "message"))
        if not isinstance(code, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", code):
            raise ValueError(f"Invalid error code {code!r}")
        if code in rows:
            raise ValueError(f"Duplicate error code {code}")
        if status != "4xx" and not (type(status) is int and 400 <= status < 600):
            raise ValueError(f"Invalid status for {code}: {status!r}")
        if not isinstance(message, str) or not message.strip() or message.splitlines() != [message]:
            raise ValueError(f"Expected a single-line message for {code}")
        escaped_message = message.replace("\\", "\\\\").replace("|", r"\|")
        rows[code] = f"| `{code}` | {status} | {escaped_message} |"

    return "\n".join([
        "# Public API v1 error codes",
        "",
        "Generated from the [v1 OpenAPI spec](../spec/openapi.v1.json).",
        "",
        "| Code | HTTP status | Message |",
        "| --- | --- | --- |",
        *(rows[code] for code in sorted(rows)),
        "",
    ])


def main():
    parser = argparse.ArgumentParser(description="Generate the public API error reference.")
    parser.add_argument("--spec", type=Path, default=ROOT / "spec/openapi.v1.json")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/error-codes.md")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    try:
        expected = render_reference(json.loads(args.spec.read_text(encoding="utf-8")))
        if args.check:
            if not args.output.is_file() or args.output.read_text(encoding="utf-8") != expected:
                parser.exit(1, "Error reference is out of date. Run python3 generators/error-reference.py.\n")
        else:
            args.output.write_text(expected, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
