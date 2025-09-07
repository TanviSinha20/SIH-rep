"""
Pydantic schemas for tourist management
"""

from pydantic import BaseModel, validator
from typing import Optional
from datetime import datetime

class TouristProfileResponse(BaseModel):
    """Schema for tourist profile response"""
    id: str
    user_id: str
    email: str
    phone: str
    full_name: str
    nationality: Optional[str]
    passport_number: Optional[str]
    emergency_contact: Optional[str]
    emergency_contact_phone: Optional[str]
    medical_conditions: Optional[str]
    allergies: Optional[str]
    digital_id_hash: Optional[str]
    blockchain_address: Optional[str]
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class TouristUpdate(BaseModel):
    """Schema for updating tourist profile"""
    full_name: Optional[str] = None
    nationality: Optional[str] = None
    passport_number: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    medical_conditions: Optional[str] = None
    allergies: Optional[str] = None
    
    @validator('emergency_contact_phone')
    def validate_emergency_phone(cls, v):
        if v and len(v) < 10:
            raise ValueError('Emergency contact phone must be at least 10 digits')
        return v

class DigitalIDResponse(BaseModel):
    """Schema for digital ID generation response"""
    digital_id_hash: str
    blockchain_address: str
    is_verified: bool
    generated_at: datetime
    expires_at: datetime

class TouristLocationResponse(BaseModel):
    """Schema for tourist location tracking response"""
    id: str
    latitude: float
    longitude: float
    accuracy: Optional[float]
    altitude: Optional[float]
    speed: Optional[float]
    heading: Optional[float]
    timestamp: datetime
    is_inside_safe_zone: bool
    nearest_landmark: Optional[str]
    
    class Config:
        from_attributes = True

class TouristStatsResponse(BaseModel):
    """Schema for tourist statistics response"""
    tourist_id: str
    is_verified: bool
    has_digital_id: bool
    total_locations_tracked: int
    last_location: dict
    incident_stats: dict
    profile_completion: dict
