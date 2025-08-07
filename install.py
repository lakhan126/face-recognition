import os
import subprocess
import sys

def run_batch_file():
    """Run the windows_install.bat file using subprocess"""
    print("Running Windows installation script...")
    
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Path to the batch file
    batch_file = os.path.join(script_dir, "windows_install.bat")
    
    # Check if the batch file exists
    if not os.path.exists(batch_file):
        print(f"Error: Could not find {batch_file}")
        return 1
    
    try:
        # Run the batch file
        result = subprocess.run(batch_file, shell=True, check=True)
        return result.returncode
    except subprocess.CalledProcessError as e:
        print(f"Error: The installation script failed with error code {e.returncode}")
        return e.returncode
    except Exception as e:
        print(f"Error: An unexpected error occurred: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(run_batch_file())