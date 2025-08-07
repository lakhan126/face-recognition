# Zone Access Authentication System

A FastAPI backend for a zone-access authentication system with two modes: facial recognition and PIN fallback.

## Features

- **Facial Recognition Authentication**: Authenticate users by comparing their face with stored encodings.
- **PIN Authentication**: Fallback authentication method using PIN with optional face logging.
- **User Registration**: Register new users with face encoding and PIN.
- **Authentication Logging**: Log all authentication attempts with details.
- **API Documentation**: Auto-generated Swagger documentation.

## Requirements

- Python 3.8+
- Dependencies listed in `requirements.txt`

## Installation

1. Clone the repository:

```bash
git clone <repository-url>
cd face-recognition
```

2. Create a virtual environment and activate it:

```bash
python -m venv venv
# On Windows
 source venv/Scripts/activate
# On Unix or MacOS
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

> **Note**: The `face_recognition` package requires `dlib` which may need additional system dependencies. See [face_recognition installation guide](https://github.com/ageitgey/face_recognition#installation) for details.
> 
> **Windows Users**: 
> - For automated installation, you can use either:
>   - Run the Python wrapper script: `python install.py`
>   - Run the batch script directly: `windows_install.bat`
> - If you encounter issues, refer to the [Windows Installation Guide](windows_install_guide.md) for detailed instructions.

## Usage

1. Start the server:

```bash
uvicorn app.main:app --reload
```

2. Access the API documentation at `http://localhost:8000/docs`

## API Endpoints

### Authentication

- **POST /auth/face**: Authenticate using facial recognition
  - Accepts image file or base64 encoded image
  - Returns authentication status and user ID if successful

- **POST /auth/pin**: Authenticate using PIN
  - Accepts PIN and optional face image
  - Returns authentication status and user ID if successful

### User Management

- **POST /register**: Register a new user
  - Accepts user ID, name, PIN, and face image
  - Returns registration status

- **GET /users/{user_id}**: Get user details
  - Returns user information

### Logging

- **GET /logs**: Get authentication logs
  - Optional user_id parameter to filter logs by user
  - Returns list of authentication logs

## Project Structure

```
/app
  ├── main.py           # Main FastAPI application
  ├── models.py         # Pydantic models for request/response
  ├── auth/             # Authentication endpoints
  │   ├── face.py       # Face authentication
  │   └── pin.py        # PIN authentication
  ├── services/         # Business logic
  │   ├── face_service.py  # Face authentication service
  │   ├── pin_service.py   # PIN authentication service
  ├── utils/            # Utility functions
  │   └── image_utils.py   # Image processing utilities
  ├── db/               # Database models and connection
  │   ├── database.py      # Database connection
  │   └── user_model.py    # User and AuthLog models
  └── logs/             # Application logs
/images                 # Stored face images
```

## Security Considerations

- PINs are hashed using bcrypt before storage
- Face encodings are stored securely
- All authentication attempts are logged
- CORS is enabled for all origins (can be restricted in production)

## License

[MIT](LICENSE)