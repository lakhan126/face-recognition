import subprocess
import sys

def install_dependencies():
    # Install CMake if not present
    subprocess.run([sys.executable, "-m", "pip", "install", "cmake"], check=True)
    
    # Install dlib
    subprocess.run([sys.executable, "-m", "pip", "install", "dlib"], check=True)
    
    # Install face_recognition_models
    subprocess.run([
        sys.executable, 
        "-m", 
        "pip", 
        "install", 
        "git+https://github.com/ageitgey/face_recognition_models"
    ], check=True)
    
    # Install remaining requirements
    subprocess.run([
        sys.executable, 
        "-m", 
        "pip", 
        "install", 
        "-r", 
        "requirements.txt"
    ], check=True)

if __name__ == "__main__":
    install_dependencies()
