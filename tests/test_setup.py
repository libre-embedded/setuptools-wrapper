"""
Test the 'setup' module.
"""

# built-in
import os
from sys import implementation, platform
import tempfile

# third-party
from packaging.requirements import InvalidRequirement
import pytest
import setuptools

# module under test
from setuptools_wrapper import DESCRIPTION, PKG_NAME, VERSION
from setuptools_wrapper.setup import PythonVersionCompare, process_requirements
from setuptools_wrapper.setup import setup as setup_fn


def test_version_compare():
    """Test Python version-string comparisons."""

    inst = PythonVersionCompare()

    assert inst > "2"
    assert inst == PythonVersionCompare()

    sample = PythonVersionCompare(3, 11, 4)

    assert sample < "4.0.0"
    assert sample <= "4.0.0"

    assert sample != "3.11.3"

    assert "3.10" < sample
    assert "3.10" <= sample


def test_process_requirements():
    """Test the 'process_requirements' method."""

    assert process_requirements(
        {"test", f"test2; sys_platform == '{platform}'; python_version > 1"}
    ) == {"test", "test2"}


def test_environment_markers():
    """Evaluate compound markers against the current interpreter."""

    requirements = {
        (
            f"keep[extra]>=1,<3; os_name == '{os.name}' "
            "and python_version ~= '3.0'"
        ),
        (
            f"skip; implementation_name != '{implementation.name}' "
            "or python_version < '3'"
        ),
    }
    assert process_requirements(requirements) == {"keep[extra]>=1,<3"}


def test_marker_semicolons():
    """Semicolons in a URL or quoted marker are part of the value."""

    url = "demo @ https://example.org/file;param=1"
    assert process_requirements({url}) == {url}
    assert process_requirements(
        {f"{url} ; sys_platform != 'other;platform'"}
    ) == {url}


def test_multiple_conditions():
    """A false later condition must also exclude the requirement."""

    assert not process_requirements(
        {f"skip; sys_platform == '{platform}'; python_version < 1"}
    )


def test_invalid_marker():
    """An unknown marker is an invalid requirement."""

    with pytest.raises(InvalidRequirement):
        process_requirements({"demo; unknown_marker == 'value'"})


def test_setup_fn():
    """
    Test that that package-building capability we expose externally works.
    """

    author_info = {
        "name": "Example Example",
        "email": "Example@example.com",
        "username": "example",
    }
    pkg_info = {
        "name": PKG_NAME,
        "version": VERSION,
        "description": DESCRIPTION,
        "versions": ["3"],
        "force_copy": True,
    }
    pkg_info["slug"] = str(pkg_info["name"]).replace("-", "_")

    def setup_stub(*_, **__):
        """Don't do anything."""

    real_setup = setuptools.setup
    setuptools.setup = setup_stub

    start_dir = os.getcwd()

    with tempfile.TemporaryDirectory() as temp_dir:
        setup_fn(pkg_info, author_info, entry_override="mk")
        setup_fn(pkg_info, author_info)
        os.chdir(temp_dir)
        setup_fn(pkg_info, author_info)
        os.chdir(start_dir)

    setuptools.setup = real_setup
