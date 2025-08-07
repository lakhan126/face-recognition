from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


class UserBase(BaseModel):
    """Base model for user data"""
    user_id: str
    name: str


class UserCreate(UserBase):
    """Model for user creation"""
    pin: str
    # Face image will be handled separately


class UserResponse(UserBase):
    """Model for user response"""
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PinAuth(BaseModel):
    """Model for PIN authentication"""
    pin: str
    # Image will be handled separately or as base64
    image: Optional[str] = None  # Base64 encoded image


class AuthResponse(BaseModel):
    """Model for authentication response"""
    status: str
    user_id: Optional[str] = None
    name: Optional[str] = None
    message: str


class AuthLogResponse(BaseModel):
    """Model for authentication log response"""
    id: int
    user_id: str
    timestamp: datetime
    method: str
    result: bool
    details: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)