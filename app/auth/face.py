from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional

from ..db.database import get_db
from ..models import AuthResponse
from ..services.face_service import authenticate_face

router = APIRouter()


@router.post("/face", response_model=AuthResponse)
async def face_auth(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Authenticate user using facial recognition
    
    Args:
        file: Image file (JPEG/PNG)
        db: Database session
        
    Returns:
        AuthResponse: Authentication response with status, user_id, and message
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Process file upload
        contents = await file.read()
        success, user_id, message, user = await authenticate_face(db, contents)
        
        # Return response
        if success and user:
            return AuthResponse(
                status="success",
                user_id=user_id,
                name=user.name,
                message=message
            )
        else:
            return AuthResponse(
                status="error",
                message=message
            )
    
    except Exception as e:
        return AuthResponse(
            status="error",
            message=f"Authentication failed: {str(e)}"
        )