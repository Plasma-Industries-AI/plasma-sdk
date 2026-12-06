import argparse
import json
import re
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


def package_metadata(root):
    dotnet = ET.parse(root / "dotnet/helpers/Plasma.Sdk.csproj")
    python = tomllib.loads((root / "python/pyproject.toml").read_text())["project"]
    npm = json.loads((root / "typescript/package.json").read_text())
    return {
        "NuGet": (dotnet.findtext("./PropertyGroup/PackageId"), dotnet.findtext("./PropertyGroup/PackageVersion")),
        "PyPI": (python["name"], python.get("version")),
        "npm": (npm["name"], npm.get("version")),
    }


def check_versions(packages, expected_version, source):
    for registry, (_, actual) in packages.items():
        if not isinstance(actual, str) or not actual or actual != expected_version:
            raise ValueError(f"{registry} package version {actual!r} does not match {source}")


def release_urls(root, tag):
    if not re.fullmatch(r"v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", tag):
        raise ValueError(f"Expected a vMAJOR.MINOR.PATCH tag, got {tag!r}")

    version = tag[1:]
    packages = package_metadata(root)
    check_versions(packages, version, f"tag {tag}")
    nuget_id = quote(packages["NuGet"][0].lower(), safe="")
    pypi_id = quote(packages["PyPI"][0], safe="")
    npm_id = quote(packages["npm"][0], safe="@")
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
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true", help="Check that the three package versions match")
    mode.add_argument("tag", nargs="?", help="Check a release tag and query the public registries")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.offline:
            packages = package_metadata(root)
            version = packages["NuGet"][1]
            check_versions(packages, version, f"NuGet version {version!r}")
        else:
            check_unpublished(release_urls(root, args.tag))
    except ValueError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
