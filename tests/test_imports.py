"""Smoke test: every module of the bot can be imported and every configured extension can be loaded by discord.py."""

import importlib
import inspect
import pkgutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = ["extensions", "modals", "transformers", "views"]
TOP_LEVEL_MODULES = ["fernuni_bot", "models", "utils", "view_manager", "module_scraper"]


def all_modules() -> list[str]:
    modules = list(TOP_LEVEL_MODULES)
    for package in PACKAGES:
        modules += [f"{package}.{module.name}" for module in pkgutil.iter_modules([str(ROOT / package)])]
    return modules


@pytest.mark.parametrize("module", all_modules())
def test_module_imports(module: str) -> None:
    importlib.import_module(module)


def test_configured_extensions_have_async_setup() -> None:
    bot = importlib.import_module("fernuni_bot")
    for extension in bot.extensions:
        module = importlib.import_module(f"extensions.{extension}")
        assert inspect.iscoroutinefunction(getattr(module, "setup", None)), f"extensions.{extension} has no async setup()"
