"""
Test cases for SOS and emergency endpoints
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from config.database import Base, get_db, User, TouristProfile
from config.settings import TestingSettings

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

client = TestClient(app)

@pytest.fixture(scope="module")
def setup_database():
    """Setup test database"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def tourist_token(setup_database):
    """Create a tourist user and return auth token"""
    # Register tourist
    response = client.post("/api/auth/register", json={
        "email": "sos@example.com",
        "phone": "+911234567890",
        "password": "TestPass123!",
        "full_name": "SOS Tourist",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567891"
    })
    
    # Login
    login_response = client.post("/api/auth/login", json={
        "identifier": "sos@example.com",
        "password": "TestPass123!"
    })
    
    return login_response.json()["access_token"]

def test_trigger_sos_alert(tourist_token):
    """Test SOS panic button"""
    response = client.post("/api/sos/panic-button", 
        json={
            "latitude": 28.6139,
            "longitude": 77.2090,
            "description": "Emergency test",
            "location_description": "Test location"
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "incident_id" in data
    assert data["status"] == "reported"
    assert "message" in data

def test_trigger_sos_without_location(tourist_token):
    """Test SOS without location data"""
    response = client.post("/api/sos/panic-button", 
        json={
            "description": "Emergency without location"
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "incident_id" in data

def test_get_emergency_status(tourist_token):
    """Test getting emergency status"""
    response = client.get("/api/sos/emergency-status",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "has_active_emergency" in data

def test_report_incident(tourist_token):
    """Test reporting a non-emergency incident"""
    response = client.post("/api/sos/report-incident",
        json={
            "incident_type": "theft",
            "severity": "medium",
            "description": "Wallet stolen",
            "location_lat": 28.6139,
            "location_lng": 77.2090,
            "location_description": "Market area"
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "incident_id" in data
    assert data["status"] == "reported"

def test_get_emergency_contacts(tourist_token):
    """Test getting emergency contacts"""
    response = client.get("/api/sos/emergency-contacts",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "personal_emergency_contact" in data
    assert "local_emergency_numbers" in data

def test_get_incident_history(tourist_token):
    """Test getting incident history"""
    response = client.get("/api/sos/incident-history",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_invalid_incident_type(tourist_token):
    """Test reporting incident with invalid type"""
    response = client.post("/api/sos/report-incident",
        json={
            "incident_type": "invalid_type",
            "severity": "medium",
            "description": "Test incident",
            "location_lat": 28.6139,
            "location_lng": 77.2090
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid incident type" in response.json()["detail"]

def test_invalid_severity(tourist_token):
    """Test reporting incident with invalid severity"""
    response = client.post("/api/sos/report-incident",
        json={
            "incident_type": "theft",
            "severity": "invalid_severity",
            "description": "Test incident",
            "location_lat": 28.6139,
            "location_lng": 77.2090
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid severity level" in response.json()["detail"]

def test_invalid_coordinates(tourist_token):
    """Test reporting incident with invalid coordinates"""
    response = client.post("/api/sos/report-incident",
        json={
            "incident_type": "theft",
            "severity": "medium",
            "description": "Test incident",
            "location_lat": 200.0,  # Invalid latitude
            "location_lng": 77.2090
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid coordinates" in response.json()["detail"]

def test_unauthorized_access():
    """Test accessing SOS endpoints without authentication"""
    response = client.post("/api/sos/panic-button", json={
        "description": "Unauthorized test"
    })
    
    assert response.status_code == 401

