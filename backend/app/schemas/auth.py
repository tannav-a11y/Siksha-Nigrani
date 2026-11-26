"""
Shiksha Nigrani - Authentication & User Pydantic Schemas
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class RoleSchema(BaseModel):
    id: str
    name: str
    description: Optional[str] = None

    class Config:
        from_attributes = True


class UserProfileSchema(BaseModel):
    full_name: str
    preferred_language: str = "hi"
    district: Optional[str] = None
    block: Optional[str] = None

    class Config:
        from_attributes = True


class UserRegisterRequest(BaseModel):
    phone: str = Field(..., min_length=10, max_length=15, description="10-digit mobile number")
    email: Optional[EmailStr] = None
    password: str = Field(..., min_length=8, description="Minimum 8 characters")
    full_name: str = Field(..., min_length=2, max_length=100)
    preferred_language: str = "hi"
    district: Optional[str] = "Patna"
    block: Optional[str] = None
    consent_given: bool = Field(..., description="Consent to Terms of Service & Privacy Policy")


class UserLoginRequest(BaseModel):
    phone_or_email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    full_name: str
    roles: List[str]


class UserResponse(BaseModel):
    id: str
    phone: str
    email: Optional[str] = None
    is_active: bool
    is_verified: bool
    roles: List[RoleSchema]
    profile: Optional[UserProfileSchema] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RequestOTPRequest(BaseModel):
    phone: str


class VerifyOTPRequest(BaseModel):
    phone: str
    otp: str
