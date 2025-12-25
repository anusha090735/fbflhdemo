from sqlalchemy.orm import Session
from passlib.context import CryptContext

import models
import schemas

# -------------------------------------------------
# PASSWORD HASHING CONFIG
# -------------------------------------------------

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# -------------------------------------------------
# PASSWORD HELPERS
# -------------------------------------------------

def hash_password(password: str) -> str:
    """
    Hash plain password using bcrypt
    """
    # Truncate password to 72 bytes as required by bcrypt
    password = password.encode('utf-8')[:72].decode('utf-8', errors='ignore')
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify plain password against hashed password
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


# -------------------------------------------------
# CREATE USER (SIGNUP)
# -------------------------------------------------

def create_user(db: Session, user: schemas.UserCreate):
    """
    Create a new user if email does not already exist
    """

    existing_user = (
        db.query(models.User)
        .filter(models.User.email == user.email)
        .first()
    )

    if existing_user:
        return None

    new_user = models.User(
        name=user.name,
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# -------------------------------------------------
# AUTHENTICATE USER (LOGIN)
# -------------------------------------------------

def authenticate_user(db: Session, email: str, password: str):
    """
    Authenticate user by email & password
    """

    user = (
        db.query(models.User)
        .filter(models.User.email == email)
        .first()
    )

    if not user:
        return None

    if not verify_password(password, user.password):
        return None

    return user
