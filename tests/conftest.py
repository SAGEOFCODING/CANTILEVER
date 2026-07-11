import pytest
from config import Config

# Ensure we use an in-memory DB BEFORE importing modules that create the SQLAlchemy engine
Config.DB_PATH = ":memory:"
Config.DATABASE_URI = "sqlite:///:memory:"

from app import create_app  # noqa: E402
from database.db import init_db  # noqa: E402
from database.models import Base  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402


@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False  # Disable CSRF for easier API testing
    })

    # Initialize in-memory DB
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    # We must patch get_session or just rely on init_db if it uses Config.DB_PATH properly.
    # Actually, init_db() reads Config.DB_PATH.
    init_db()

    yield app

    # Cleanup (in-memory DB is destroyed automatically)


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def runner(app):
    return app.test_cli_runner()
