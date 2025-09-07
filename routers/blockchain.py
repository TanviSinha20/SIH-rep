"""
Blockchain router for Smart Tourist Safety System
Handles blockchain-based digital ID management and verification
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timedelta

from config.database import get_db, User, TouristProfile
from schemas.blockchain import DigitalIDResponse, BlockchainStatsResponse, TransactionResponse, VerificationRequest
from utils.security import verify_token, get_current_user_id
from services.blockchain import (
    generate_digital_id, verify_digital_id, revoke_digital_id, 
    get_digital_id_data, get_blockchain_stats, create_digital_id_qr_data,
    get_digital_id_transaction_history, validate_tourist_data
)

router = APIRouter()
security = HTTPBearer()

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
        
        # Prepare digital ID data
        digital_id_data = {
            "user_id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "nationality": tourist_profile.nationality,
            "passport_number": tourist_profile.passport_number,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(days=365)).isoformat()
        }
        
        # Validate data before creating digital ID
        if not validate_tourist_data(digital_id_data):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid tourist data for digital ID generation"
            )
        
        # Generate blockchain digital ID
        digital_id_hash, blockchain_address = generate_digital_id(digital_id_data)
        
        # Update tourist profile
        tourist_profile.digital_id_hash = digital_id_hash
        tourist_profile.blockchain_address = blockchain_address
        tourist_profile.is_verified = True
        tourist_profile.updated_at = datetime.utcnow()
        
        db.commit()
        db.refresh(tourist_profile)
        
        # Create QR code data
        qr_data = create_digital_id_qr_data(digital_id_hash, blockchain_address)
        
        return DigitalIDResponse(
            digital_id_hash=digital_id_hash,
            blockchain_address=blockchain_address,
            qr_code_data=qr_data,
            is_verified=tourist_profile.is_verified,
            generated_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(days=365),
            verification_url=f"/api/blockchain/verify/{digital_id_hash}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate digital ID: {str(e)}"
        )

@router.get("/verify/{digital_id_hash}")
async def verify_digital_id_endpoint(
    digital_id_hash: str,
    db: Session = Depends(get_db)
):
    """
    Verify a blockchain digital ID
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
        
        # Get digital ID data
        digital_id_data = get_digital_id_data(tourist_profile.blockchain_address)
        
        if not digital_id_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to retrieve digital ID data"
            )
        
        # Get user information
        user = db.query(User).filter(User.id == tourist_profile.user_id).first()
        
        return {
            "is_valid": True,
            "digital_id_hash": digital_id_hash,
            "blockchain_address": tourist_profile.blockchain_address,
            "tourist_info": {
                "full_name": user.full_name,
                "nationality": tourist_profile.nationality,
                "is_verified": tourist_profile.is_verified,
                "created_at": tourist_profile.created_at
            },
            "digital_id_data": {
                "created_at": digital_id_data.get("created_at"),
                "expires_at": digital_id_data.get("expires_at"),
                "version": digital_id_data.get("version"),
                "issuer": digital_id_data.get("issuer")
            },
            "verified_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify digital ID: {str(e)}"
        )
    
@router.post("/verify", response_model=Dict[str, Any])
async def verify_digital_id_with_data(
    verification_request: VerificationRequest,
    db: Session = Depends(get_db)
):
    """
    Verify digital ID with additional data
    """
    try:
        # Find tourist profile by digital ID hash
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.digital_id_hash == verification_request.digital_id_hash
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Digital ID not found"
            )
        
        # Verify digital ID on blockchain
        is_valid = verify_digital_id(
            verification_request.digital_id_hash, 
            tourist_profile.blockchain_address
        )
        
        if not is_valid:
            return {
                "is_valid": False,
                "error": "Digital ID verification failed",
                "verified_at": datetime.utcnow().isoformat()
            }
        
        # Get digital ID data
        digital_id_data = get_digital_id_data(tourist_profile.blockchain_address)
        
        if not digital_id_data:
            return {
                "is_valid": False,
                "error": "Unable to retrieve digital ID data",
                "verified_at": datetime.utcnow().isoformat()
            }
        
        # Get user information
        user = db.query(User).filter(User.id == tourist_profile.user_id).first()
        
        # Check if additional verification data matches
        verification_passed = True
        verification_details = {}
        
        if verification_request.verify_name and user.full_name != verification_request.verify_name:
            verification_passed = False
            verification_details["name_match"] = False
        
        if verification_request.verify_nationality and tourist_profile.nationality != verification_request.verify_nationality:
            verification_passed = False
            verification_details["nationality_match"] = False
        
        return {
            "is_valid": is_valid and verification_passed,
            "digital_id_hash": verification_request.digital_id_hash,
            "blockchain_address": tourist_profile.blockchain_address,
            "tourist_info": {
                "full_name": user.full_name,
                "nationality": tourist_profile.nationality,
                "is_verified": tourist_profile.is_verified,
                "created_at": tourist_profile.created_at
            },
            "verification_details": verification_details,
            "digital_id_data": digital_id_data,
            "verified_at": datetime.utcnow().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify digital ID: {str(e)}"
        )

