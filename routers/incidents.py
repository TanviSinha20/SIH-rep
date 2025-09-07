"""
Incident Management router for Smart Tourist Safety System
Handles incident reporting, tracking, and resolution
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import datetime, timedelta

from config.database import get_db, User, TouristProfile, Incident, AuthorityProfile, AIAnalysis
from schemas.incidents import IncidentResponse, IncidentUpdate, IncidentCreate, IncidentStats, E_FIRCreate
from utils.security import verify_token, get_current_user_id
from utils.validators import validate_incident_type, validate_severity, validate_coordinates
from services.notifications import send_incident_update
from services.ai_analysis import assess_risk_level

router = APIRouter()
security = HTTPBearer()

@router.get("/", response_model=List[IncidentResponse])
async def get_incidents(
    status_filter: Optional[str] = None,
    severity_filter: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get incidents (Authority only)
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Build query
        query = db.query(Incident)
        
        if status_filter:
            query = query.filter(Incident.status == status_filter)
        
        if severity_filter:
            query = query.filter(Incident.severity == severity_filter)
        
        # Get incidents
        incidents = query.order_by(Incident.created_at.desc()).offset(offset).limit(limit).all()
        
        return [
            IncidentResponse(
                id=str(incident.id),
                tourist_id=str(incident.tourist_id),
                incident_type=incident.incident_type,
                severity=incident.severity,
                description=incident.description,
                status=incident.status,
                location_lat=incident.location_lat,
                location_lng=incident.location_lng,
                location_description=incident.location_description,
                assigned_authority_id=str(incident.assigned_authority_id) if incident.assigned_authority_id else None,
                e_fir_number=incident.e_fir_number,
                resolution_notes=incident.resolution_notes,
                created_at=incident.created_at,
                updated_at=incident.updated_at,
                resolved_at=incident.resolved_at
            )
            for incident in incidents
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get incidents: {str(e)}"
        )

@router.get("/my-incidents", response_model=List[IncidentResponse])
async def get_my_incidents(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get incidents for current tourist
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
        
        # Get incidents for this tourist
        incidents = db.query(Incident).filter(
            Incident.tourist_id == tourist_profile.id
        ).order_by(Incident.created_at.desc()).all()
        
        return [
            IncidentResponse(
                id=str(incident.id),
                tourist_id=str(incident.tourist_id),
                incident_type=incident.incident_type,
                severity=incident.severity,
                description=incident.description,
                status=incident.status,
                location_lat=incident.location_lat,
                location_lng=incident.location_lng,
                location_description=incident.location_description,
                assigned_authority_id=str(incident.assigned_authority_id) if incident.assigned_authority_id else None,
                e_fir_number=incident.e_fir_number,
                resolution_notes=incident.resolution_notes,
                created_at=incident.created_at,
                updated_at=incident.updated_at,
                resolved_at=incident.resolved_at
            )
            for incident in incidents
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get incidents: {str(e)}"
        )

@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get specific incident details
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Get incident
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found"
            )
        
        # Check access permissions
        user = db.query(User).filter(User.id == user_id).first()
        if user.role == "tourist":
            # Tourists can only see their own incidents
            tourist_profile = db.query(TouristProfile).filter(
                TouristProfile.user_id == user_id
            ).first()
            if not tourist_profile or incident.tourist_id != tourist_profile.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied. You can only view your own incidents."
                )
        elif user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        return IncidentResponse(
            id=str(incident.id),
            tourist_id=str(incident.tourist_id),
            incident_type=incident.incident_type,
            severity=incident.severity,
            description=incident.description,
            status=incident.status,
            location_lat=incident.location_lat,
            location_lng=incident.location_lng,
            location_description=incident.location_description,
            assigned_authority_id=str(incident.assigned_authority_id) if incident.assigned_authority_id else None,
            e_fir_number=incident.e_fir_number,
            resolution_notes=incident.resolution_notes,
            created_at=incident.created_at,
            updated_at=incident.updated_at,
            resolved_at=incident.resolved_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get incident: {str(e)}"
        )

@router.put("/{incident_id}", response_model=IncidentResponse)
async def update_incident(
    incident_id: str,
    incident_update: IncidentUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Update incident (Authority only)
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Get incident
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found"
            )
        
        # Update incident
        if incident_update.status:
            incident.status = incident_update.status
        
        if incident_update.assigned_authority_id:
            # Verify authority exists
            authority = db.query(AuthorityProfile).filter(
                AuthorityProfile.id == incident_update.assigned_authority_id
            ).first()
            if not authority:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid authority ID"
                )
            incident.assigned_authority_id = incident_update.assigned_authority_id
        
        if incident_update.e_fir_number:
            incident.e_fir_number = incident_update.e_fir_number
        
        if incident_update.resolution_notes:
            incident.resolution_notes = incident_update.resolution_notes
        
        # Set resolved_at if status is resolved/closed
        if incident_update.status in ["resolved", "closed"]:
            incident.resolved_at = datetime.utcnow()
        
        incident.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(incident)
        
        # Send notification to tourist about status update
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.id == incident.tourist_id
        ).first()
        
        if tourist_profile:
            tourist_user = db.query(User).filter(User.id == tourist_profile.user_id).first()
            if tourist_user and tourist_user.phone:
                await send_incident_update(
                    tourist_user.phone,
                    incident_id,
                    incident_update.status,
                    incident_update.resolution_notes or ""
                )
        
        return IncidentResponse(
            id=str(incident.id),
            tourist_id=str(incident.tourist_id),
            incident_type=incident.incident_type,
            severity=incident.severity,
            description=incident.description,
            status=incident.status,
            location_lat=incident.location_lat,
            location_lng=incident.location_lng,
            location_description=incident.location_description,
            assigned_authority_id=str(incident.assigned_authority_id) if incident.assigned_authority_id else None,
            e_fir_number=incident.e_fir_number,
            resolution_notes=incident.resolution_notes,
            created_at=incident.created_at,
            updated_at=incident.updated_at,
            resolved_at=incident.resolved_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update incident: {str(e)}"
        )

@router.post("/{incident_id}/assign")
async def assign_incident(
    incident_id: str,
    authority_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Assign incident to authority
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority/admin
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Get incident
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found"
            )
        
        # Verify authority exists
        authority = db.query(AuthorityProfile).filter(
            AuthorityProfile.id == authority_id
        ).first()
        if not authority:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid authority ID"
            )
        
        # Assign incident
        incident.assigned_authority_id = authority_id
        incident.status = "acknowledged"
        incident.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {
            "message": "Incident assigned successfully",
            "incident_id": incident_id,
            "assigned_to": authority_id,
            "assigned_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign incident: {str(e)}"
        )

@router.post("/{incident_id}/e-fir", response_model=dict)
async def create_e_fir(
    incident_id: str,
    e_fir_data: E_FIRCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Create E-FIR for incident
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Get incident
        incident = db.query(Incident).filter(Incident.id == incident_id).first()
        if not incident:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found"
            )
        
        # Generate E-FIR number
        e_fir_number = f"EFIR{datetime.now().strftime('%Y%m%d')}{incident_id[:8].upper()}"
        
        # Update incident with E-FIR
        incident.e_fir_number = e_fir_number
        incident.status = "in_progress"
        incident.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {
            "e_fir_number": e_fir_number,
            "incident_id": incident_id,
            "created_at": datetime.utcnow().isoformat(),
            "status": "E-FIR created successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create E-FIR: {str(e)}"
        )

@router.get("/stats/overview", response_model=IncidentStats)
async def get_incident_stats(
    days_back: int = 30,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get incident statistics overview
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority
        user = db.query(User).filter(User.id == user_id).first()
        if not user or user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Calculate date range
        since_date = datetime.utcnow() - timedelta(days=days_back)
        
        # Get incident statistics
        total_incidents = db.query(Incident).filter(
            Incident.created_at >= since_date
        ).count()
        
        incidents_by_type = db.query(
            Incident.incident_type,
            db.func.count(Incident.id)
        ).filter(
            Incident.created_at >= since_date
        ).group_by(Incident.incident_type).all()
        
        incidents_by_severity = db.query(
            Incident.severity,
            db.func.count(Incident.id)
        ).filter(
            Incident.created_at >= since_date
        ).group_by(Incident.severity).all()
        
        incidents_by_status = db.query(
            Incident.status,
            db.func.count(Incident.id)
        ).filter(
            Incident.created_at >= since_date
        ).group_by(Incident.status).all()
        
        # Calculate resolution time
        resolved_incidents = db.query(Incident).filter(
            Incident.created_at >= since_date,
            Incident.resolved_at.isnot(None)
        ).all()
        
        resolution_times = []
        for incident in resolved_incidents:
            resolution_time = (incident.resolved_at - incident.created_at).total_seconds() / 3600  # hours
            resolution_times.append(resolution_time)
        
        avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0
        
        return IncidentStats(
            total_incidents=total_incidents,
            incidents_by_type=dict(incidents_by_type),
            incidents_by_severity=dict(incidents_by_severity),
            incidents_by_status=dict(incidents_by_status),
            average_resolution_time_hours=round(avg_resolution_time, 2),
            period_days=days_back,
            generated_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get incident stats: {str(e)}"
        )

@router.get("/stats/tourist/{tourist_id}")
async def get_tourist_incident_stats(
    tourist_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get incident statistics for specific tourist
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority or the tourist themselves
        user = db.query(User).filter(User.id == user_id).first()
        if user.role == "tourist":
            # Tourists can only see their own stats
            tourist_profile = db.query(TouristProfile).filter(
                TouristProfile.user_id == user_id
            ).first()
            if not tourist_profile or str(tourist_profile.id) != tourist_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied. You can only view your own statistics."
                )
        elif user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Get tourist incidents
        incidents = db.query(Incident).filter(
            Incident.tourist_id == tourist_id
        ).all()
        
        if not incidents:
            return {
                "tourist_id": tourist_id,
                "total_incidents": 0,
                "incidents_by_type": {},
                "incidents_by_severity": {},
                "incidents_by_status": {},
                "last_incident": None,
                "risk_assessment": "low"
            }
        
        # Calculate statistics
        incidents_by_type = {}
        incidents_by_severity = {}
        incidents_by_status = {}
        
        for incident in incidents:
            # Count by type
            incidents_by_type[incident.incident_type] = incidents_by_type.get(incident.incident_type, 0) + 1
            
            # Count by severity
            incidents_by_severity[incident.severity] = incidents_by_severity.get(incident.severity, 0) + 1
            
            # Count by status
            incidents_by_status[incident.status] = incidents_by_status.get(incident.status, 0) + 1
        
        # Get last incident
        last_incident = max(incidents, key=lambda x: x.created_at)
        
        # Simple risk assessment based on incident history
        high_severity_count = incidents_by_severity.get("high", 0) + incidents_by_severity.get("critical", 0)
        if high_severity_count > 2:
            risk_assessment = "high"
        elif high_severity_count > 0 or len(incidents) > 3:
            risk_assessment = "medium"
        else:
            risk_assessment = "low"
        
        return {
            "tourist_id": tourist_id,
            "total_incidents": len(incidents),
            "incidents_by_type": incidents_by_type,
            "incidents_by_severity": incidents_by_severity,
            "incidents_by_status": incidents_by_status,
            "last_incident": {
                "id": str(last_incident.id),
                "type": last_incident.incident_type,
                "severity": last_incident.severity,
                "status": last_incident.status,
                "created_at": last_incident.created_at.isoformat()
            },
            "risk_assessment": risk_assessment,
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tourist incident stats: {str(e)}"
        )
