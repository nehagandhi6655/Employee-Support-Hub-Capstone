from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# User registration request
class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# User login request
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# User information returned by the API
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# JWT authentication response
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"