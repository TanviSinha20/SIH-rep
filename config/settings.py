"""
Configuration settings for Smart Tourist Safety System
"""

import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import validator

class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "Smart Tourist Safety Monitoring & Incident Response System"
    app_version: str = "1.0.0"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Security
    secret_key: str = "your-super-secret-key-change-in-production"
    access_token_expire_minutes: int = 30
    algorithm: str = "HS256"
    
    # Database
    database_url: str = "postgresql://user:password@localhost:5432/tourist_safety"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "tourist_safety"
    db_user: str = "user"
    db_password: str = "password"
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: Optional[str] = None
    
    # Twilio SMS
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None
    
    # Firebase Push Notifications
    firebase_server_key: Optional[str] = None
    firebase_project_id: Optional[str] = None
    
    # Email SMTP
    smtp_server: Optional[str] = None
    smtp_port: int = 587
    smtp_username: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_use_tls: bool = True
    
    # Frontend
    frontend_url: str = "http://localhost:3000"
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # Rate Limiting
    max_request_size: int = 10485760  # 10MB
    rate_limit_requests: int = 100
    rate_limit_window: int = 3600
    
    # Blockchain
    blockchain_network: str = "ethereum"
    blockchain_rpc_url: Optional[str] = None
    blockchain_private_key: Optional[str] = None
    
    # AI/ML
    ai_model_path: str = "./models/"
    ai_confidence_threshold: float = 0.7
    ai_analysis_interval: int = 300
    
    # Monitoring
    log_level: str = "INFO"
    log_file: str = "./logs/app.log"
    prometheus_enabled: bool = True
    prometheus_port: int = 9090
    
    # File Upload
    max_file_size: int = 10485760  # 10MB
    allowed_file_types: List[str] = [
        "image/jpeg", "image/png", "image/gif", "application/pdf"
    ]
    
    # Geofencing
    default_safe_zone_radius: int = 1000  # meters
    geofence_update_interval: int = 60  # seconds
    
    # Emergency Services
    emergency_phone_number: str = "+911234567890"
    police_phone_number: str = "100"
    medical_phone_number: str = "108"
    fire_phone_number: str = "101"
    
    # API Keys
    google_maps_api_key: Optional[str] = None
    weather_api_key: Optional[str] = None
    
    # Backup
    backup_enabled: bool = True
    backup_interval: int = 86400  # 24 hours
    backup_retention_days: int = 30
    backup_s3_bucket: Optional[str] = None
    
    # SSL/TLS
    ssl_enabled: bool = False
    ssl_cert_path: Optional[str] = None
    ssl_key_path: Optional[str] = None
    
    # Cache
    cache_ttl: int = 3600  # 1 hour
    cache_max_size: int = 1000
    
    # Session
    session_secret: str = "your-session-secret"
    session_timeout: int = 1800  # 30 minutes
    
    # Webhook
    webhook_secret: str = "your-webhook-secret"
    webhook_timeout: int = 30
    
    # Development
    swagger_enabled: bool = True
    redoc_enabled: bool = True
    profiling_enabled: bool = False
    
    @validator('cors_origins', pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v
    
    @validator('allowed_file_types', pre=True)
    def parse_allowed_file_types(cls, v):
        if isinstance(v, str):
            return [file_type.strip() for file_type in v.split(',')]
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()

# Environment-specific configurations
class DevelopmentSettings(Settings):
    """Development environment settings"""
    debug: bool = True
    log_level: str = "DEBUG"
    swagger_enabled: bool = True
    redoc_enabled: bool = True

class ProductionSettings(Settings):
    """Production environment settings"""
    debug: bool = False
    log_level: str = "WARNING"
    swagger_enabled: bool = False
    redoc_enabled: bool = False
    ssl_enabled: bool = True
    prometheus_enabled: bool = True

class TestingSettings(Settings):
    """Testing environment settings"""
    debug: bool = True
    database_url: str = "postgresql://test:test@localhost:5432/tourist_safety_test"
    redis_url: str = "redis://localhost:6379/1"
    log_level: str = "ERROR"

def get_settings() -> Settings:
    """Get settings based on environment"""
    env = os.getenv("NODE_ENV", "development").lower()
    
    if env == "production":
        return ProductionSettings()
    elif env == "testing":
        return TestingSettings()
    else:
        return DevelopmentSettings()
