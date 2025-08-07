# Windows Installation Guide for Face Recognition System

## Quick Start

For convenience, two installation methods have been provided to automate the process:

### Option 1: Python Wrapper Script (Recommended)

```bash
# Run the Python installation wrapper (must be run from an activated virtual environment)
python install.py
```

### Option 2: Batch Script Directly

```bash
# Run the batch script directly (must be run from an activated virtual environment)
windows_install.bat
```

The script will:
1. Check for required prerequisites (CMake and Visual C++ Build Tools)
2. Install numpy (required for dlib)
3. Attempt to install dlib using standard method
4. If standard installation fails, try using a pre-built wheel matching your Python version
5. Install face_recognition
6. Install all remaining project dependencies

If the script encounters errors that it cannot resolve automatically, it will provide guidance and you can continue with the manual installation steps below.

## Installation Issues with face_recognition on Windows

The `face_recognition` library depends on `dlib`, which can be challenging to install on Windows. Here's a step-by-step guide to resolve installation issues:

### Prerequisites

1. **Install Visual C++ Build Tools**:
   - Download and install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
   - During installation, select "Desktop development with C++"

2. **Install CMake**:
   - Download and install [CMake](https://cmake.org/download/)
   - Make sure to add CMake to your system PATH during installation

### Installation Method 1: Using pre-built wheels

```bash
# Install dlib using a pre-built wheel
pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp310-cp310-win_amd64.whl

# Then install face_recognition
pip install face_recognition
```

Note: Replace the dlib wheel URL with one that matches your Python version. The example above is for Python 3.10.

### Installation Method 2: Manual installation

```bash
# Install numpy first
pip install numpy

# Install dlib
pip install dlib

# Install face_recognition
pip install face_recognition
```

### Alternative: Use a conda environment

Using conda can simplify the installation process:

```bash
# Create a new conda environment
conda create -n face_recognition_env python=3.8
conda activate face_recognition_env

# Install dlib and face_recognition
conda install -c conda-forge dlib
pip install face_recognition
```

### Installing Other Dependencies

After successfully installing dlib and face_recognition, install the remaining dependencies:

```bash
pip install fastapi==0.95.1 uvicorn==0.22.0 pydantic==1.10.7 sqlalchemy==2.0.12 passlib==1.7.4 python-multipart==0.0.6 pillow==9.5.0 python-jose==3.3.0 python-dotenv==1.0.0 bcrypt==4.0.1
```

## Troubleshooting

- If you encounter "Microsoft Visual C++ 14.0 or greater is required" error, make sure you've installed Visual Studio Build Tools correctly.
- If CMake errors occur, ensure CMake is properly installed and added to your PATH.
- For memory errors during dlib installation, try installing a pre-built wheel as shown in Method 1.

## Docker Alternative

If you continue to face installation issues, consider using Docker:

```dockerfile
FROM python:3.9

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libglib2.0-0

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Save this as `Dockerfile` and run:

```bash
docker build -t face-recognition-app .
docker run -p 8000:8000 face-recognition-app
```