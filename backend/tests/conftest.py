import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import get_settings
from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import create_app


@pytest.fixture(scope="session")
def tmp_dirs(tmp_path_factory):
    docs = tmp_path_factory.mktemp("docs")
    parsed = tmp_path_factory.mktemp("parsed")
    return docs, parsed


@pytest.fixture(scope="session")
def test_engine(tmp_dirs):
    docs, parsed = tmp_dirs
    os.environ["DATABASE_URL"] = f"sqlite+pysqlite:///{docs}/test.db"
    os.environ["DOC_STORAGE_PATH"] = str(docs / "uploads")
    os.environ["PARSED_STORAGE_PATH"] = str(parsed / "parsed")
    os.environ["PGVECTOR_COLLECTION"] = "test_collection"

    # reset cached settings so overrides above apply
    from backend.app.core.config import get_settings as settings_factory

    settings_factory.cache_clear()  # type: ignore[attr-defined]
    _settings = get_settings()

    engine = create_engine(settings.database_url, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture
def db_session(test_engine):
    TestingSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(db_session):
    app = create_app()

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)
