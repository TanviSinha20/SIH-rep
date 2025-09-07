"""
Pydantic schemas for AI monitoring and analysis
"""

from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class AnomalyDetectionRequest(BaseModel):
    """Schema for anomaly detection request"""
    hours_back: Optional[int] = 24
    
    @validator('hours_back')
    def validate_hours_back(cls, v):
        if v is not None and (v < 1 or v > 168):  # 1 hour to 1 week
            raise ValueError('Hours back must be between 1 and 168')
        return v

class AnomalyDetectionResponse(BaseModel):
    """Schema for anomaly detection response"""
    analysis_id: str
    tourist_id: str
    anomalies_detected: List[Dict[str, Any]]
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    confidence_score: float
    recommendations: List[str]
    analysis_timestamp: datetime

class PatternAnalysisResponse(BaseModel):
    """Schema for pattern analysis response"""
    analysis_id: str
    tourist_id: str
    patterns: Dict[str, Any]
    insights: List[str]
    recommendations: List[str]
    confidence_score: float
    analysis_period_days: int
    analysis_timestamp: datetime

class RiskAssessmentResponse(BaseModel):
    """Schema for risk assessment response"""
    analysis_id: str
    tourist_id: str
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    risk_score: float  # 0-100
    risk_factors: List[str]
    recommendations: List[str]
    confidence_score: float
    assessment_timestamp: datetime

class PredictiveAlertResponse(BaseModel):
    """Schema for predictive alert response"""
    tourist_id: str
    alerts: List[Dict[str, Any]]
    total_alerts: int
    generated_at: str

class AIInsightsResponse(BaseModel):
    """Schema for AI insights response"""
    tourist_id: str
    insights: Dict[str, Any]
    generated_at: str
