@echo off
echo Installing Face Recognition System dependencies for Windows
echo ========================================================

echo Checking prerequisites...

echo Checking for CMake installation...
where cmake >nul 2>nul
if %errorlevel% neq 0 (
    echo CMake is not installed or not in PATH. CMake is required for building dlib.
    echo Please install CMake from https://cmake.org/download/
    echo Make sure to add CMake to your system PATH during installation.
    echo After installing CMake, run this script again.
    echo For more details, see windows_install_guide.md
    pause
    exit /b 1
)
echo CMake found.

echo Checking for Visual C++ Build Tools...
if not exist "C:\Program Files (x86)\Microsoft Visual Studio" (
    echo Visual C++ Build Tools appear to be missing.
    echo Please download and install Visual Studio Build Tools from:
    echo https://visualstudio.microsoft.com/visual-cpp-build-tools/
    echo During installation, select "Desktop development with C++"
    echo After installing Visual C++ Build Tools, run this script again.
    echo For more details, see windows_install_guide.md
    pause
    exit /b 1
)
echo Visual C++ Build Tools found.

echo All prerequisites satisfied. Proceeding with installation...

echo Step 1: Installing numpy (required for dlib)
pip install numpy

echo Step 2: Attempting to install dlib...
echo This may take some time.
pip install dlib

if %errorlevel% neq 0 (
    echo Standard dlib installation failed. Attempting to install using pre-built wheel...
    
    REM Get Python version
    for /f "tokens=2" %%V in ('python --version 2^>^&1') do set PYTHON_VERSION=%%V
    echo Detected Python version: %PYTHON_VERSION%
    
    REM Extract major.minor version
    for /f "tokens=1,2 delims=." %%a in ("%PYTHON_VERSION%") do (
        set PYTHON_MAJOR=%%a
        set PYTHON_MINOR=%%b
    )
    
    echo Using pre-built wheel for Python %PYTHON_MAJOR%.%PYTHON_MINOR%
    
    if "%PYTHON_MAJOR%.%PYTHON_MINOR%"=="3.10" (
        pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp310-cp310-win_amd64.whl
    ) else if "%PYTHON_MAJOR%.%PYTHON_MINOR%"=="3.9" (
        pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp39-cp39-win_amd64.whl
    ) else if "%PYTHON_MAJOR%.%PYTHON_MINOR%"=="3.8" (
        pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp38-cp38-win_amd64.whl
    ) else if "%PYTHON_MAJOR%.%PYTHON_MINOR%"=="3.7" (
        pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp37-cp37m-win_amd64.whl
    ) else (
        echo No pre-built wheel available for Python %PYTHON_MAJOR%.%PYTHON_MINOR%
        echo Please refer to windows_install_guide.md for manual installation steps
        pause
        exit /b 1
    )
    
    if %errorlevel% neq 0 (
        echo Pre-built wheel installation also failed.
        echo Please refer to windows_install_guide.md for manual installation steps.
        pause
        exit /b 1
    )
)

echo Step 3: Installing face_recognition
pip install face_recognition

if %errorlevel% neq 0 (
    echo Failed to install face_recognition.
    echo Please refer to windows_install_guide.md for manual installation steps.
    pause
    exit /b 1
)

echo Step 4: Installing remaining dependencies
pip install fastapi==0.95.1 uvicorn==0.22.0 pydantic==1.10.7 sqlalchemy==2.0.12 passlib==1.7.4 python-multipart==0.0.6 pillow==9.5.0 python-jose==3.3.0 python-dotenv==1.0.0 bcrypt==4.0.1

echo
echo ========================================================
echo Installation complete!
echo
echo To verify the installation, run the following command:
echo python -c "import face_recognition; print('face_recognition successfully installed!')" 
echo
echo If you encounter any issues, please refer to windows_install_guide.md
echo ========================================================
pause