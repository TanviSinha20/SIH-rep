"""
Pydantic schemas for authentication
"""

from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    """Schema for user registration"""
    email: EmailStr
    phone: str
    password: str
    full_name: str
    role: str  # 'tourist' or 'authority'
    
    # Tourist specific fields
    nationality: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    medical_conditions: Optional[str] = None
    allergies: Optional[str] = None
    
    # Authority specific fields
    department: Optional[str] = None
    badge_number: Optional[str] = None
    jurisdiction: Optional[str] = None
    
    @validator('role')
    def validate_role(cls, v):
        if v not in ['tourist', 'authority', 'admin']:
            raise ValueError('Role must be tourist, authority, or admin')
        return v
    
    @validator('phone')
    def validate_phone(cls, v):
        if not v or len(v) < 10:
            raise ValueError('Phone number must be at least 10 digits')
        return v

class UserLogin(BaseModel):
    """Schema for user login"""
    identifier: str  # email or phone
    password: str

class Token(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str
    expires_in: int
    user_id: str
    role: str

class UserResponse(BaseModel):
    """Schema for user information response"""
    id: str
    email: str
    phone: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class PasswordReset(BaseModel):
    """Schema for password reset"""
    reset_token: str
    new_password: str
