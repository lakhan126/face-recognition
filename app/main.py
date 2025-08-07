from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Body, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import os
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

# Import database and models
from .db.database import get_db, init_db, UPLOAD_FOLDER
from .db.user_model import User, AuthLog, save_image_locally

# Import services
from .services.face_service import authenticate_face, log_auth_attempt
from .services.pin_service import hash_pin, verify_pin
from .utils.image_utils import get_face_encoding, process_image

# Import models
from .models import UserCreate, UserResponse, AuthResponse, AuthLogResponse

# Ensure all required directories exist
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")

# Create all necessary directories
os.makedirs(LOG_DIR, exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, "profile_images"), exist_ok=True)
os.makedirs(os.path.join(UPLOAD_FOLDER, "auth_logs"), exist_ok=True)

# Configure logging
log_file = os.path.join(LOG_DIR, "app.log")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, mode='a'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Face Recognition API",
    description="API for face recognition with local storage and PostgreSQL",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Import authentication routers
from .auth import face as face_router
from .auth import pin as pin_router

# Include authentication routers
app.include_router(face_router.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(pin_router.router, prefix="/api/v1", tags=["Authentication"])


@app.on_event("startup")
async def startup_event():
    """Initialize the application and database"""
    try:
        init_db()
        logger.info("Application startup: Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}", exc_info=True)
        raise


@app.get("/", tags=["Root"])
async def read_root():
    """Root endpoint with basic API information"""
    return {
        "message": "Welcome to the Face Recognition API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    request: Request,
    user_id: str = Form(...),
    name: str = Form(...),
    pin: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Register a new user with face and PIN authentication
    
    Args:
        request: FastAPI request object
        user_id: Unique user identifier
        name: User's full name
        pin: 4-6 digit PIN code
        file: Face image file (JPEG/PNG)
        db: Database session
        
    Returns:
        AuthResponse with registration status
    """
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.user_id == user_id).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"User with ID {user_id} already exists"
            )
        
        # Validate PIN
        if not pin.isdigit() or len(pin) < 4 or len(pin) > 6:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="PIN must be 4-6 digits"
            )
        
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an image (JPEG/PNG)"
            )
        
        # Read image data
        image_data = await file.read()
        
        # Process and validate image
        image_array = process_image(image_data)
        if image_array is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or corrupted image"
            )
        
        # Get face encoding
        face_encoding = get_face_encoding(image_array)
        if face_encoding is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No face detected in the image"
            )
        
        # Create new user
        new_user = User(
            user_id=user_id,
            name=name,
            pin=hash_pin(pin)
        )
        
        # Save face encoding
        new_user.set_face_encoding(face_encoding)
        
        # Save profile image
        new_user.save_profile_image(image_data)
        
        # Save to database
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        # Log the registration
        log_auth_attempt(
            db=db,
            user_id=new_user.id,
            method="registration",
            success=True,
            image_data=image_data,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get('user-agent')
        )
        
        # Return success response
        return AuthResponse(
            status="success",
            message="User registered successfully",
            user_id=user_id
        )
        
    except HTTPException as e:
        # Re-raise HTTP exceptions
        raise e
    except Exception as e:
        logger.error(f"Error in user registration: {str(e)}", exc_info=True)
        return AuthResponse(
            status="error",
            message=f"Registration failed: {str(e)}"
        )


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    """Get user by ID
    
    Args:
        user_id: User ID
        db: Database session
        
    Returns:
        UserResponse: User data
    """
    user = db.query(User).filter(User.user_id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.get("/logs", response_model=list[AuthLogResponse])
def get_logs(user_id: Optional[str] = None, db: Session = Depends(get_db)):
    """Get authentication logs
    
    Args:
        user_id: Optional user ID to filter logs
        db: Database session
        
    Returns:
        list[AuthLogResponse]: List of authentication logs
    """
    if user_id:
        user = db.query(User).filter(User.user_id == user_id).first()
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        logs = db.query(AuthLog).filter(AuthLog.user_id == user.id).all()
    else:
        logs = db.query(AuthLog).all()
    
    return logs