from pydantic import BaseModel, EmailStr, Field
import re

PASSWORD_REGEX = re.compile(r"""
    ^(?=.*[A-Z])
    (?=.*\d)
    (?=.*[!@#$%^&*()_+\-=[\]{};':"\\|,.<>/?])
    .{8,}$
""", re.VERBOSE)

class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50)
    name: str
    surname: str
    password: str

    @classmethod
    def validate_password(cls, v: str) -> str:
        if not PASSWORD_REGEX.match(v):
            raise ValueError("Password does not meet complexity requirements")
        return v
    
    @property
    def validated_password(self) -> str:
        return self.validate_password(self.password)

class VerifyEmailRequest(BaseModel):
    email: EmailStr
    code: str

class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'

class LoginRequest(BaseModel):
    username: str
    password: str







