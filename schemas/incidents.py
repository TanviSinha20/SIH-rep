"""
Pydantic schemas for incident management
"""

from pydantic import BaseModel, validator
from typing import Optional, Dict, Any
from datetime import datetime

class IncidentResponse(BaseModel):
    """Schema for incident response"""
    id: str
    tourist_id: str
    incident_type: str
    severity: str
    description: str
    status: str
    location_lat: float
    location_lng: float
    location_description: Optional[str] = None
    assigned_authority_id: Optional[str] = None
    e_fir_number: Optional[str] = None
    resolution_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class IncidentCreate(BaseModel):
    """Schema for creating incident report"""
    incident_type: str
    severity: str
    description: str
    location_lat: float
    location_lng: float
    location_description: Optional[str] = None
    
    @validator('incident_type')
    def validate_incident_type(cls, v):
        valid_types = ['sos', 'theft', 'medical', 'lost', 'harassment', 'accident', 'other']
        if v not in valid_types:
            raise ValueError(f'Incident type must be one of: {", ".join(valid_types)}')
        return v
    
    @validator('severity')
    def validate_severity(cls, v):
        valid_severities = ['low', 'medium', 'high', 'critical']
        if v not in valid_severities:
            raise ValueError(f'Severity must be one of: {", ".join(valid_severities)}')
        return v
    
    @validator('location_lat')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
    
    @validator('location_lng')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v

class IncidentUpdate(BaseModel):
    """Schema for updating incident"""
    status: Optional[str] = None
    assigned_authority_id: Optional[str] = None
    e_fir_number: Optional[str] = None
    resolution_notes: Optional[str] = None
    
    @validator('status')
    def validate_status(cls, v):
        if v is not None:
            valid_statuses = ['reported', 'acknowledged', 'in_progress', 'resolved', 'closed', 'cancelled']
            if v not in valid_statuses:
                raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v

class E_FIRCreate(BaseModel):
    """Schema for creating E-FIR"""
    incident_details: Dict[str, Any]
    authority_notes: Optional[str] = None
    evidence_attachments: Optional[list] = None

class IncidentStats(BaseModel):
    """Schema for incident statistics"""
    total_incidents: int
    incidents_by_type: Dict[str, int]
    incidents_by_severity: Dict[str, int]
    incidents_by_status: Dict[str, int]
    average_resolution_time_hours: float
    period_days: int
    generated_at: datetime

class IncidentFilter(BaseModel):
    """Schema for incident filtering"""
    status: Optional[str] = None
    severity: Optional[str] = None
    incident_type: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    assigned_authority_id: Optional[str] = None
    
    @validator('status')
    def validate_status(cls, v):
        if v is not None:
            valid_statuses = ['reported', 'acknowledged', 'in_progress', 'resolved', 'closed', 'cancelled']
            if v not in valid_statuses:
                raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v
    
    @validator('severity')
    def validate_severity(cls, v):
        if v is not None:
            valid_severities = ['low', 'medium', 'high', 'critical']
            if v not in valid_severities:
                raise ValueError(f'Severity must be one of: {", ".join(valid_severities)}')
        return v
    
    @validator('incident_type')
    def validate_incident_type(cls, v):
        if v is not None:
            valid_types = ['sos', 'theft', 'medical', 'lost', 'harassment', 'accident', 'other']
            if v not in valid_types:
                raise ValueError(f'Incident type must be one of: {", ".join(valid_types)}')
        return v

class IncidentSearch(BaseModel):
    """Schema for incident search"""
    query: str
    search_fields: Optional[list] = None  # ['description', 'location_description', 'e_fir_number']
    limit: int = 50
    offset: int = 0
    
    @validator('limit')
    def validate_limit(cls, v):
        if v < 1 or v > 100:
            raise ValueError('Limit must be between 1 and 100')
        return v
    
    @validator('offset')
    def validate_offset(cls, v):
        if v < 0:
            raise ValueError('Offset must be non-negative')
        return v

class IncidentTimeline(BaseModel):
    """Schema for incident timeline"""
    incident_id: str
    events: list
    total_events: int
    generated_at: datetime

class IncidentEvent(BaseModel):
    """Schema for incident timeline event"""
    event_type: str
    timestamp: datetime
    description: str
    actor: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
