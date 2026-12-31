from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from auth import create_access_token, verify_google_id_token
from database import get_db
from models import User
from schemas import GoogleAuthRequest, GoogleAuthResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/google", response_model=GoogleAuthResponse)
def google_login(payload: GoogleAuthRequest, db: Session = Depends(get_db)):
    """Validate a Google ID token, then create or log in the matching user."""
    claims = verify_google_id_token(payload.credential)

    sub = claims["sub"]
    email = claims["email"].strip().lower()
    name = claims.get("name")
    picture = claims.get("picture")
    email_verified = bool(claims.get("email_verified", False))

    user = db.scalar(select(User).where(User.google_sub == sub))
    is_new_user = user is None

    if user is None:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(
                google_sub=sub,
                email=email,
                name=name,
                picture=picture,
                email_verified=email_verified,
            )
            db.add(user)
        else:
            # Existing account with the same email: link this Google identity.
            user.google_sub = sub
            user.email_verified = email_verified

    if name:
        user.name = name
    if picture:
        user.picture = picture
    user.last_login_at = datetime.now(timezone.utc)

    try:
        db.commit()
    except IntegrityError:
        # Concurrent request created/linked the same user first.
        db.rollback()
        user = db.scalar(select(User).where(User.google_sub == sub)) or db.scalar(
            select(User).where(User.email == email)
        )
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not create or log in user",
            )
        is_new_user = False
        user.last_login_at = datetime.now(timezone.utc)
        db.commit()

    db.refresh(user)
    access_token, expires_in = create_access_token(user.id)
    return GoogleAuthResponse(
        access_token=access_token,
        expires_in=expires_in,
        is_new_user=is_new_user,
        user=UserResponse.model_validate(user),
    )
