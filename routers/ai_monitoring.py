"""
AI Monitoring router for Smart Tourist Safety System
Handles AI-based anomaly detection, pattern analysis, and predictive alerts
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

from config.database import get_db, User, TouristProfile, LocationTracking, AIAnalysis, Incident
from schemas.ai_monitoring import AnomalyDetectionRequest, AnomalyDetectionResponse, PatternAnalysisResponse, RiskAssessmentResponse
from utils.security import verify_token, get_current_user_id
from services.ai_analysis import detect_location_anomalies, analyze_behavior_patterns, assess_risk_level, predict_incidents
from services.notifications import send_emergency_sms

router = APIRouter()
security = HTTPBearer()

@router.post("/detect-anomalies", response_model=AnomalyDetectionResponse)
async def detect_anomalies(
    anomaly_request: AnomalyDetectionRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Detect anomalies in tourist behavior and location patterns
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get user and tourist profile
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role != "tourist":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Tourist profile required."
            )
        
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.user_id == user_id
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tourist profile not found"
            )
        
        # Get recent location data for analysis
        hours_back = anomaly_request.hours_back or 24
        since_time = datetime.utcnow() - timedelta(hours=hours_back)
        
        locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id,
            LocationTracking.timestamp >= since_time
        ).order_by(LocationTracking.timestamp.asc()).all()
        
        if len(locations) < 5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient location data for analysis. Need at least 5 data points."
            )
        
        # Prepare data for AI analysis
        location_data = []
        for loc in locations:
            location_data.append({
                "timestamp": loc.timestamp,
                "latitude": loc.latitude,
                "longitude": loc.longitude,
                "speed": loc.speed or 0,
                "is_safe": loc.is_inside_safe_zone
            })
        
        # Perform anomaly detection
        anomalies = detect_location_anomalies(location_data)
        
        # Store analysis results
        analysis_record = AIAnalysis(
            analysis_type="anomaly_detection",
            input_data={
                "tourist_id": str(tourist_profile.id),
                "hours_back": hours_back,
                "location_count": len(locations)
            },
            analysis_result=anomalies,
            confidence_score=anomalies.get("confidence_score", 0.0),
            recommendations=anomalies.get("recommendations", []),
            model_version="1.0"
        )
        
        db.add(analysis_record)
        db.commit()
        db.refresh(analysis_record)
        
        # Send alerts for high-risk anomalies
        if anomalies.get("risk_level") == "high" and anomalies.get("anomalies"):
            # Get emergency contact
            if tourist_profile.emergency_contact_phone:
                await send_emergency_sms(
                    tourist_profile.emergency_contact_phone,
                    user.full_name,
                    f"AI detected {len(anomalies['anomalies'])} anomalies",
                    "Behavioral Anomaly Alert"
                )
        
        return AnomalyDetectionResponse(
            analysis_id=str(analysis_record.id),
            tourist_id=str(tourist_profile.id),
            anomalies_detected=anomalies.get("anomalies", []),
            risk_level=anomalies.get("risk_level", "low"),
            confidence_score=anomalies.get("confidence_score", 0.0),
            recommendations=anomalies.get("recommendations", []),
            analysis_timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to detect anomalies: {str(e)}"
        )

@router.get("/behavior-patterns", response_model=PatternAnalysisResponse)
async def analyze_behavior_patterns(
    days_back: int = 7,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Analyze tourist behavior patterns over time
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get user and tourist profile
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role != "tourist":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Tourist profile required."
            )
        
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.user_id == user_id
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tourist profile not found"
            )
        
        # Get location data for analysis
        since_time = datetime.utcnow() - timedelta(days=days_back)
        
        locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id,
            LocationTracking.timestamp >= since_time
        ).order_by(LocationTracking.timestamp.asc()).all()
        
        if len(locations) < 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient data for pattern analysis. Need at least 10 data points."
            )
        
        # Prepare data for analysis
        location_data = []
        for loc in locations:
            location_data.append({
                "timestamp": loc.timestamp,
                "latitude": loc.latitude,
                "longitude": loc.longitude,
                "speed": loc.speed or 0,
                "is_safe": loc.is_inside_safe_zone
            })
        
        # Perform pattern analysis
        patterns = analyze_behavior_patterns(location_data)
        
        # Store analysis results
        analysis_record = AIAnalysis(
            analysis_type="pattern_analysis",
            input_data={
                "tourist_id": str(tourist_profile.id),
                "days_back": days_back,
                "location_count": len(locations)
            },
            analysis_result=patterns,
            confidence_score=patterns.get("confidence_score", 0.0),
            recommendations=patterns.get("recommendations", []),
            model_version="1.0"
        )
        
        db.add(analysis_record)
        db.commit()
        db.refresh(analysis_record)
        
        return PatternAnalysisResponse(
            analysis_id=str(analysis_record.id),
            tourist_id=str(tourist_profile.id),
            patterns=patterns.get("patterns", {}),
            insights=patterns.get("insights", []),
            recommendations=patterns.get("recommendations", []),
            confidence_score=patterns.get("confidence_score", 0.0),
            analysis_period_days=days_back,
            analysis_timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze behavior patterns: {str(e)}"
        )

@router.get("/risk-assessment", response_model=RiskAssessmentResponse)
async def assess_risk_level(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Assess current risk level for tourist
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get user and tourist profile
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role != "tourist":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Tourist profile required."
            )
        
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.user_id == user_id
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tourist profile not found"
            )
        
        # Get recent data for risk assessment
        since_time = datetime.utcnow() - timedelta(hours=24)
        
        # Get recent locations
        locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id,
            LocationTracking.timestamp >= since_time
        ).all()
        
        # Get recent incidents
        incidents = db.query(Incident).filter(
            Incident.tourist_id == tourist_profile.id,
            Incident.created_at >= since_time
        ).all()
        
        # Prepare data for risk assessment
        assessment_data = {
            "locations": [
                {
                    "timestamp": loc.timestamp,
                    "latitude": loc.latitude,
                    "longitude": loc.longitude,
                    "is_safe": loc.is_inside_safe_zone
                }
                for loc in locations
            ],
            "incidents": [
                {
                    "type": inc.incident_type,
                    "severity": inc.severity,
                    "timestamp": inc.created_at
                }
                for inc in incidents
            ],
            "profile": {
                "nationality": tourist_profile.nationality,
                "has_emergency_contact": bool(tourist_profile.emergency_contact_phone),
                "is_verified": tourist_profile.is_verified
            }
        }
        
        # Perform risk assessment
        risk_assessment = assess_risk_level(assessment_data)
        
        # Store analysis results
        analysis_record = AIAnalysis(
            analysis_type="risk_assessment",
            input_data={
                "tourist_id": str(tourist_profile.id),
                "assessment_period_hours": 24,
                "location_count": len(locations),
                "incident_count": len(incidents)
            },
            analysis_result=risk_assessment,
            confidence_score=risk_assessment.get("confidence_score", 0.0),
            recommendations=risk_assessment.get("recommendations", []),
            model_version="1.0"
        )
        
        db.add(analysis_record)
        db.commit()
        db.refresh(analysis_record)
        
        return RiskAssessmentResponse(
            analysis_id=str(analysis_record.id),
            tourist_id=str(tourist_profile.id),
            risk_level=risk_assessment.get("risk_level", "low"),
            risk_score=risk_assessment.get("risk_score", 0.0),
            risk_factors=risk_assessment.get("risk_factors", []),
            recommendations=risk_assessment.get("recommendations", []),
            confidence_score=risk_assessment.get("confidence_score", 0.0),
            assessment_timestamp=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assess risk level: {str(e)}"
        )

@router.get("/predictive-alerts")
async def get_predictive_alerts(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get predictive alerts based on AI analysis
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get user and tourist profile
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role != "tourist":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Tourist profile required."
            )
        
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.user_id == user_id
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tourist profile not found"
            )
        
        # Get recent analysis results
        since_time = datetime.utcnow() - timedelta(hours=6)
        
        analyses = db.query(AIAnalysis).filter(
            AIAnalysis.input_data["tourist_id"].astext == str(tourist_profile.id),
            AIAnalysis.created_at >= since_time
        ).order_by(AIAnalysis.created_at.desc()).all()
        
        # Generate predictive alerts
        alerts = []
        
        for analysis in analyses:
            if analysis.analysis_type == "anomaly_detection":
                result = analysis.analysis_result
                if result.get("risk_level") == "high":
                    alerts.append({
                        "type": "anomaly_alert",
                        "severity": "high",
                        "message": f"AI detected {len(result.get('anomalies', []))} behavioral anomalies",
                        "timestamp": analysis.created_at.isoformat(),
                        "recommendations": result.get("recommendations", [])
                    })
            
            elif analysis.analysis_type == "risk_assessment":
                result = analysis.analysis_result
                if result.get("risk_level") in ["high", "critical"]:
                    alerts.append({
                        "type": "risk_alert",
                        "severity": result.get("risk_level"),
                        "message": f"High risk level detected: {result.get('risk_score', 0):.1f}/100",
                        "timestamp": analysis.created_at.isoformat(),
                        "risk_factors": result.get("risk_factors", []),
                        "recommendations": result.get("recommendations", [])
                    })
        
        return {
            "tourist_id": str(tourist_profile.id),
            "alerts": alerts,
            "total_alerts": len(alerts),
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get predictive alerts: {str(e)}"
        )

@router.get("/ai-insights")
async def get_ai_insights(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get AI-generated insights and recommendations
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get user and tourist profile
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role != "tourist":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Tourist profile required."
            )
        
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.user_id == user_id
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tourist profile not found"
            )
        
        # Get recent AI analyses
        since_time = datetime.utcnow() - timedelta(days=7)
        
        analyses = db.query(AIAnalysis).filter(
            AIAnalysis.input_data["tourist_id"].astext == str(tourist_profile.id),
            AIAnalysis.created_at >= since_time
        ).order_by(AIAnalysis.created_at.desc()).all()
        
        # Compile insights
        insights = {
            "safety_score": 85,  # This would be calculated from analyses
            "behavior_summary": "Normal tourist behavior patterns detected",
            "risk_trends": "Risk level has been stable over the past week",
            "recommendations": [
                "Continue staying in well-lit areas during evening hours",
                "Keep emergency contact information updated",
                "Enable location sharing for better safety monitoring"
            ],
            "recent_analyses": [
                {
                    "type": analysis.analysis_type,
                    "confidence": analysis.confidence_score,
                    "timestamp": analysis.created_at.isoformat(),
                    "key_findings": analysis.analysis_result.get("summary", "No significant findings")
                }
                for analysis in analyses[:5]  # Last 5 analyses
            ]
        }
        
        return {
            "tourist_id": str(tourist_profile.id),
            "insights": insights,
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get AI insights: {str(e)}"
        )
