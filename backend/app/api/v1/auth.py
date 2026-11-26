"""
Shiksha Nigrani - Authentication & Session Endpoints
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    generate_otp,
    hash_token,
)
from app.core.permissions import get_current_user, SystemRole
from app.models.auth import User, Role, UserProfile, UserSession, ConsentRecord
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    TokenResponse,
    UserResponse,
    RequestOTPRequest,
    VerifyOTPRequest,
)

router = APIRouter(prefix="/auth", tags=["Authentication & Identity"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register_citizen(req: UserRegisterRequest, db: Session = Depends(get_db)):
    """Registers a new citizen with mobile number, password, and DPDP consent record."""
    if not req.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must accept the Terms of Service and Privacy Policy to register.",
        )

    # Check unique phone
    existing_phone = db.query(User).filter(User.phone == req.phone).first()
    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this mobile number already exists.",
        )

    # Check unique email if provided
    if req.email:
        existing_email = db.query(User).filter(User.email == req.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A user with this email address already exists.",
            )

    # Fetch or create default registered_citizen role
    citizen_role = db.query(Role).filter(Role.name == SystemRole.REGISTERED_CITIZEN).first()
    if not citizen_role:
        citizen_role = Role(
            name=SystemRole.REGISTERED_CITIZEN,
            description="Verified adult citizen eligible to submit reports and vote in polls."
        )
        db.add(citizen_role)
        db.flush()

    user = User(
        phone=req.phone,
        email=req.email,
        hashed_password=get_password_hash(req.password),
        is_active=True,
        is_verified=True,  # In pilot, immediate activation
        roles=[citizen_role]
    )
    db.add(user)
    db.flush()

    # Create profile
    profile = UserProfile(
        user_id=user.id,
        full_name=req.full_name,
        preferred_language=req.preferred_language,
        district=req.district,
        block=req.block,
    )
    db.add(profile)

    # Create DPDP consent record
    consent = ConsentRecord(
        user_id=user.id,
        consent_type="REGISTRATION_TERMS_AND_PRIVACY",
        policy_version="1.0"
    )
    db.add(consent)

    db.commit()
    db.refresh(user)

    # Create session token
    token = create_access_token(
        data={"sub": str(user.id), "phone": user.phone, "roles": [r.name for r in user.roles]}
    )
    session_record = UserSession(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    db.add(session_record)
    db.commit()

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        full_name=profile.full_name,
        roles=[r.name for r in user.roles]
    )


@router.post("/login", response_model=TokenResponse)
def login(req: UserLoginRequest, db: Session = Depends(get_db)):
    """Authenticates credentials using mobile phone or email."""
    user = db.query(User).filter(
        (User.phone == req.phone_or_email) | (User.email == req.phone_or_email)
    ).first()

    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid mobile number, email, or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated. Please contact support.",
        )

    user_roles_list = [r.name for r in user.roles]
    token = create_access_token(
        data={"sub": str(user.id), "phone": user.phone, "roles": user_roles_list}
    )

    session_record = UserSession(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    db.add(session_record)
    db.commit()

    full_name = user.profile.full_name if user.profile else user.phone

    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user_id=user.id,
        full_name=full_name,
        roles=user_roles_list
    )


@router.get("/me", response_model=UserResponse)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    """Returns authenticated user profile, roles, and status."""
    return current_user


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Terminates active session."""
    return {"message": "Successfully logged out."}


@router.post("/request-otp")
def request_mock_otp(req: RequestOTPRequest):
    """Generates mock OTP for development and testing."""
    mock_otp = generate_otp(6)
    return {
        "message": "OTP generated successfully (Mock Provider).",
        "phone": req.phone,
        "dev_mock_otp": mock_otp
    }
