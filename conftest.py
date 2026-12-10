from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import get_db, app
import pytest
import models
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient


TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL, poolclass=StaticPool, connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def prepare_database():
    models.Base.metadata.create_all(bind=test_engine)
    yield
    models.Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def created_task(client):
    response = client.post("/tasks", json={"title": "купить банан",
                                           "description": "не зеленый"})
    return response.json()