@router.get("/my-digital-id", response_model=DigitalIDResponse)
async def get_my_digital_id(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get current tourist's digital ID information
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
        
        if not tourist_profile.digital_id_hash:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Digital ID not generated yet"
            )
        
        # Get digital ID data
        digital_id_data = get_digital_id_data(tourist_profile.blockchain_address)
        
        if not digital_id_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to retrieve digital ID data"
            )
        
        # Create QR code data
        qr_data = create_digital_id_qr_data(tourist_profile.digital_id_hash, tourist_profile.blockchain_address)
        
        return DigitalIDResponse(
            digital_id_hash=tourist_profile.digital_id_hash,
            blockchain_address=tourist_profile.blockchain_address,
            qr_code_data=qr_data,
            is_verified=tourist_profile.is_verified,
            generated_at=datetime.fromisoformat(digital_id_data.get("created_at", datetime.utcnow().isoformat())),
            expires_at=datetime.fromisoformat(digital_id_data.get("expires_at", (datetime.utcnow() + timedelta(days=365)).isoformat())),
            verification_url=f"/api/blockchain/verify/{tourist_profile.digital_id_hash}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get digital ID: {str(e)}"
        )

@router.get("/transaction-history/{blockchain_address}", response_model=List[TransactionResponse])
async def get_transaction_history(
    blockchain_address: str,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get transaction history for a digital ID
    """
    try:
        token = credentials.credentials
        user_id = get_current_user_id(token)
        
        # Check if user is authority or the owner of the digital ID
        user = db.query(User).filter(User.id == user_id).first()
        
        if user.role == "tourist":
            # Tourists can only see their own transaction history
            tourist_profile = db.query(TouristProfile).filter(
                TouristProfile.user_id == user_id
            ).first()
            
            if not tourist_profile or tourist_profile.blockchain_address != blockchain_address:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied. You can only view your own transaction history."
                )
        elif user.role not in ["authority", "admin"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Authority role required."
            )
        
        # Get transaction history
        transactions = get_digital_id_transaction_history(blockchain_address)
        
        return [
            TransactionResponse(
                transaction_id=tx["transaction_id"],
                type=tx["type"],
                timestamp=tx["timestamp"],
                block_number=tx["block_number"],
                status=tx["status"],
                reason=tx.get("reason")
            )
            for tx in transactions
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get transaction history: {str(e)}"
        )

@router.post("/revoke/{digital_id_hash}")
async def revoke_digital_id_endpoint(
    digital_id_hash: str,
    reason: str = "Revoked by authority",
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Revoke a digital ID (Authority only)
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
        
        # Find tourist profile by digital ID hash
        tourist_profile = db.query(TouristProfile).filter(
            TouristProfile.digital_id_hash == digital_id_hash
        ).first()
        
        if not tourist_profile:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Digital ID not found"
            )
        
        # Revoke digital ID on blockchain
        success = revoke_digital_id(tourist_profile.blockchain_address, reason)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to revoke digital ID on blockchain"
            )
        
        # Update tourist profile
        tourist_profile.is_verified = False
        tourist_profile.updated_at = datetime.utcnow()
        
        db.commit()
        
        return {
            "message": "Digital ID revoked successfully",
            "digital_id_hash": digital_id_hash,
            "blockchain_address": tourist_profile.blockchain_address,
            "revoked_at": datetime.utcnow().isoformat(),
            "reason": reason
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to revoke digital ID: {str(e)}"
        )

@router.get("/stats", response_model=BlockchainStatsResponse)
async def get_blockchain_stats_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get blockchain statistics (Authority only)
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
        
        # Get blockchain statistics
        stats = get_blockchain_stats()
        
        return BlockchainStatsResponse(
            total_digital_ids=stats.get("total_digital_ids", 0),
            active_digital_ids=stats.get("active_digital_ids", 0),
            revoked_digital_ids=stats.get("revoked_digital_ids", 0),
            blockchain_addresses=stats.get("blockchain_addresses", []),
            generated_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get blockchain stats: {str(e)}"
        )

@router.get("/health")
async def blockchain_health_check():
    """
    Check blockchain service health
    """
    try:
        # Test blockchain functionality
        test_data = {
            "user_id": "test",
            "email": "test@example.com",
            "full_name": "Test User",
            "nationality": "Test",
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": (datetime.utcnow() + timedelta(days=365)).isoformat()
        }
        
        # Try to generate a test digital ID
        test_hash, test_address = generate_digital_id(test_data)
        
        # Try to verify it
        is_valid = verify_digital_id(test_hash, test_address)
        
        return {
            "status": "healthy" if is_valid else "unhealthy",
            "blockchain_service": "operational",
            "test_digital_id_generated": bool(test_hash),
            "test_verification_passed": is_valid,
            "checked_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "blockchain_service": "error",
            "error": str(e),
            "checked_at": datetime.utcnow().isoformat()
        }
