"""
Validation utilities for input data
"""

import re
from typing import Optional

def validate_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    # Check if it's between 10-15 digits (international format)
    return 10 <= len(digits_only) <= 15

def validate_password(password: str) -> bool:
    """Validate password strength"""
    if len(password) < 8:
        return False
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False
    
    # Check for at least one digit
    if not re.search(r'\d', password):
        return False
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    
    return True

def validate_coordinates(latitude: float, longitude: float) -> bool:
    """Validate GPS coordinates"""
    return -90 <= latitude <= 90 and -180 <= longitude <= 180

def validate_incident_type(incident_type: str) -> bool:
    """Validate incident type"""
    valid_types = ['sos', 'theft', 'medical', 'lost', 'harassment', 'accident', 'other']
    return incident_type.lower() in valid_types

def validate_severity(severity: str) -> bool:
    """Validate incident severity"""
    valid_severities = ['low', 'medium', 'high', 'critical']
    return severity.lower() in valid_severities

def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent XSS"""
    if not text:
        return ""
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', '"', "'", '&', ';', '(', ')', 'script', 'javascript']
    sanitized = text
    
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '')
    
    return sanitized.strip()

def validate_emergency_contact(contact: str) -> bool:
    """Validate emergency contact information"""
    if not contact or len(contact.strip()) < 2:
        return False
    
    # Check if it contains only letters, spaces, and common punctuation
    pattern = r'^[a-zA-Z\s\.\-\']+$'
    return re.match(pattern, contact.strip()) is not None

def validate_nationality(nationality: str) -> bool:
    """Validate nationality field"""
    if not nationality or len(nationality.strip()) < 2:
        return False
    
    # Check if it contains only letters and spaces
    pattern = r'^[a-zA-Z\s]+$'
    return re.match(pattern, nationality.strip()) is not None

def validate_department(department: str) -> bool:
    """Validate authority department"""
    valid_departments = ['police', 'tourism', 'medical', 'fire', 'security', 'admin']
    return department.lower() in valid_departments

def validate_jurisdiction(jurisdiction: str) -> bool:
    """Validate jurisdiction field"""
    if not jurisdiction or len(jurisdiction.strip()) < 2:
        return False
    
    # Allow letters, numbers, spaces, and common punctuation
    pattern = r'^[a-zA-Z0-9\s\.\-\',]+$'
    return re.match(pattern, jurisdiction.strip()) is not None
