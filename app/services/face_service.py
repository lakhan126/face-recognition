from sqlalchemy.orm import Session
import logging
from datetime import datetime
import os
from fastapi import Request
from typing import Optional, Tuple, Dict, Any

from ..db.user_model import User, AuthLog, save_image_locally
from ..utils.image_utils import get_face_encoding, compare_faces

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def authenticate_face(
    db: Session, 
    image_data: bytes, 
    request: Optional[Request] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> Tuple[bool, Optional[str], str, Optional[User]]:
    """Authenticate user using facial recognition
    
    Args:
        db: Database session
        image_data: Raw image data in bytes
        request: Optional FastAPI request object for client details
        metadata: Optional additional metadata for logging
        
    Returns:
        tuple: (success: bool, user_id: Optional[str], message: str, user: Optional[User])
    """
    try:
        # Get client information if request is available
        client_ip = request.client.host if request else None
        user_agent = request.headers.get('user-agent') if request else None
        
        # Get face encoding from the image data
        face_encoding = get_face_encoding(image_data=image_data)
        if face_encoding is None:
            # Log failed authentication attempt
            log_auth_attempt(
                db=db,
                user_id=None,
                method="face",
                success=False,
                image_data=image_data,
                confidence=0.0,
                ip_address=client_ip,
                user_agent=user_agent,
                details={"error": "No face detected", **metadata} if metadata else {"error": "No face detected"}
            )
            return False, None, "No face detected in the image", None
        
        # Get all users from the database
        users = db.query(User).all()
        best_match = None
        highest_confidence = 0.0
        
        # Compare face with all users
        for user in users:
            known_encoding = user.get_face_encoding()
            if known_encoding is not None:
                # Compare faces and get confidence score
                match, confidence = compare_faces(known_encoding, face_encoding, return_confidence=True)
                if match and confidence > highest_confidence:
                    best_match = user
                    highest_confidence = confidence
        
        # Check if we found a match with sufficient confidence
        if best_match and highest_confidence >= 0.6:  # Adjust threshold as needed
            # Log successful authentication
            log_auth_attempt(
                db=db,
                user_id=best_match.id,
                method="face",
                success=True,
                image_data=image_data,
                confidence=highest_confidence,
                ip_address=client_ip,
                user_agent=user_agent,
                details={"confidence": highest_confidence, **metadata} if metadata else {"confidence": highest_confidence}
            )
            return True, best_match.user_id, f"Face recognized with {highest_confidence:.2f} confidence", best_match
        
        # If no match found or confidence too low
        log_auth_attempt(
            db=db,
            user_id=None,
            method="face",
            success=False,
            image_data=image_data,
            confidence=highest_confidence if best_match else 0.0,
            ip_address=client_ip,
            user_agent=user_agent,
            details={"error": "No matching face found", "confidence": highest_confidence, **metadata} 
            if metadata else {"error": "No matching face found", "confidence": highest_confidence}
        )
        return False, None, "Face not recognized", None
        
    except Exception as e:
        logger.error(f"Error in face authentication: {str(e)}", exc_info=True)
        return False, None, f"Authentication error: {str(e)}", None


def log_auth_attempt(
    db: Session, 
    user_id: Optional[int],
    method: str,
    success: bool,
    image_data: Optional[bytes] = None,
    confidence: Optional[float] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None
) -> AuthLog:
    """Log authentication attempt with enhanced details
    
    Args:
        db: Database session
        user_id: User ID if available
        method: Authentication method ('face' or 'pin')
        success: Authentication result
        image_data: Raw image data to save
        confidence: Confidence score for face recognition (0.0 to 1.0)
        ip_address: Client IP address
        user_agent: Client user agent string
        details: Additional details as a dictionary
        
    Returns:
        AuthLog: The created authentication log entry
    """
    try:
        auth_log = AuthLog(
            user_id=user_id,
            method=method,
            result=success,
            confidence=float(confidence) if confidence is not None else None,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        # Set details using the setter method to ensure proper JSON serialization
        if details is not None:
            auth_log.set_details(details)
        
        # Save the image if provided
        if image_data:
            auth_log.save_auth_image(image_data)
        
        db.add(auth_log)
        db.commit()
        db.refresh(auth_log)
        
        log_msg = (
            f"Auth attempt - User: {user_id or 'Unknown'}, "
            f"Method: {method}, Success: {success}"
        )
        if confidence is not None:
            log_msg += f", Confidence: {confidence:.2f}"
        logger.info(log_msg)
        
        return auth_log
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error logging auth attempt: {str(e)}", exc_info=True)
        raise