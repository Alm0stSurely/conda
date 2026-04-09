# Copyright (C) 2012 Anaconda, Inc
# SPDX-License-Identifier: BSD-3-Clause
"""Tests for plugin type classes (CondaEnvironmentSpecifier and CondaEnvironmentExporter)."""

from __future__ import annotations

import importlib
import sys
import warnings
from typing import TYPE_CHECKING

import pytest

import conda.plugins
from conda.env.specs.requirements import RequirementsSpec
from conda.plugins.types import (
    CondaEnvironmentExporter,
    CondaEnvironmentSpecifier,
    EnvironmentFormat,
)

if TYPE_CHECKING:
    from conda.models.environment import Environment


class TestCondaEnvironmentSpecifier:
    """Tests for CondaEnvironmentSpecifier plugin type."""

    def test_description_defaults_to_name(self):
        """When description is not provided, it defaults to the name."""
        specifier = CondaEnvironmentSpecifier(
            name="test-spec",
            environment_spec=RequirementsSpec,
        )
        assert specifier.description == "test-spec"

    def test_explicit_description_preserved(self):
        """When description is explicitly provided, it is preserved."""
        specifier = CondaEnvironmentSpecifier(
            name="test-spec",
            environment_spec=RequirementsSpec,
            description="Custom description",
        )
        assert specifier.description == "Custom description"

    def test_backward_compatibility_without_new_fields(self):
        """Plugin works without providing description or is_lockfile fields."""
        # This ensures third-party plugins remain compatible
        specifier = CondaEnvironmentSpecifier(
            name="test-spec",
            environment_spec=RequirementsSpec,
            default_filenames=("test.txt",),
            aliases=("test",),
        )
        assert specifier.description == "test-spec"  # Defaults to name
        assert specifier.default_filenames == ("test.txt",)
        assert specifier.aliases == ("test",)
        assert specifier.environment_format == EnvironmentFormat.environment


class TestCondaEnvironmentExporter:
    """Tests for CondaEnvironmentExporter plugin type."""

    @staticmethod
    def dummy_export(env: Environment) -> str:
        """Dummy export function for testing."""
        return f"name: {env.name}"

    def test_description_defaults_to_name(self):
        """When description is not provided, it defaults to the name."""
        exporter = CondaEnvironmentExporter(
            name="test-export",
            aliases=(),
            default_filenames=(),
            export=self.dummy_export,
        )
        assert exporter.description == "test-export"

    def test_explicit_description_preserved(self):
        """When description is explicitly provided, it is preserved."""
        exporter = CondaEnvironmentExporter(
            name="test-export",
            aliases=(),
            default_filenames=(),
            export=self.dummy_export,
            description="Custom description",
        )
        assert exporter.description == "Custom description"

    def test_backward_compatibility_without_new_fields(self):
        """Plugin works without providing description or environment_format fields."""
        # This ensures third-party plugins remain compatible
        exporter = CondaEnvironmentExporter(
            name="test-export",
            aliases=("test",),
            default_filenames=("test.txt",),
            export=self.dummy_export,
        )
        assert exporter.description == "test-export"  # Defaults to name
        assert exporter.default_filenames == ("test.txt",)
        assert exporter.aliases == ("test",)
        assert exporter.environment_format == EnvironmentFormat.environment


def test_plugins_types_is_lazy() -> None:
    """conda.plugins.types should not be imported when conda.plugins is first imported."""
    types_key = "conda.plugins.types"
    was_present = types_key in sys.modules

    importlib.reload(sys.modules["conda.plugins"])

    if not was_present:
        assert types_key not in sys.modules, (
            "conda.plugins.types should not be imported at conda.plugins import time"
        )


def test_plugins_types_loads_on_access() -> None:
    """Accessing conda.plugins.types should return the types module."""
    types = conda.plugins.types
    assert hasattr(types, "CondaSolver")
    assert hasattr(types, "CondaSubcommand")


@pytest.mark.parametrize(
    "name",
    [
        "CondaSolver",
        "CondaSubcommand",
        "CondaVirtualPackage",
    ],
)
def test_deprecated_type_access_warns(name: str) -> None:
    """Accessing deprecated names on conda.plugins should emit a deprecation warning."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        getattr(conda.plugins, name)

    assert any(issubclass(warning.category, DeprecationWarning) for warning in w), (
        f"Expected a DeprecationWarning when accessing conda.plugins.{name}"
    )
