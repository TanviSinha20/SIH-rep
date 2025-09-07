"""
Pydantic schemas for blockchain digital ID management
"""

from pydantic import BaseModel, field_validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class DigitalIDResponse(BaseModel):
    """Schema for digital ID response"""
    digital_id_hash: str
    blockchain_address: str
    qr_code_data: str
    is_verified: bool
    generated_at: datetime
    expires_at: datetime
    verification_url: str

class VerificationRequest(BaseModel):
    """Schema for digital ID verification request"""
    digital_id_hash: str
    verify_name: Optional[str] = None
    verify_nationality: Optional[str] = None
    additional_data: Optional[Dict[str, Any]] = None

class TransactionResponse(BaseModel):
    """Schema for blockchain transaction response"""
    transaction_id: str
    type: str  # 'create', 'revoke', 'update'
    timestamp: str
    block_number: int
    status: str  # 'confirmed', 'pending', 'failed'
    reason: Optional[str] = None

class BlockchainStatsResponse(BaseModel):
    """Schema for blockchain statistics response"""
    total_digital_ids: int
    active_digital_ids: int
    revoked_digital_ids: int
    blockchain_addresses: List[str]
    generated_at: datetime

class DigitalIDDataResponse(BaseModel):
    """Schema for digital ID data response"""
    digital_id_hash: str
    blockchain_address: str
    tourist_data: Dict[str, Any]
    created_at: str
    expires_at: str
    version: str
    issuer: str
    is_revoked: bool
    revocation_reason: Optional[str] = None

class QRCodeDataResponse(BaseModel):
    """Schema for QR code data response"""
    qr_code_data: str
    digital_id_hash: str
    verification_url: str
    generated_at: datetime

class BlockchainHealthResponse(BaseModel):
    """Schema for blockchain health check response"""
    status: str  # 'healthy', 'unhealthy', 'degraded'
    blockchain_service: str
    test_digital_id_generated: bool
    test_verification_passed: bool
    checked_at: str
    error: Optional[str] = None

class DigitalIDCreateRequest(BaseModel):
    """Schema for creating digital ID request"""
    tourist_id: str
    additional_metadata: Optional[Dict[str, Any]] = None
    expiry_days: Optional[int] = 365
    
    @field_validator('expiry_days')
    def validate_expiry_days(cls, v):
        if v is not None and (v < 1 or v > 3650):  # 1 day to 10 years
            raise ValueError('Expiry days must be between 1 and 3650')
        return v

class DigitalIDUpdateRequest(BaseModel):
    """Schema for updating digital ID request"""
    digital_id_hash: str
    update_type: str  # 'extend', 'metadata', 'status'
    new_data: Dict[str, Any]
    reason: Optional[str] = None
    
    @field_validator('update_type')
    def validate_update_type(cls, v):
        valid_types = ['extend', 'metadata', 'status']
        if v not in valid_types:
            raise ValueError('Update type must be extend, metadata, or status')
        return v

class BlockchainEventResponse(BaseModel):
    """Schema for blockchain event response"""
    event_type: str
    digital_id_hash: str
    blockchain_address: str
    timestamp: datetime
    event_data: Dict[str, Any]
    transaction_id: Optional[str] = None

class DigitalIDSearchRequest(BaseModel):
    """Schema for digital ID search request"""
    search_query: str
    search_type: str  # 'hash', 'address', 'name', 'nationality'
    limit: int = 50
    offset: int = 0
    
    @field_validator('search_type')
    def validate_search_type(cls, v):
        valid_types = ['hash', 'address', 'name', 'nationality']
        if v not in valid_types:
            raise ValueError('Search type must be hash, address, name, or nationality')
        return v
    
    @field_validator('limit')
    def validate_limit(cls, v):
        if v < 1 or v > 100:
            raise ValueError('Limit must be between 1 and 100')
        return v
    
    @field_validator('offset')
    def validate_offset(cls, v):
        if v < 0:
            raise ValueError('Offset must be non-negative')
        return v

class DigitalIDSearchResponse(BaseModel):
    """Schema for digital ID search response"""
    results: List[Dict[str, Any]]
    total_found: int
    search_query: str
    search_type: str
    generated_at: datetime

class BlockchainAuditResponse(BaseModel):
    """Schema for blockchain audit response"""
    audit_period: str
    total_transactions: int
    transactions_by_type: Dict[str, int]
    digital_ids_created: int
    digital_ids_revoked: int
    verification_attempts: int
    successful_verifications: int
    audit_timestamp: datetime
