from sqlalchemy.orm import Session
import logging
from datetime import datetime
import os
from passlib.context import CryptContext

from ..db.user_model import User, AuthLog
from ..utils.image_utils import get_face_encoding, compare_faces, save_image
from .face_service import log_auth_attempt

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Password context for hashing and verifying PINs
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_pin(pin: str):
    """Hash PIN using bcrypt
    
    Args:
        pin: PIN to hash
        
    Returns:
        str: Hashed PIN
    """
    return pwd_context.hash(pin)


def verify_pin(plain_pin: str, hashed_pin: str):
    """Verify PIN against hash
    
    Args:
        plain_pin: Plain PIN
        hashed_pin: Hashed PIN
        
    Returns:
        bool: True if PIN matches hash, False otherwise
    """
    return pwd_context.verify(plain_pin, hashed_pin)


async def authenticate_pin(db: Session, pin: str, image_data=None):
    """Authenticate user using PIN
    
    Args:
        db: Database session
        pin: PIN to verify
        image_data: Optional image data (base64 string)
        
    Returns:
        tuple: (success, user_id, message)
    """
    try:
        # Find user with matching PIN
        users = db.query(User).all()
        
        # Save image if provided
        image_path = None
        if image_data:
            image_path = save_image(image_data, is_base64=True)
        
        # Check PIN for each user
        for user in users:
            if verify_pin(pin, user.pin):
                # PIN matches
                face_match = False
                details = {"pin_match": True}
                
                # If image provided, try to match face as well (optional)
                if image_path:
                    face_encoding = get_face_encoding(image_path=image_path)
                    if face_encoding is not None:
                        known_encoding = user.get_face_encoding()
                        if known_encoding is not None:
                            face_match = compare_faces(known_encoding, face_encoding)
                    
                    details["face_match"] = face_match
                
                # Log successful authentication
                log_auth_attempt(db, user.id, "pin", True, image_path, details)
                
                return True, user.user_id, "PIN authenticated", user
        
        # No matching PIN found
        log_auth_attempt(db, None, "pin", False, image_path, {"error": "Invalid PIN"})
        return False, None, "Invalid PIN", None
    
    except Exception as e:
        logger.error(f"Error authenticating PIN: {str(e)}")
        return False, None, f"Authentication error: {str(e)}", None