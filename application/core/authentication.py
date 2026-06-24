from fastapi.security import OAuth2PasswordBearer
from fastapi import Depends, HTTPException, status
from datetime import datetime, timedelta
from typing import Optional, Annotated
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from ..config import settings
from ..orm.crud.auth_user import get_user, register_user
from ..orm.database import get_db

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    # Dummy function to satisfy imports
    return "guest_token"

def get_current_user(db: Session = Depends(get_db)):
    # BYPASS AUTHENTICATION
    # Always return a default "Guest" user
    guest_email = "guest@example.com"
    
    user = get_user(email=guest_email, db=db)
    if user is None:
        # Create guest user if not exists
        register_user(email=guest_email, password="guestpassword", db=db)
        user = get_user(email=guest_email, db=db)
        
    return user
