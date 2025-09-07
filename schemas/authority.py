"""
Pydantic schemas for authority dashboard and management
"""

from pydantic import BaseModel, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class AuthorityDashboardResponse(BaseModel):
    """Schema for authority dashboard response"""
    authority_id: str
    authority_name: str
    department: str
    jurisdiction: str
    clearance_level: str
    dashboard_data: Dict[str, Any]
    last_updated: datetime

class TouristOverviewResponse(BaseModel):
    """Schema for tourist overview in authority dashboard"""
    tourist_id: str
    user_id: str
    full_name: str
    nationality: str
    is_verified: bool
    has_digital_id: bool
    current_location: Dict[str, Any]
    recent_incidents_24h: int
    has_active_emergency: bool
    safety_score: int
    last_updated: datetime

class EmergencyAlertResponse(BaseModel):
    """Schema for emergency alert response"""
    alert_id: str
    tourist_id: str
    tourist_name: str
    incident_type: str
    severity: str
    description: str
    location: Dict[str, Any]
    timestamp: str
    status: str
    assigned_authority: Optional[str] = None
    e_fir_number: Optional[str] = None

class SystemStatsResponse(BaseModel):
    """Schema for system statistics response"""
    period_days: int
    total_tourists: int
    active_tourists: int
    total_incidents: int
    active_incidents: int
    emergency_incidents: int
    total_geofence_zones: int
    active_geofence_zones: int
    ai_analyses_performed: int
    location_updates: int
    average_response_time_hours: float
    system_uptime_percentage: float
    generated_at: datetime

class TouristDetailsResponse(BaseModel):
    """Schema for detailed tourist information"""
    tourist_id: str
    user_info: Dict[str, Any]
    profile: Dict[str, Any]
    recent_locations: List[Dict[str, Any]]
    incident_history: List[Dict[str, Any]]
    ai_analyses: List[Dict[str, Any]]
    emergency_status: Dict[str, Any]
    safety_score: int
    generated_at: str

class GeofenceZoneManagementResponse(BaseModel):
    """Schema for geofence zone management"""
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

class AuthorityProfileResponse(BaseModel):
    """Schema for authority profile response"""
    id: str
    user_id: str
    department: str
    badge_number: Optional[str]
    jurisdiction: str
    clearance_level: str
    created_at: datetime
    updated_at: datetime

class AuthorityStatsResponse(BaseModel):
    """Schema for authority statistics"""
    authority_id: str
    total_incidents_handled: int
    active_incidents: int
    average_response_time_hours: float
    incidents_by_type: Dict[str, int]
    incidents_by_severity: Dict[str, int]
    performance_rating: float
    generated_at: datetime

class IncidentAssignmentRequest(BaseModel):
    """Schema for incident assignment request"""
    incident_id: str
    authority_id: str
    priority: Optional[str] = "medium"
    notes: Optional[str] = None
    
    @field_validator('priority')
    def validate_priority(cls, v):
        if v is not None and v not in ['low', 'medium', 'high', 'critical']:
            raise ValueError('Priority must be low, medium, high, or critical')
        return v

class BulkActionRequest(BaseModel):
    """Schema for bulk action requests"""
    action: str  # 'assign', 'update_status', 'close'
    incident_ids: List[str]
    parameters: Dict[str, Any]
    
    @field_validator('action')
    def validate_action(cls, v):
        valid_actions = ['assign', 'update_status', 'close', 'escalate']
        if v not in valid_actions:
            raise ValueError(f'Action must be one of: {", ".join(valid_actions)}')
        return v

class AuthorityNotificationRequest(BaseModel):
    """Schema for authority notification request"""
    tourist_id: str
    message: str
    notification_type: str  # 'warning', 'info', 'emergency'
    priority: str = "medium"
    
    @field_validator('notification_type')
    def validate_notification_type(cls, v):
        valid_types = ['warning', 'info', 'emergency', 'update']
        if v not in valid_types:
            raise ValueError(f'Notification type must be one of: {", ".join(valid_types)}')
        return v
    
    @field_validator('priority')
    def validate_priority(cls, v):
        valid_priorities = ['low', 'medium', 'high', 'critical']
        if v not in valid_priorities:
            raise ValueError(f'Priority must be one of: {", ".join(valid_priorities)}')
        return v

class SystemHealthResponse(BaseModel):
    """Schema for system health response"""
    status: str  # 'healthy', 'warning', 'critical'
    components: Dict[str, Any]
    uptime_percentage: float
    last_updated: datetime
    alerts: List[str]

class AuthorityActivityLogResponse(BaseModel):
    """Schema for authority activity log"""
    authority_id: str
    activities: List[Dict[str, Any]]
    total_activities: int
    period_days: int
    generated_at: datetime
