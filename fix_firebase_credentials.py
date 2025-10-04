#!/usr/bin/env python3
"""
Script to fix Firebase credentials issues and validate the JSON file.
"""
import os
import json
import base64
from pathlib import Path

def check_firebase_credentials():
    """Check and validate Firebase credentials file."""
    print("🔍 Checking Firebase credentials...")
    
    creds_path = os.getenv('FIREBASE_CREDENTIALS_PATH', './firebase-service-account.json')
    
    if not os.path.exists(creds_path):
        print(f"❌ Credentials file not found: {creds_path}")
        return False
    
    try:
        with open(creds_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"✅ File exists: {creds_path}")
        print(f"📏 File size: {len(content)} bytes")
        
        # Try to parse JSON
        try:
            creds = json.loads(content)
            print("✅ JSON format is valid")
        except json.JSONDecodeError as e:
            print(f"❌ Invalid JSON format: {e}")
            return False
        
        # Check required fields
        required_fields = [
            'type', 'project_id', 'private_key_id', 'private_key', 
            'client_email', 'client_id', 'auth_uri', 'token_uri'
        ]
        
        missing_fields = []
        for field in required_fields:
            if field not in creds:
                missing_fields.append(field)
        
        if missing_fields:
            print(f"❌ Missing required fields: {', '.join(missing_fields)}")
            return False
        
        print("✅ All required fields present")
        
        # Check project ID
        if creds.get('project_id') != 'code-portal-web':
            print(f"⚠️  Project ID mismatch: {creds.get('project_id')} (expected: code-portal-web)")
        
        # Check private key format
        private_key = creds.get('private_key', '')
        if not private_key.startswith('-----BEGIN PRIVATE KEY-----'):
            print("❌ Invalid private key format")
            return False
        
        if not private_key.endswith('-----END PRIVATE KEY-----\n'):
            print("❌ Private key doesn't end properly")
            return False
        
        print("✅ Private key format is valid")
        
        # Check client email
        client_email = creds.get('client_email', '')
        if not client_email.endswith('@code-portal-web.iam.gserviceaccount.com'):
            print(f"⚠️  Client email format: {client_email}")
        
        print("✅ Firebase credentials file is valid!")
        return True
        
    except Exception as e:
        print(f"❌ Error reading credentials file: {e}")
        return False

def create_corrected_credentials():
    """Create a properly formatted credentials file template."""
    print("\n📝 Creating corrected credentials template...")
    
    # This is a template - user needs to replace with actual values
    template = {
        "type": "service_account",
        "project_id": "code-portal-web",
        "private_key_id": "REPLACE_WITH_YOUR_PRIVATE_KEY_ID",
        "private_key": "-----BEGIN PRIVATE KEY-----\nREPLACE_WITH_YOUR_PRIVATE_KEY\n-----END PRIVATE KEY-----\n",
        "client_email": "firebase-adminsdk-xxxxx@code-portal-web.iam.gserviceaccount.com",
        "client_id": "REPLACE_WITH_YOUR_CLIENT_ID",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": "REPLACE_WITH_YOUR_CLIENT_X509_CERT_URL"
    }
    
    with open('firebase-service-account-corrected.json', 'w') as f:
        json.dump(template, f, indent=2)
    
    print("✅ Created firebase-service-account-corrected.json")
    return True

def test_firebase_connection():
    """Test Firebase connection with current credentials."""
    print("\n🔥 Testing Firebase connection...")
    
    try:
        from google.cloud import firestore
        from app.config import Config
        
        # Try to initialize Firestore client
        client = Config.get_firestore_client()
        
        # Try to list collections (lightweight operation)
        collections = list(client.collections())
        
        print(f"✅ Firebase connection successful!")
        print(f"📊 Found {len(collections)} collections")
        
        return True
        
    except Exception as e:
        print(f"❌ Firebase connection failed: {e}")
        return False

def main():
    """Main function to fix Firebase credentials."""
    print("🔧 Firebase Credentials Fixer")
    print("=" * 50)
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("⚠️  python-dotenv not available")
    
    # Check current credentials
    if check_firebase_credentials():
        print("\n🧪 Testing connection...")
        if test_firebase_connection():
            print("\n🎉 Firebase is working correctly!")
            return
        else:
            print("\n⚠️  Credentials file is valid but connection failed")
    
    print("\n🔧 Fixing credentials...")
    
    # Create corrected template
    create_corrected_credentials()
    
    print("\n📋 To fix the issue:")
    print("1. Go to: https://console.firebase.google.com/project/code-portal-web/settings/serviceaccounts/adminsdk")
    print("2. Click 'Generate new private key'")
    print("3. Download the JSON file")
    print("4. Replace your current 'firebase-service-account.json' with the new file")
    print("5. Make sure the file is saved as 'firebase-service-account.json' in your project root")
    print("6. Run this script again to verify")
    
    print("\n⚠️  Common issues:")
    print("- File encoding problems (save as UTF-8)")
    print("- Incomplete download")
    print("- Wrong file format")
    print("- File corruption")

if __name__ == "__main__":
    main()
