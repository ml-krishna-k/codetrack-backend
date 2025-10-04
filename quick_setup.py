#!/usr/bin/env python3
"""
Quick setup script to get your Firestore Query API running.
"""
import os
import json
import subprocess
import sys

def install_requirements():
    """Install required packages."""
    print("📦 Installing required packages...")
    
    packages = [
        "fastapi==0.104.1",
        "uvicorn[standard]==0.24.0", 
        "google-cloud-firestore==2.13.1",
        "google-generativeai==0.3.2",
        "pydantic==2.5.0",
        "python-multipart==0.0.6",
        "python-dotenv==1.0.0",
        "pytest==7.4.3",
        "pytest-asyncio==0.21.1",
        "httpx==0.25.2"
    ]
    
    try:
        for package in packages:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        print("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def create_env_file():
    """Create .env file with your Firebase project details."""
    print("📝 Creating .env file...")
    
    env_content = """# Firebase Configuration
FIREBASE_PROJECT_ID=code-portal-web
FIREBASE_CREDENTIALS_PATH=./firebase-service-account.json
FIRESTORE_COLLECTION=users

# Google Gemini AI Configuration
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=gemini-1.5-flash

# Query Configuration
MAX_QUERY_RESULTS=100
LOG_LEVEL=INFO
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env file")
    return True

def create_firebase_credentials_template():
    """Create a template for Firebase credentials."""
    print("📋 Creating Firebase credentials template...")
    
    template = {
        "type": "service_account",
        "project_id": "code-portal-web",
        "private_key_id": "YOUR_PRIVATE_KEY_ID",
        "private_key": "-----BEGIN PRIVATE KEY-----\nYOUR_PRIVATE_KEY\n-----END PRIVATE KEY-----\n",
        "client_email": "firebase-adminsdk-xxxxx@code-portal-web.iam.gserviceaccount.com",
        "client_id": "YOUR_CLIENT_ID",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": "YOUR_CLIENT_X509_CERT_URL"
    }
    
    with open('firebase-service-account-template.json', 'w') as f:
        json.dump(template, f, indent=2)
    
    print("✅ Created firebase-service-account-template.json")
    return True

def main():
    """Main setup function."""
    print("🚀 Firestore Query API - Quick Setup")
    print("=" * 50)
    
    # Step 1: Install packages
    if not install_requirements():
        print("❌ Setup failed at package installation")
        return
    
    # Step 2: Create .env file
    create_env_file()
    
    # Step 3: Create Firebase template
    create_firebase_credentials_template()
    
    print("\n🎉 Setup completed!")
    print("\n📋 Next steps:")
    print("1. Get Firebase Admin SDK credentials:")
    print("   https://console.firebase.google.com/project/code-portal-web/settings/serviceaccounts/adminsdk")
    print("   - Click 'Generate new private key'")
    print("   - Download and save as 'firebase-service-account.json'")
    print()
    print("2. Get Gemini API key:")
    print("   https://makersuite.google.com/app/apikey")
    print("   - Create new API key")
    print("   - Copy the key")
    print()
    print("3. Edit .env file:")
    print("   - Replace 'your-gemini-api-key-here' with your actual key")
    print()
    print("4. Start the server:")
    print("   python start_server.py")
    print()
    print("5. Test the API:")
    print("   http://localhost:8000/docs")

if __name__ == "__main__":
    main()
