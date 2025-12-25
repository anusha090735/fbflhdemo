from pydantic import BaseModel, EmailStr
from typing import Optional

# -------------------------------------------------
# AUTH SCHEMAS
# -------------------------------------------------

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    class Config:
        from_attributes = True


# -------------------------------------------------
# PROFILE SCHEMAS (TABLE: profile)
# -------------------------------------------------

class ProfileBase(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None

    dob: Optional[str] = None
    mobile: Optional[str] = None

    address: Optional[str] = None
    city: Optional[str] = None
    pincode: Optional[str] = None

    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    ifsc: Optional[str] = None


class ProfileCreate(ProfileBase):
    user_id: int


class ProfileUpdate(ProfileBase):
    pass


class ProfileResponse(ProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
