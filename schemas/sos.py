"""
Pydantic schemas for SOS and emergency management
"""

from pydantic import BaseModel, field_validator
from typing import Optional, Dict, Any
from datetime import datetime

class SOSAlert(BaseModel):
    """Schema for SOS alert request"""
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    description: Optional[str] = None
    location_description: Optional[str] = None
    
    @field_validator('latitude')
    def validate_latitude(cls, v):
        if v is not None and not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
    
    @field_validator('longitude')
    def validate_longitude(cls, v):
        if v is not None and not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v

class SOSResponse(BaseModel):
    """Schema for SOS response"""
    incident_id: str
    status: str
    message: str
    emergency_contact_notified: bool
    authorities_notified: int
    nearest_safe_zone: Optional[Dict[str, Any]] = None
    evacuation_route: Optional[Dict[str, Any]] = None
    timestamp: datetime

class EmergencyContact(BaseModel):
    """Schema for emergency contact information"""
    name: str
    phone: str
    relationship: Optional[str] = None

class IncidentCreate(BaseModel):
    """Schema for creating incident report"""
    incident_type: str  # 'theft', 'medical', 'lost', 'harassment', 'accident', 'other'
    severity: str  # 'low', 'medium', 'high', 'critical'
    description: str
    location_lat: float
    location_lng: float
    location_description: Optional[str] = None
    
    @field_validator('incident_type')
    def validate_incident_type(cls, v):
        valid_types = ['theft', 'medical', 'lost', 'harassment', 'accident', 'other']
        if v not in valid_types:
            raise ValueError(f'Incident type must be one of: {", ".join(valid_types)}')
        return v
    
    @field_validator('severity')
    def validate_severity(cls, v):
        valid_severities = ['low', 'medium', 'high', 'critical']
        if v not in valid_severities:
            raise ValueError(f'Severity must be one of: {", ".join(valid_severities)}')
        return v
    
    @field_validator('location_lat')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
    
    @field_validator('location_lng')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v

class IncidentResponse(BaseModel):
    """Schema for incident response"""
    id: str
    incident_type: str
    severity: str
    description: str
    status: str
    location: Dict[str, Any]
    created_at: datetime
    resolved_at: Optional[datetime] = None
    e_fir_number: Optional[str] = None
    assigned_authority: Optional[str] = None

class EmergencyStatusResponse(BaseModel):
    """Schema for emergency status response"""
    has_active_emergency: bool
    incident_id: Optional[str] = None
    status: Optional[str] = None
    timestamp: Optional[str] = None
    description: Optional[str] = None
    location: Optional[Dict[str, Any]] = None
    assigned_authority: Optional[str] = None
    e_fir_number: Optional[str] = None
    message: Optional[str] = None

class EmergencyContactsResponse(BaseModel):
    """Schema for emergency contacts response"""
    personal_emergency_contact: Dict[str, str]
    local_emergency_numbers: Dict[str, str]
    system_emergency_contact: Dict[str, str]

class IncidentHistoryResponse(BaseModel):
    """Schema for incident history response"""
    id: str
    incident_type: str
    severity: str
    description: str
    status: str
    location: Dict[str, Any]
    created_at: datetime
    resolved_at: Optional[datetime] = None
    e_fir_number: Optional[str] = None
