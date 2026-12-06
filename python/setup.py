from setuptools import find_namespace_packages, setup

setup(
    package_dir={"plasma_sdk": "."},
    packages=[
        f"plasma_sdk.{package}"
        for package in find_namespace_packages(include=["helpers", "generated", "generated.*"])
    ],
)
