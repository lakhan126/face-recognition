import os
import base64
import uuid
from datetime import datetime
import face_recognition
import numpy as np
from PIL import Image, ImageFile
import io
import logging
from typing import Optional, Tuple, Union, BinaryIO

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enable loading of truncated images
ImageFile.LOAD_TRUNCATED_IMAGES = True

# Create images directory if it doesn't exist
IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "images")
os.makedirs(IMAGE_DIR, exist_ok=True)


def process_image(image_data: Union[bytes, str]) -> Optional[np.ndarray]:
    """Process image data and return a numpy array
    
    Args:
        image_data: Image data as bytes or base64 string
        
    Returns:
        Optional[np.ndarray]: Processed image as numpy array or None if processing fails
    """
    try:
        # Handle base64 encoded image
        if isinstance(image_data, str) and ',' in image_data:
            # Remove data URL prefix if present
            image_data = image_data.split(',', 1)[1]
            image_data = base64.b64decode(image_data)
        
        # Convert bytes to image
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
            
        return np.array(image)
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}", exc_info=True)
        return None


def save_image(image_data: Union[bytes, str], is_base64: bool = False) -> str:
    """Save image to disk and return the path
    
    Args:
        image_data: Image data as bytes or base64 string
        is_base64: Whether the image_data is base64 encoded
        
    Returns:
        str: Path to saved image
    """
    try:
        # Generate a unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{uuid.uuid4()}.jpg"
        file_path = os.path.join(IMAGE_DIR, filename)
        
        # Process and save the image
        if is_base64:
            # Remove base64 prefix if present
            if "," in image_data:
                image_data = image_data.split(",")[1]
            
            # Decode base64 to binary
            image_binary = base64.b64decode(image_data)
            
            # Save the binary data to file
            with open(file_path, "wb") as f:
                f.write(image_binary)
        else:
            # Assume image_data is a file-like object
            with open(file_path, "wb") as f:
                f.write(image_data)
        
        logger.info(f"Image saved to {file_path}")
        return file_path
    
    except Exception as e:
        logger.error(f"Error saving image: {str(e)}")
        return None


def get_face_encoding(
    image_data: Union[bytes, str, np.ndarray],
    num_jitters: int = 1,
    model: str = 'small'
) -> Optional[np.ndarray]:
    """Extract face encoding from image data
    
    Args:
        image_data: Image data as bytes, base64 string, or numpy array
        num_jitters: Number of times to re-sample the face (higher is more accurate but slower)
        model: Which face detection model to use ('small' or 'large')
        
    Returns:
        Optional[np.ndarray]: Face encoding (128-dimensional vector) or None if no face found
    """
    try:
        # Process image data if not already a numpy array
        if not isinstance(image_data, np.ndarray):
            image = process_image(image_data)
            if image is None:
                return None
        else:
            image = image_data
        
        # Detect face locations
        face_locations = face_recognition.face_locations(
            image,
            model='hog'  # or 'cnn' for better accuracy but slower
        )
        
        if not face_locations:
            logger.warning("No faces found in the image")
            return None
            
        # Get face encodings for the first face found
        face_encodings = face_recognition.face_encodings(
            image,
            known_face_locations=face_locations,
            num_jitters=num_jitters,
            model=model
        )
        
        if not face_encodings:
            logger.warning("Could not extract face encodings")
            return None
            
        return face_encodings[0]
        
    except Exception as e:
        logger.error(f"Error in get_face_encoding: {str(e)}", exc_info=True)
        return None


def compare_faces(
    known_encoding: np.ndarray,
    unknown_encoding: np.ndarray,
    tolerance: float = 0.6,
    return_confidence: bool = False
) -> Union[bool, Tuple[bool, float]]:
    """Compare two face encodings with confidence score
    
    Args:
        known_encoding: Known face encoding (128-dimensional vector)
        unknown_encoding: Unknown face encoding to compare against
        tolerance: Distance threshold for considering faces as a match (0.0 to 1.0)
        return_confidence: If True, returns tuple of (match, confidence)
        
    Returns:
        Union[bool, Tuple[bool, float]]: Match result and optionally confidence score
        
    Note:
        - Lower distance means more similar faces
        - A good threshold is 0.6 (default in face_recognition library)
    """
    try:
        if known_encoding is None or unknown_encoding is None:
            if return_confidence:
                return False, 0.0
            return False
        
        # Calculate face distance (0.0 to 1.0, lower is more similar)
        face_distance = face_recognition.face_distance([known_encoding], unknown_encoding)[0]
        
        # Calculate confidence (1.0 - distance, scaled to 0.0-1.0)
        confidence = max(0.0, min(1.0, 1.0 - face_distance))
        
        # Determine match based on tolerance
        is_match = face_distance <= tolerance
        
        logger.debug(
            f"Face comparison - "
            f"Distance: {face_distance:.4f}, "
            f"Confidence: {confidence:.2%}, "
            f"Match: {is_match}"
        )
        
        if return_confidence:
            return is_match, confidence
            
        return is_match
        
        return matches[0] if matches else False
    
    except Exception as e:
        logger.error(f"Error comparing faces: {str(e)}")
        return False