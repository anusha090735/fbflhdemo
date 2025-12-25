from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    func
)
from sqlalchemy.orm import relationship
from database import Base

# -------------------------------------------------
# USERS TABLE (AUTHENTICATION)
# -------------------------------------------------

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), nullable=False)

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )

    password = Column(String(255), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # 🔗 one-to-one relationship with Profile
    profile = relationship(
        "Profile",
        back_populates="user",
        uselist=False,
        cascade="all, delete"
    )


# -------------------------------------------------
# PROFILE TABLE (USER DETAILS)
# -------------------------------------------------

class Profile(Base):
    __tablename__ = "profile"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    name = Column(String(100))
    email = Column(String(255), index=True)

    dob = Column(String(20))
    mobile = Column(String(20))

    address = Column(String)
    city = Column(String(100))
    pincode = Column(String(10))

    bank_name = Column(String(100))
    account_number = Column(String(50))
    ifsc = Column(String(20))

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # 🔗 back reference to User
    user = relationship(
        "User",
        back_populates="profile"
    )
