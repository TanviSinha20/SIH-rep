"""
Test cases for geofencing and location tracking endpoints
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from config.database import Base, get_db, User, TouristProfile, GeofenceZone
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
        "email": "geo@example.com",
        "phone": "+911234567890",
        "password": "TestPass123!",
        "full_name": "Geo Tourist",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567891"
    })
    
    # Login
    login_response = client.post("/api/auth/login", json={
        "identifier": "geo@example.com",
        "password": "TestPass123!"
    })
    
    return login_response.json()["access_token"]

@pytest.fixture
def authority_token(setup_database):
    """Create an authority user and return auth token"""
    # Register authority
    response = client.post("/api/auth/register", json={
        "email": "geo_auth@example.com",
        "phone": "+911234567892",
        "password": "TestPass123!",
        "full_name": "Geo Authority",
        "role": "authority",
        "department": "police",
        "jurisdiction": "Delhi"
    })
    
    # Login
    login_response = client.post("/api/auth/login", json={
        "identifier": "geo_auth@example.com",
        "password": "TestPass123!"
    })
    
    return login_response.json()["access_token"]

def test_update_location(tourist_token):
    """Test updating tourist location"""
    response = client.post("/api/geofencing/update-location",
        json={
            "latitude": 28.6139,
            "longitude": 77.2090,
            "accuracy": 10.0,
            "altitude": 100.0,
            "speed": 5.0,
            "heading": 90.0
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["latitude"] == 28.6139
    assert data["longitude"] == 77.2090
    assert "id" in data

def test_update_location_invalid_coordinates(tourist_token):
    """Test updating location with invalid coordinates"""
    response = client.post("/api/geofencing/update-location",
        json={
            "latitude": 200.0,  # Invalid latitude
            "longitude": 77.2090
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid coordinates" in response.json()["detail"]

def test_get_current_location(tourist_token):
    """Test getting current location"""
    # First update location
    client.post("/api/geofencing/update-location",
        json={
            "latitude": 28.6139,
            "longitude": 77.2090
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    # Then get current location
    response = client.get("/api/geofencing/current-location",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "latitude" in data
    assert "longitude" in data

def test_get_geofence_zones():
    """Test getting geofence zones"""
    response = client.get("/api/geofencing/geofence-zones")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_create_geofence_zone(authority_token):
    """Test creating a geofence zone"""
    response = client.post("/api/geofencing/geofence-zones",
        json={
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
        },
        headers={"Authorization": f"Bearer {authority_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Test Safe Zone"
    assert data["zone_type"] == "safe"

def test_create_geofence_zone_unauthorized(tourist_token):
    """Test creating geofence zone without authority role"""
    response = client.post("/api/geofencing/geofence-zones",
        json={
            "name": "Unauthorized Zone",
            "zone_type": "safe",
            "description": "Should not be created",
            "coordinates": [
                [28.6139, 77.2090],
                [28.6140, 77.2090],
                [28.6140, 77.2091],
                [28.6139, 77.2091]
            ],
            "alert_level": "low"
        },
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 403
    assert "Authority role required" in response.json()["detail"]

def test_get_nearby_zones():
    """Test getting nearby geofence zones"""
    response = client.get("/api/geofencing/nearby-zones?latitude=28.6139&longitude=77.2090&radius_km=5.0")
    
    assert response.status_code == 200
    data = response.json()
    assert "nearby_zones" in data
    assert "total_found" in data

def test_get_nearby_zones_invalid_coordinates():
    """Test getting nearby zones with invalid coordinates"""
    response = client.get("/api/geofencing/nearby-zones?latitude=200.0&longitude=77.2090")
    
    assert response.status_code == 400
    assert "Invalid coordinates" in response.json()["detail"]

def test_get_geofence_violations(tourist_token):
    """Test getting geofence violations"""
    response = client.get("/api/geofencing/violations?hours=24",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

def test_get_safety_status(tourist_token):
    """Test getting safety status"""
    response = client.get("/api/geofencing/safety-status",
        headers={"Authorization": f"Bearer {tourist_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "safety_status" in data
    assert "safety_message" in data
    assert "recent_violations_24h" in data

def test_invalid_zone_type(authority_token):
    """Test creating geofence zone with invalid type"""
    response = client.post("/api/geofencing/geofence-zones",
        json={
            "name": "Invalid Zone",
            "zone_type": "invalid_type",
            "description": "Should fail",
            "coordinates": [
                [28.6139, 77.2090],
                [28.6140, 77.2090],
                [28.6140, 77.2091],
                [28.6139, 77.2091]
            ],
            "alert_level": "low"
        },
        headers={"Authorization": f"Bearer {authority_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid zone type" in response.json()["detail"]

def test_invalid_alert_level(authority_token):
    """Test creating geofence zone with invalid alert level"""
    response = client.post("/api/geofencing/geofence-zones",
        json={
            "name": "Invalid Alert Zone",
            "zone_type": "safe",
            "description": "Should fail",
            "coordinates": [
                [28.6139, 77.2090],
                [28.6140, 77.2090],
                [28.6140, 77.2091],
                [28.6139, 77.2091]
            ],
            "alert_level": "invalid_level"
        },
        headers={"Authorization": f"Bearer {authority_token}"}
    )
    
    assert response.status_code == 400
    assert "Invalid alert level" in response.json()["detail"]

def test_insufficient_polygon_coordinates(authority_token):
    """Test creating geofence zone with insufficient coordinates"""
    response = client.post("/api/geofencing/geofence-zones",
        json={
            "name": "Insufficient Coords",
            "zone_type": "safe",
            "description": "Should fail",
            "coordinates": [
                [28.6139, 77.2090],
                [28.6140, 77.2090]
            ],
            "alert_level": "low"
        },
        headers={"Authorization": f"Bearer {authority_token}"}
    )
    
    assert response.status_code == 400
    assert "at least 3 points" in response.json()["detail"]

