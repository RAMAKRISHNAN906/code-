
"""
Runner script for the Comprehensive Plotting Application
Handles dependency checking and provides helpful error messages
"""

import sys
import subprocess
import pkg_resources
from importlib import import_module

def check_dependencies():
    """Check if all required dependencies are installed."""
    required_packages = [
        'matplotlib',
        'pandas', 
        'numpy',
        'openpyxl'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            import_module(package)
        except ImportError:
            missing_packages.append(package)
    
    return missing_packages

def install_packages(packages):
    """Install missing packages."""
    for package in packages:
        print(f"Installing {package}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        except subprocess.CalledProcessError:
            print(f"Failed to install {package}. Please install manually.")
            return False
    return True

def main():
    """Main function to run the application with dependency checking."""
    print("Comprehensive Plotting Application")
    print("=" * 40)
    
    # Check dependencies
    missing = check_dependencies()
    
    if missing:
        print(f"Missing required packages: {', '.join(missing)}")
        
        response = input("Would you like to install them automatically? (y/n): ")
        if response.lower() == 'y':
            if install_packages(missing):
                print("All packages installed successfully!")
            else:
                print("Please install the missing packages manually:")
                print("pip install matplotlib pandas numpy openpyxl")
                return
        else:
            print("Please install the required packages:")
            print("pip install -r requirements.txt")
            return
    
    # Import and run the application
    try:
        from plotting_app import PlottingApplication
        print("Starting application...")
        app = PlottingApplication()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        print("\nPlease ensure all dependencies are properly installed:")
        print("pip install -r requirements.txt")

if __name__ == "__main__":
    main()