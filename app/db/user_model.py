from sqlalchemy import Column, Integer, String, LargeBinary, DateTime, Boolean, Float, ForeignKey, Text, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime
import numpy as np
import pickle
import json
import os
import uuid
from pathlib import Path

from .database import Base, UPLOAD_FOLDER


def save_image_locally(image_data, folder='users'):
    """Save image to local storage and return the relative path"""
    # Create folder if it doesn't exist
    save_dir = os.path.join(UPLOAD_FOLDER, folder)
    os.makedirs(save_dir, exist_ok=True)
    
    # Generate unique filename
    filename = f"{uuid.uuid4()}.jpg"
    filepath = os.path.join(folder, filename)
    full_path = os.path.join(UPLOAD_FOLDER, filepath)
    
    # Save the image
    with open(full_path, 'wb') as f:
        f.write(image_data)
    
    return filepath

class User(Base):
    """User model for storing user details"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)
    name = Column(String)
    pin = Column(String)  # Store hashed PIN
    face_encoding = Column(LargeBinary)  # Store face encoding as binary
    profile_image = Column(String, nullable=True)  # Path to profile image
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship with auth logs
    auth_logs = relationship("AuthLog", back_populates="user")
    
    def set_face_encoding(self, encoding):
        """Serialize face encoding to binary"""
        self.face_encoding = pickle.dumps(encoding)
    
    def get_face_encoding(self):
        """Deserialize face encoding from binary"""
        if self.face_encoding:
            return pickle.loads(self.face_encoding)
        return None
        
    def save_profile_image(self, image_data):
        """Save profile image to local storage and update the path"""
        if image_data:
            self.profile_image = save_image_locally(image_data, 'profile_images')
            return True
        return False


class AuthLog(Base):
    """Model for storing authentication logs"""
    __tablename__ = "auth_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    method = Column(String)  # 'face' or 'pin'
    result = Column(Boolean)  # True for success, False for failure
    image_path = Column(String, nullable=True)  # Path to stored image
    confidence = Column(Float, nullable=True)  # Confidence score for face recognition
    ip_address = Column(String(45), nullable=True)  # Store IPv6 addresses as well
    user_agent = Column(Text, nullable=True)  # Store browser/device info
    details = Column(Text, nullable=True)  # Additional details as JSON
    
    # Relationship with user
    user = relationship("User", back_populates="auth_logs")
    
    def save_auth_image(self, image_data):
        """Save authentication image to local storage and update the path"""
        if image_data:
            self.image_path = save_image_locally(image_data, 'auth_logs')
            return True
        return False
    
    def set_details(self, details_dict):
        """Set details as JSON"""
        self.details = json.dumps(details_dict)
    
    def get_details(self):
        """Get details from JSON"""
        if self.details:
            return json.loads(self.details)
        return {}