# Copyright (C) 2012 Anaconda, Inc
# SPDX-License-Identifier: BSD-3-Clause
"""
In this module, you will find everything relevant to conda's plugin system.
It contains all of the code that plugin authors will use to write plugins,
as well as conda's internal implementations of plugins.

**Modules relevant for plugin authors**

- :mod:`conda.plugins.hookspec`: all available hook specifications are listed here, including
  examples of how to use them
- :mod:`conda.plugins.types`: important types to use when defining plugin hooks

**Modules relevant for internal development**

- :mod:`conda.plugins.manager`: includes our custom subclass of pluggy's
  `PluginManager <https://pluggy.readthedocs.io/en/stable/api_reference.html#pluggy.PluginManager>`_ class

**Modules with internal plugin implementations**

- :mod:`conda.plugins.solvers`: implementation of the "classic" solver
- :mod:`conda.plugins.subcommands.doctor`: ``conda doctor`` and ``conda check`` subcommands (with ``--fix`` support)
- :mod:`conda.plugins.virtual_packages`: registers virtual packages in conda

"""

from __future__ import annotations

import importlib
import sys

from ..deprecations import deprecated
from .hookspec import hookimpl

__all__ = ["hookimpl", "types"]

_DEPRECATED_TYPES = (
    "CondaAuthHandler",
    "CondaEnvironmentSpecifier",
    "CondaHealthCheck",
    "CondaPostCommand",
    "CondaPostSolve",
    "CondaPostTransactionAction",
    "CondaPreCommand",
    "CondaPrefixDataLoader",
    "CondaPreSolve",
    "CondaPreTransactionAction",
    "CondaReporterBackend",
    "CondaRequestHeader",
    "CondaSetting",
    "CondaSolver",
    "CondaSubcommand",
    "CondaVirtualPackage",
)

_deprecated_registered = False


def __getattr__(name: str) -> object:
    global _deprecated_registered

    if name == "types":
        types = importlib.import_module(".types", package=__package__)
        sys.modules[__name__].__dict__["types"] = types
        return types

    if name in _DEPRECATED_TYPES:
        if not _deprecated_registered:
            _deprecated_registered = True
            types = importlib.import_module(".types", package=__package__)
            for _name in _DEPRECATED_TYPES:
                deprecated.constant(
                    "26.3",
                    "26.9",
                    _name,
                    getattr(types, _name),
                    addendum=f"Use `conda.plugins.types.{_name}` instead.",
                )
        # deprecated.constant installs a new __getattr__ on this module that
        # chains back to the previous one. Re-invoke through the module so that
        # new __getattr__ (the _ConstantDeprecationRegistry) handles the name.
        return sys.modules[__name__].__getattr__(name)

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
