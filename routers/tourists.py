"""
Tourist management router for Smart Tourist Safety System
Handles tourist registration, profile management, and blockchain digital IDs
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
from datetime import datetime

from config.database import get_db, User, TouristProfile, LocationTracking
from schemas.tourists import TouristProfileResponse, TouristUpdate, DigitalIDResponse, TouristLocationResponse
from utils.security import verify_token, get_current_user_id
from utils.validators import validate_coordinates, sanitize_input
from services.blockchain import generate_digital_id, verify_digital_id
from services.notifications import send_verification_notification

router = APIRouter()
security = HTTPBearer()

@router.get("/profile", response_model=TouristProfileResponse)
async def get_tourist_profile(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get current tourist's profile information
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
        
        return TouristProfileResponse(
            id=str(tourist_profile.id),
            user_id=str(user.id),
            email=user.email,
            phone=user.phone,
            full_name=user.full_name,
            nationality=tourist_profile.nationality,
            passport_number=tourist_profile.passport_number,
            emergency_contact=tourist_profile.emergency_contact,
            emergency_contact_phone=tourist_profile.emergency_contact_phone,
            medical_conditions=tourist_profile.medical_conditions,
            allergies=tourist_profile.allergies,
            digital_id_hash=tourist_profile.digital_id_hash,
            blockchain_address=tourist_profile.blockchain_address,
            is_verified=tourist_profile.is_verified,
            created_at=tourist_profile.created_at,
            updated_at=tourist_profile.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tourist profile: {str(e)}"
        )

@router.put("/profile", response_model=TouristProfileResponse)
async def update_tourist_profile(
    profile_data: TouristUpdate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Update tourist profile information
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
        
        # Update user information
        if profile_data.full_name:
            user.full_name = sanitize_input(profile_data.full_name)
        
        # Update tourist profile
        if profile_data.nationality:
            tourist_profile.nationality = sanitize_input(profile_data.nationality)
        if profile_data.passport_number:
            tourist_profile.passport_number = sanitize_input(profile_data.passport_number)
        if profile_data.emergency_contact:
            tourist_profile.emergency_contact = sanitize_input(profile_data.emergency_contact)
        if profile_data.emergency_contact_phone:
            tourist_profile.emergency_contact_phone = profile_data.emergency_contact_phone
        if profile_data.medical_conditions:
            tourist_profile.medical_conditions = sanitize_input(profile_data.medical_conditions)
        if profile_data.allergies:
            tourist_profile.allergies = sanitize_input(profile_data.allergies)
        
        tourist_profile.updated_at = datetime.utcnow()
        user.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(tourist_profile)
        db.refresh(user)
        
        return TouristProfileResponse(
            id=str(tourist_profile.id),
            user_id=str(user.id),
            email=user.email,
            phone=user.phone,
            full_name=user.full_name,
            nationality=tourist_profile.nationality,
            passport_number=tourist_profile.passport_number,
            emergency_contact=tourist_profile.emergency_contact,
            emergency_contact_phone=tourist_profile.emergency_contact_phone,
            medical_conditions=tourist_profile.medical_conditions,
            allergies=tourist_profile.allergies,
            digital_id_hash=tourist_profile.digital_id_hash,
            blockchain_address=tourist_profile.blockchain_address,
            is_verified=tourist_profile.is_verified,
            created_at=tourist_profile.created_at,
            updated_at=tourist_profile.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update tourist profile: {str(e)}"
        )

@router.post("/generate-digital-id", response_model=DigitalIDResponse)
async def generate_tourist_digital_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Generate blockchain-based digital ID for tourist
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
        
        if tourist_profile.digital_id_hash:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Digital ID already exists for this tourist"
            )
        
        # Generate blockchain digital ID
        digital_id_data = {
            "user_id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "nationality": tourist_profile.nationality,
            "passport_number": tourist_profile.passport_number,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow().replace(year=datetime.utcnow().year + 1)).isoformat()
        }
        
        digital_id_hash, blockchain_address = generate_digital_id(digital_id_data)
        
        # Update tourist profile with digital ID
        tourist_profile.digital_id_hash = digital_id_hash
        tourist_profile.blockchain_address = blockchain_address
        tourist_profile.is_verified = True
        tourist_profile.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(tourist_profile)
        
        # Send verification notification
        await send_verification_notification(user.email, digital_id_hash)
        
        return DigitalIDResponse(
            digital_id_hash=digital_id_hash,
            blockchain_address=blockchain_address,
            is_verified=tourist_profile.is_verified,
            generated_at=datetime.utcnow(),
            expires_at=datetime.utcnow().replace(year=datetime.utcnow().year + 1)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate digital ID: {str(e)}"
        )

@router.get("/verify-digital-id/{digital_id_hash}")
async def verify_tourist_digital_id(
    digital_id_hash: str,
    db: Session = Depends(get_db)
):
    """
    Verify tourist's blockchain digital ID
    """
    try:
        # Find tourist profile by digital ID hash
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.digital_id_hash == digital_id_hash
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Digital ID not found"
            )
        
        # Verify digital ID on blockchain
        is_valid = verify_digital_id(digital_id_hash, tourist_profile.blockchain_address)
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Digital ID verification failed"
            )
        
        # Get user information
        user = db.query(User).filter(User.id == tourist_profile.user_id).first()
        
        return {
            "is_valid": True,
            "tourist_info": {
                "full_name": user.full_name,
                "nationality": tourist_profile.nationality,
                "is_verified": tourist_profile.is_verified,
                "created_at": tourist_profile.created_at
            },
            "verified_at": datetime.utcnow()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify digital ID: {str(e)}"
        )

@router.get("/location-history", response_model=List[TouristLocationResponse])
async def get_tourist_location_history(
    limit: int = 50,
    offset: int = 0,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get tourist's location history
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
        
        # Get location history
        locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id
        ).order_by(LocationTracking.timestamp.desc()).offset(offset).limit(limit).all()
        
        return [
            TouristLocationResponse(
                id=str(location.id),
                latitude=location.latitude,
                longitude=location.longitude,
                accuracy=location.accuracy,
                altitude=location.altitude,
                speed=location.speed,
                heading=location.heading,
                timestamp=location.timestamp,
                is_inside_safe_zone=location.is_inside_safe_zone,
                nearest_landmark=location.nearest_landmark
            )
            for location in locations
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get location history: {str(e)}"
        )

@router.get("/stats")
async def get_tourist_stats(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get tourist statistics and summary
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
        
        # Calculate statistics
        total_locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id
        ).count()
        
        recent_locations = db.query(LocationTracking).filter(
            LocationTracking.tourist_id == tourist_profile.id
        ).order_by(LocationTracking.timestamp.desc()).limit(1).first()
        
        total_incidents = db.query(Incident).filter(
            Incident.tourist_id == tourist_profile.id
        ).count()
        
        active_incidents = db.query(Incident).filter(
            Incident.tourist_id == tourist_profile.id,
            Incident.status.in_(["reported", "acknowledged", "in_progress"])
        ).count()
        
        return {
            "tourist_id": str(tourist_profile.id),
            "is_verified": tourist_profile.is_verified,
            "has_digital_id": bool(tourist_profile.digital_id_hash),
            "total_locations_tracked": total_locations,
            "last_location": {
                "latitude": recent_locations.latitude if recent_locations else None,
                "longitude": recent_locations.longitude if recent_locations else None,
                "timestamp": recent_locations.timestamp if recent_locations else None,
                "is_safe": recent_locations.is_inside_safe_zone if recent_locations else None
            },
            "incident_stats": {
                "total_incidents": total_incidents,
                "active_incidents": active_incidents
            },
            "profile_completion": {
                "has_emergency_contact": bool(tourist_profile.emergency_contact),
                "has_medical_info": bool(tourist_profile.medical_conditions),
                "has_passport": bool(tourist_profile.passport_number)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tourist stats: {str(e)}"
        )
