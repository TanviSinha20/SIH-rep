"""
Test configuration and fixtures
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from config.database import Base, get_db

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
def test_client():
    """Create test client"""
    return TestClient(app)

@pytest.fixture(scope="session")
def setup_test_db():
    """Setup test database"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db_session():
    """Create database session for tests"""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def sample_tourist_data():
    """Sample tourist registration data"""
    return {
        "email": "test@example.com",
        "phone": "+911234567890",
        "password": "TestPass123!",
        "full_name": "Test Tourist",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567891"
    }

@pytest.fixture
def sample_authority_data():
    """Sample authority registration data"""
    return {
        "email": "authority@example.com",
        "phone": "+911234567892",
        "password": "TestPass123!",
        "full_name": "Test Authority",
        "role": "authority",
        "department": "police",
        "jurisdiction": "Delhi"
    }

@pytest.fixture
def sample_location_data():
    """Sample location data"""
    return {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "accuracy": 10.0,
        "altitude": 100.0,
        "speed": 5.0,
        "heading": 90.0
    }

@pytest.fixture
def sample_geofence_zone_data():
    """Sample geofence zone data"""
    return {
        "name": "Test Safe Zone",
        "zone_type": "safe",
        "description": "A test safe zone",
        "coordinates": [
            [28.6139, 77.2090],
            [28.6140, 77.2090],
            [28.6140, 77.2091],
            [28.6139, 77.2091]
        ],
        "center_lat": 28.61395,
        "center_lng": 77.20905,
        "alert_level": "low"
    }

@pytest.fixture
def sample_incident_data():
    """Sample incident data"""
    return {
        "incident_type": "theft",
        "severity": "medium",
        "description": "Wallet stolen",
        "location_lat": 28.6139,
        "location_lng": 77.2090,
        "location_description": "Market area"
    }

@pytest.fixture
def sample_sos_data():
    """Sample SOS data"""
    return {
        "latitude": 28.6139,
        "longitude": 77.2090,
        "description": "Emergency test",
        "location_description": "Test location"
    }

