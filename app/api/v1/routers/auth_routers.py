from fastapi import APIRouter, HTTPException, Depends, Response
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import EmailStr
from datetime import datetime, timezone, timedelta

from app.api.v1.schemas.auth_schemas import RegisterRequest, VerifyEmailRequest, LoginRequest,Token
from app.api.v1.schemas.common_schemas import Msg
from app.models.user_model import User, EmailVerification
from app.core.security import get_password_hash, verify_password, create_access_token, verify_token
from app.api.deps import get_db, get_current_user
from app.services.otp_services import generate_otp, expiry
from app.services.email_services import send_html_email
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/resend-otp")
def resend_otp(email: str, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email==email))
    if not user:
        raise HTTPException(status_code=404,detail="User Not Found!")

    code = generate_otp()
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
    new_verification = EmailVerification(
        user_id = user.id,
        code = code,
        expires_at=expires_at,
        used = False
    )
    db.add(new_verification)
    db.commit()
    db.refresh(new_verification)

    send_html_email(
        to_email=user.email,
        subject="Your OTP Code",
        template_name="verify.html",
        context={"code":code,"expires_at":expires_at}
    )
    return {"message":"New OTP Sent Successfully!"}


@router.post("/register", response_model=Msg)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where((User.email==data.email) | (User.username == data.username)))
    if exists:
        raise HTTPException(status_code=400, detail="User with this email/username already exists")
    user = User(
        email = data.email,
        username = data.username,
        name = data.name,
        surname = data.surname,
        hashed_password = get_password_hash(data.validated_password),
        is_active = True,
        is_verified = False 
    )
    db.add(user)
    db.flush()
    code = generate_otp()
    ver = EmailVerification(user_id=user.id, code=code, expires_at=expiry(10))
    db.add(ver)
    db.commit()

    send_html_email(
        to_email=user.email,
        subject="Verify your email - Spy Cat Agency",
        template_name="verify.html",
        context={"username":user.username,"code": code}
    )
    return {"message":"Registration Successfully! Please Verify Your Email with the OTP Sent"}

@router.post("/verify",response_model=Msg)
def verify_email(data:VerifyEmailRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email==data.email))
    if not user:
        raise HTTPException(status_code=404, detail="User Not Found!")
    ver = db.scalar(
        select(EmailVerification).where(
            EmailVerification.user_id==user.id,
            EmailVerification.code==data.code,
            EmailVerification.used==False,
        ).order_by(EmailVerification.id.desc())
    )
    if not ver or ver.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Invalid or Expired Code!")
    ver.used = True
    user.is_verified = True
    db.add_all([ver,user])
    db.commit()
    return {"message":"Email Verified Successfully!"}

@router.post("/login",response_model=Token)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username==data.username))
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect Username or Password!")
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Email Not Verified!")
    
    token = create_access_token(user.id)

    return {"access_token": token, "token_type":"bearer"}






