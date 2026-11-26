"""
Shiksha Nigrani - Pytest Test Configuration & Global Fixtures
"""
import sys
import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Insert backend root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core import database as core_db
from app.core.database import Base, get_db
from app.core.security import create_access_token
from app.core.permissions import SystemRole
from app.main import app
from app.seed.patna_pilot_data import seed_patna_pilot

# In-memory SQLite engine for fast, isolated test execution
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# Patch global database references to use test engine
core_db.SessionLocal = TestingSessionLocal
core_db.engine = test_engine


@pytest.fixture(scope="session")
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    seed_patna_pilot(db)
    db.close()
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def db_session(setup_test_db):
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_token(db_session):
    from app.models.auth import User
    admin = db_session.query(User).filter(User.phone == "9876543210").first()
    token = create_access_token(
        data={"sub": str(admin.id), "phone": admin.phone, "roles": [SystemRole.SUPER_ADMIN, SystemRole.EVIDENCE_REVIEWER, SystemRole.FINANCE_ADMIN]}
    )
    return token, admin.id


@pytest.fixture
def citizen_token(db_session):
    from app.models.auth import User
    citizen = db_session.query(User).filter(User.phone == "9876500001").first()
    token = create_access_token(
        data={"sub": str(citizen.id), "phone": citizen.phone, "roles": [SystemRole.REGISTERED_CITIZEN]}
    )
    return token, citizen.id
