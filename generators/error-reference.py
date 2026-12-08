import argparse
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CATALOG = "x-plasma-error-codes"
HTTP_ERROR_CLASSES = ("4xx", "5xx")
ERROR_CODE_PATTERN = re.compile(r"[a-z][a-z0-9_]*")


def display_status(entry: dict[str, object], code: str) -> str:
    status_class = entry.get("status_class")
    if "status_class" in entry and status_class not in HTTP_ERROR_CLASSES:
        raise ValueError(f"Invalid status_class for {code}: {status_class!r}")
    if "status" not in entry and status_class is not None:
        return str(status_class)
    status = entry.get("status")
    if type(status) is not int or not 400 <= status < 600:
        raise ValueError(f"Invalid status for {code}: {status!r}")
    return str(status)


def render_reference(spec: dict[str, object]) -> str:
    components = spec.get("components")
    catalog = components.get(CATALOG) if isinstance(components, dict) else None
    if not isinstance(catalog, list) or not catalog:
        raise ValueError(f"OpenAPI spec must supply a nonempty components.{CATALOG}")

    rows = {}
    for entry in catalog:
        if not isinstance(entry, dict):
            raise ValueError("Expected an object in the error catalog")
        code, message = entry.get("code"), entry.get("message")
        if not isinstance(code, str) or not ERROR_CODE_PATTERN.fullmatch(code):
            raise ValueError(f"Invalid error code {code!r}")
        if code in rows:
            raise ValueError(f"Duplicate error code {code}")
        status = display_status(entry, code)
        if not isinstance(message, str) or not message.strip() or message.splitlines() != [message]:
            raise ValueError(f"Expected a single-line message for {code}")
        escaped_message = message.replace("\\", "\\\\").replace("|", r"\|")
        rows[code] = f"| `{code}` | {status} | {escaped_message} |"

    return "\n".join([
        "# Public API v1 error codes",
        "",
        "Generated from the [v1 OpenAPI spec](../spec/openapi.v1.json).",
        "",
        "When a response has no Plasma error envelope, such as a redirect or a gateway HTML page, "
        "the SDK error code is empty. Python uses `None`, TypeScript uses `undefined`, "
        "and .NET uses `null`. "
        "Use the HTTP status to handle these responses.",
        "",
        "The table lists typical statuses and default messages. "
        "At runtime, `internal_error` can use any 5xx status except 503, "
        "`http_error` uses the HTTP reason phrase, and `payload_too_large` can name the route's body limit.",
        "",
        "| Code | HTTP status | Message |",
        "| --- | --- | --- |",
        *(rows[code] for code in sorted(rows)),
        "",
    ])


def main() -> None:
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
