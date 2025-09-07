"""
Test cases for authentication endpoints
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from config.database import Base, get_db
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

def test_register_tourist(setup_database):
    """Test tourist registration"""
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "phone": "+911234567890",
        "password": "TestPass123!",
        "full_name": "Test Tourist",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567891"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "tourist"
    assert "id" in data

def test_register_authority(setup_database):
    """Test authority registration"""
    response = client.post("/api/auth/register", json={
        "email": "authority@example.com",
        "phone": "+911234567892",
        "password": "TestPass123!",
        "full_name": "Test Authority",
        "role": "authority",
        "department": "police",
        "jurisdiction": "Delhi"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "authority@example.com"
    assert data["role"] == "authority"

def test_login_tourist(setup_database):
    """Test tourist login"""
    # First register
    client.post("/api/auth/register", json={
        "email": "login@example.com",
        "phone": "+911234567893",
        "password": "TestPass123!",
        "full_name": "Login Tourist",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567894"
    })
    
    # Then login
    response = client.post("/api/auth/login", json={
        "identifier": "login@example.com",
        "password": "TestPass123!"
    })
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "tourist"

def test_login_invalid_credentials(setup_database):
    """Test login with invalid credentials"""
    response = client.post("/api/auth/login", json={
        "identifier": "nonexistent@example.com",
        "password": "WrongPassword"
    })
    
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]

def test_get_current_user(setup_database):
    """Test getting current user info"""
    # Register and login
    client.post("/api/auth/register", json={
        "email": "current@example.com",
        "phone": "+911234567895",
        "password": "TestPass123!",
        "full_name": "Current User",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567896"
    })
    
    login_response = client.post("/api/auth/login", json={
        "identifier": "current@example.com",
        "password": "TestPass123!"
    })
    
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "current@example.com"
    assert data["full_name"] == "Current User"

def test_invalid_token(setup_database):
    """Test access with invalid token"""
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid_token"})
    
    assert response.status_code == 401

def test_password_validation(setup_database):
    """Test password validation"""
    response = client.post("/api/auth/register", json={
        "email": "weak@example.com",
        "phone": "+911234567897",
        "password": "weak",  # Too weak
        "full_name": "Weak Password",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567898"
    })
    
    assert response.status_code == 400
    assert "Password must be at least 8 characters" in response.json()["detail"]

def test_email_validation(setup_database):
    """Test email validation"""
    response = client.post("/api/auth/register", json={
        "email": "invalid-email",
        "phone": "+911234567899",
        "password": "TestPass123!",
        "full_name": "Invalid Email",
        "role": "tourist",
        "nationality": "Indian",
        "emergency_contact": "Emergency Contact",
        "emergency_contact_phone": "+911234567900"
    })
    
    assert response.status_code == 400
    assert "Invalid email format" in response.json()["detail"]
