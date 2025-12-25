from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

import models
import schemas
from database import engine, get_db
import auth_repo

# ----------------------------------
# APP INITIALIZATION
# ----------------------------------

app = FastAPI(title="FastAPI Backend")

# ----------------------------------
# CORS CONFIG (FLUTTER WEB SAFE)
# ----------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------------------------------
# CREATE TABLES (DEV ONLY)
# ----------------------------------

models.Base.metadata.create_all(bind=engine)

# ----------------------------------
# ROOT
# ----------------------------------

@app.get("/")
def root():
    return {"status": "Backend running with PostgreSQL 🚀"}

# ----------------------------------
# SIGNUP
# ----------------------------------

@app.post(
    "/signup",
    response_model=schemas.UserResponse,
    status_code=status.HTTP_201_CREATED
)
def signup(
    user: schemas.UserCreate,
    db: Session = Depends(get_db)
):
    try:
        new_user = auth_repo.create_user(db, user)

        if not new_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        return new_user

    except HTTPException:
        raise

    except SQLAlchemyError as e:
        db.rollback()
        print("❌ SIGNUP DB ERROR:", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        print("❌ SIGNUP ERROR:", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Signup failed"
        )

# ----------------------------------
# LOGIN
# ----------------------------------

@app.post(
    "/login",
    response_model=schemas.UserResponse
)
def login(
    user: schemas.UserLogin,
    db: Session = Depends(get_db)
):
    try:
        print("🔐 LOGIN ATTEMPT:", user.email)

        db_user = auth_repo.authenticate_user(
            db,
            user.email,
            user.password
        )

        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        print("✅ LOGIN SUCCESS:", db_user.id)
        return db_user

    except HTTPException:
        raise

    except SQLAlchemyError as e:
        print("❌ LOGIN DB ERROR:", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database error"
        )

    except Exception as e:
        print("❌ LOGIN ERROR:", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )

# ----------------------------------
# PROFILE ENDPOINTS
# ----------------------------------

@app.get("/profile/{user_id}", response_model=schemas.ProfileResponse)
def get_profile(user_id: int, db: Session = Depends(get_db)):
    profile = (
        db.query(models.Profile)
        .filter(models.Profile.user_id == user_id)
        .first()
    )

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    return profile


@app.post(
    "/profile",
    response_model=schemas.ProfileResponse,
    status_code=status.HTTP_201_CREATED
)
def create_profile(
    profile: schemas.ProfileCreate,
    db: Session = Depends(get_db)
):
    existing_profile = (
        db.query(models.Profile)
        .filter(models.Profile.user_id == profile.user_id)
        .first()
    )

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Profile already exists"
        )

    new_profile = models.Profile(**profile.dict())
    db.add(new_profile)
    db.commit()
    db.refresh(new_profile)

    return new_profile


@app.put("/profile/{user_id}", response_model=schemas.ProfileResponse)
def update_profile(
    user_id: int,
    profile_update: schemas.ProfileUpdate,
    db: Session = Depends(get_db)
):
    profile = (
        db.query(models.Profile)
        .filter(models.Profile.user_id == user_id)
        .first()
    )

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    for key, value in profile_update.dict(exclude_unset=True).items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)

    return profile
