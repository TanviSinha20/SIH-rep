"""
Pydantic schemas for geofencing and location tracking
"""

from pydantic import BaseModel, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

class LocationUpdate(BaseModel):
    """Schema for location update request"""
    latitude: float
    longitude: float
    accuracy: Optional[float] = None
    altitude: Optional[float] = None
    speed: Optional[float] = None
    heading: Optional[float] = None
    
    @validator('latitude')
    def validate_latitude(cls, v):
        if not -90 <= v <= 90:
            raise ValueError('Latitude must be between -90 and 90')
        return v
    
    @validator('longitude')
    def validate_longitude(cls, v):
        if not -180 <= v <= 180:
            raise ValueError('Longitude must be between -180 and 180')
        return v

class LocationResponse(BaseModel):
    """Schema for location response"""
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
    violations: List[Dict[str, Any]] = []
    
    class Config:
        from_attributes = True

class GeofenceZoneCreate(BaseModel):
    """Schema for creating geofence zone"""
    name: str
    zone_type: str  # 'safe', 'unsafe', 'restricted'
    description: Optional[str] = None
    coordinates: List[List[float]]  # Polygon coordinates
    radius: Optional[float] = None  # For circular zones
    center_lat: Optional[float] = None
    center_lng: Optional[float] = None
    alert_level: str = "medium"  # 'low', 'medium', 'high', 'critical'
    
    @validator('zone_type')
    def validate_zone_type(cls, v):
        if v not in ['safe', 'unsafe', 'restricted']:
            raise ValueError('Zone type must be safe, unsafe, or restricted')
        return v
    
    @validator('alert_level')
    def validate_alert_level(cls, v):
        if v not in ['low', 'medium', 'high', 'critical']:
            raise ValueError('Alert level must be low, medium, high, or critical')
        return v
    
    @validator('coordinates')
    def validate_coordinates(cls, v):
        if not v or len(v) < 3:
            raise ValueError('Coordinates must have at least 3 points for a polygon')
        for coord in v:
            if len(coord) != 2:
                raise ValueError('Each coordinate must have exactly 2 values (lat, lng)')
            if not -90 <= coord[0] <= 90:
                raise ValueError('Latitude must be between -90 and 90')
            if not -180 <= coord[1] <= 180:
                raise ValueError('Longitude must be between -180 and 180')
        return v

class GeofenceZoneResponse(BaseModel):
    """Schema for geofence zone response"""
    id: str
    name: str
    zone_type: str
    description: Optional[str]
    coordinates: List[List[float]]
    radius: Optional[float]
    center_lat: Optional[float]
    center_lng: Optional[float]
    is_active: bool
    alert_level: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class GeofenceViolationResponse(BaseModel):
    """Schema for geofence violation response"""
    id: str
    latitude: float
    longitude: float
    timestamp: datetime
    nearest_landmark: Optional[str]
    accuracy: Optional[float]
    
    class Config:
        from_attributes = True

class SafetyStatusResponse(BaseModel):
    """Schema for safety status response"""
    tourist_id: str
    safety_status: str  # 'SAFE', 'CAUTION', 'UNSAFE'
    safety_message: str
    current_location: Optional[Dict[str, Any]]
    recent_violations_24h: int
    last_updated: str

class NearbyZonesResponse(BaseModel):
    """Schema for nearby zones response"""
    latitude: float
    longitude: float
    search_radius_km: float
    nearby_zones: List[Dict[str, Any]]
    total_found: int
