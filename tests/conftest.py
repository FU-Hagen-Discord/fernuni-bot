"""Test setup: the bot reads its settings from environment variables and opens data/db.sqlite3 on import
(relative to the working directory). The tests import the bot modules only inside the test functions,
so this session fixture prepares both before the first import."""

import os

import pytest


@pytest.fixture(scope="session", autouse=True)
def bot_environment(tmp_path_factory: pytest.TempPathFactory) -> None:
    workdir = tmp_path_factory.mktemp("bot")
    (workdir / "data").mkdir()
    os.chdir(workdir)

    os.environ.setdefault("DISCORD_TOKEN", "test-token")
    os.environ.setdefault("DISCORD_GUILD", "1")
    os.environ.setdefault("DISCORD_OWNER", "1")
    os.environ.setdefault("DISCORD_ACTIVITY", "test")
