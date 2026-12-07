import json
import re
import sys
from pathlib import Path


def use_union_factory(path: Path, field: str, target: str, reader: str, union: str) -> None:
    source = path.read_text()
    factory = f"create{union}FromDiscriminatorValue"
    assignment = f'        "{field}": n => {{ {target} = '
    replacement = f"{assignment}n.{reader}<{union}>({factory}); }},"
    if f"export function {factory}(" not in source or f"export type {union} =" not in source:
        raise SystemExit(f"{path}: expected Kiota discriminator factory and union {union}")

    member_reader = rf"n\.{reader}<(\w+)>\(create\1FromDiscriminatorValue\)"
    chain = rf"{member_reader}(?: \?\? n\.{reader}<\w+>\(create\w+FromDiscriminatorValue\))+"
    pattern = rf"^{re.escape(assignment)}{chain}; \}},$"
    updated, count = re.subn(pattern, lambda _: replacement, source, flags=re.MULTILINE)
    if count != 1:
        raise SystemExit(f"{path}: expected one Kiota member-factory chain for {field}; check generator output")
    path.write_text(updated)


output = Path(sys.argv[1])
spec = json.loads(Path(sys.argv[2]).read_text())
report = spec["paths"].get("/v1/import-jobs/{id}/report")
if report is None:
    sys.exit(0)

response = report["get"]["responses"]["200"]["content"]["application/json"]["schema"]
rows = response["properties"]["data"]["items"]
missing_in_source = spec.get("components", {}).get("schemas", {}).get("ReconciliationDifferenceMissingInSource", {})
retirement = missing_in_source.get("properties", {}).get("retirement", {})
if "discriminator" in rows:
    use_union_factory(
        output / "v1/importJobs/item/report/index.ts",
        "data",
        "reportGetResponse.data",
        "getCollectionOfObjectValues",
        "ReportGetResponse_data",
    )
if "discriminator" in retirement:
    use_union_factory(
        output / "models/index.ts",
        "retirement",
        "reconciliationDifferenceMissingInSource.retirement",
        "getObjectValue",
        "ReconciliationDifferenceMissingInSource_retirement",
    )
