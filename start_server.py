#!/usr/bin/env python3
"""
Simple startup script for the Firestore Query API.
This script will help you get the server running quickly.
"""
import os
import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed."""
    print("Checking dependencies...")
    
    required_packages = [
        'fastapi',
        'uvicorn',
        'google-cloud-firestore',
        'google-generativeai',
        'pydantic',
        'python-dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"OK: {package}")
        except ImportError:
            print(f"ERROR: {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nInstalling missing packages: {', '.join(missing_packages)}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("All packages installed successfully!")
        except subprocess.CalledProcessError:
            print("ERROR: Failed to install packages. Please run: pip install -r requirements.txt")
            return False
    
    return True

def create_minimal_env():
    """Create a minimal .env file for testing."""
    if not os.path.exists('.env'):
        print("Creating minimal .env file...")
        
        env_content = """# Minimal configuration for testing
FIREBASE_PROJECT_ID=code-portal-web
FIREBASE_CREDENTIALS_PATH=./firebase-service-account.json
FIRESTORE_COLLECTION=users

# You need to add your Gemini API key here
GEMINI_API_KEY=your-gemini-api-key-here

GEMINI_MODEL=gemini-1.5-flash
MAX_QUERY_RESULTS=100
LOG_LEVEL=INFO
"""
        
        with open('.env', 'w') as f:
            f.write(env_content)
        
        print("Created .env file")
        print("Please edit .env and add your Gemini API key!")
        return False
    else:
        print(".env file already exists")
        return True

def check_firebase_credentials():
    """Check if Firebase credentials file exists."""
    creds_path = os.getenv('FIREBASE_CREDENTIALS_PATH', './firebase-service-account.json')
    
    if os.path.exists(creds_path):
        print(f"Firebase credentials found: {creds_path}")
        return True
    else:
        print(f"ERROR: Firebase credentials not found: {creds_path}")
        print("To get Firebase credentials:")
        print("1. Go to: https://console.firebase.google.com/project/code-portal-web/settings/serviceaccounts/adminsdk")
        print("2. Click 'Generate new private key'")
        print("3. Download and save as 'firebase-service-account.json'")
        return False

def start_server():
    """Start the FastAPI server."""
    print("\nStarting FastAPI server...")
    print("=" * 50)
    
    try:
        # Import and run the app
        from app.main import app
        import uvicorn
        
        print("Server starting at: http://localhost:8000")
        print("API docs at: http://localhost:8000/docs")
        print("Press Ctrl+C to stop the server")
        print("=" * 50)
        
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
        
    except ImportError as e:
        print(f"ERROR: Import error: {e}")
        print("Try running: pip install -r requirements.txt")
    except Exception as e:
        print(f"ERROR: Server error: {e}")

def main():
    """Main startup function."""
    print("Firestore Query API - Quick Start")
    print("=" * 50)
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("⚠️  python-dotenv not installed, using system environment variables")
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Create minimal env file if needed
    env_ready = create_minimal_env()
    
    # Check Firebase credentials
    firebase_ready = check_firebase_credentials()
    
    # Check Gemini API key
    gemini_key = os.getenv('GEMINI_API_KEY', '')
    if not gemini_key or gemini_key == 'your-gemini-api-key-here':
        print("❌ Gemini API key not set in .env file")
        print("📋 To get Gemini API key:")
        print("1. Go to: https://makersuite.google.com/app/apikey")
        print("2. Create a new API key")
        print("3. Add it to your .env file")
        gemini_ready = False
    else:
        print("Gemini API key configured")
        gemini_ready = True
    
    print("\nSetup Status:")
    print(f"   Dependencies: {'OK' if True else 'ERROR'}")
    print(f"   Environment: {'OK' if env_ready else 'ERROR'}")
    print(f"   Firebase: {'OK' if firebase_ready else 'ERROR'}")
    print(f"   Gemini: {'OK' if gemini_ready else 'ERROR'}")
    
    if env_ready and firebase_ready and gemini_ready:
        print("\nEverything is ready! Starting server...")
        start_server()
    else:
        print("\nPlease complete the setup above before starting the server.")
        print("\nQuick setup guide:")
        print("1. Get Firebase credentials (see instructions above)")
        print("2. Get Gemini API key (see instructions above)")
        print("3. Edit .env file with your credentials")
        print("4. Run this script again")

if __name__ == "__main__":
    main()
