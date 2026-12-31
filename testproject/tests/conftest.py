import os
from pathlib import Path

import pytest

DATABASE_NAME = "todo_pytest"
os.environ["DATABASE_NAME"] = DATABASE_NAME

from .fixtures.client_fixture import client
from .fixtures.token_fixture import auth_response, fake_access_token
from .fixtures.user_fixture import (
    credentials,
    expected_user_value,
    fake_test_user,
    fake_update_user,
    fake_user,
)


@pytest.fixture(scope="session", autouse=True)
def remove_test_database():
    yield
    from app.settings.config.database_config import session_manager

    session_manager.session_maker.kw["bind"].dispose()
    database_path = Path.cwd() / f"{DATABASE_NAME}.db"
    if database_path.exists():
        database_path.unlink()


@pytest.fixture(autouse=True)
def reset_test_database():
    from app.settings.config.database_config import session_manager
    from app.settings.database.base import Base

    engine = session_manager.session_maker.kw["bind"]
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
