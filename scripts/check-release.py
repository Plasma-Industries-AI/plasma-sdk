import argparse
import json
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def release_urls(root, tag):
    if not re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag):
        raise ValueError(f"Expected a vMAJOR.MINOR.PATCH tag, got {tag!r}")

    version = tag[1:]
    dotnet = ET.parse(root / "dotnet/helpers/Plasma.Sdk.csproj")
    python = tomllib.loads((root / "python/pyproject.toml").read_text())["project"]
    npm = json.loads((root / "typescript/package.json").read_text())
    for registry, actual in (
        ("NuGet", dotnet.findtext("./PropertyGroup/PackageVersion")),
        ("PyPI", python.get("version")),
        ("npm", npm.get("version")),
    ):
        if actual != version:
            raise ValueError(f"{registry} package version {actual!r} does not match tag {tag}")

    nuget_id = quote(dotnet.findtext("./PropertyGroup/PackageId").lower(), safe="")
    pypi_id = quote(python["name"], safe="")
    npm_id = quote(npm["name"], safe="@")
    return {
        "NuGet": f"https://api.nuget.org/v3-flatcontainer/{nuget_id}/{version}/{nuget_id}.{version}.nupkg",
        "PyPI": f"https://pypi.org/pypi/{pypi_id}/{version}/json",
        "npm": f"https://registry.npmjs.org/{npm_id}/{version}",
    }


def check_unpublished(urls):
    for registry, url in urls.items():
        try:
            with urlopen(Request(url, headers={"Cache-Control": "no-cache"}), timeout=30):
                raise ValueError(f"{registry} already has this version")
        except HTTPError as error:
            error.close()
            if error.code != 404:
                raise ValueError(f"{registry} version check failed: HTTP {error.code}") from error
        except (URLError, TimeoutError) as error:
            raise ValueError(f"{registry} version check failed: {error}") from error


def main():
    parser = argparse.ArgumentParser(description="Validate an SDK release tag and registry versions")
    parser.add_argument("tag")
    args = parser.parse_args()
    try:
        check_unpublished(release_urls(Path(__file__).resolve().parents[1], args.tag))
    except ValueError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
