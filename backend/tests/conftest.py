
from itertools import count

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import hash_password
from app.db.session import Base, get_db
from app.main import app
from app.models import User


# Use a dedicated test database.
test_database_url = make_url(settings.DATABASE_URL).set(
    database="portfolio_test_db"
)

test_engine = create_engine(
    test_database_url,
    pool_pre_ping=True,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
    join_transaction_mode="create_savepoint",
)

# Give each test a separate client IP so rate limits don't
# interfere with unrelated tests.
_client_ip_counter = count(1)


@pytest.fixture(scope="session", autouse=True)
def prepare_test_database():
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


@pytest.fixture
def db():
    connection = test_engine.connect()
    transaction = connection.begin()

    session = TestingSessionLocal(bind=connection)

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db):
    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    client_number = next(_client_ip_counter)
    test_ip = f"192.0.2.{client_number}"

    with TestClient(
        app,
        client=(test_ip, 50000),
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def admin(db):
    admin_user = User(
        email="admin@example.com",
        full_name="Test Admin",
        password_hash=hash_password("TestPassword123!"),
        is_active=True,
        token_version=0,
    )

    db.add(admin_user)
    db.flush()

    return admin_user


@pytest.fixture
def admin_token(client, admin):
    response = client.post(
        "/api/auth/login",
        json={
            "email": admin.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    return response.json()["access_token"]
