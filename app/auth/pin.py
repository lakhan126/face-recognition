from fastapi import APIRouter, Depends, HTTPException, Body
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..models import PinAuth, AuthResponse
from ..services.pin_service import authenticate_pin

router = APIRouter()


@router.post("/pin", response_model=AuthResponse)
async def pin_auth(
    pin_data: PinAuth = Body(...),
    db: Session = Depends(get_db)
):
    """Authenticate user using PIN
    
    Args:
        pin_data: PIN authentication data
        db: Database session
        
    Returns:
        AuthResponse: Authentication response
    """
    try:
        # Extract PIN and image from request
        pin = pin_data.pin
        image = pin_data.image  # Base64 encoded image
        
        # Authenticate using PIN
        success, user_id, message, _ = await authenticate_pin(db, pin, image)
        
        # Return response
        if success:
            return AuthResponse(status="success", user_id=user_id, message=message)
        else:
            return AuthResponse(status="error", message=message)
    
    except Exception as e:
        return AuthResponse(
            status="error",
            message=f"Authentication failed: {str(e)}"
        )