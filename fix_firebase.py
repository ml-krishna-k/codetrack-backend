#!/usr/bin/env python3
"""
Simple script to fix Firebase credentials issues.
"""
import os
import json

def check_firebase_file():
    """Check Firebase credentials file."""
    print("Checking Firebase credentials...")
    
    creds_path = './firebase-service-account.json'
    
    if not os.path.exists(creds_path):
        print(f"ERROR: File not found: {creds_path}")
        return False
    
    try:
        with open(creds_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"File exists: {creds_path}")
        print(f"File size: {len(content)} bytes")
        
        # Try to parse JSON
        try:
            creds = json.loads(content)
            print("JSON format is valid")
        except json.JSONDecodeError as e:
            print(f"Invalid JSON format: {e}")
            return False
        
        # Check required fields
        required_fields = ['type', 'project_id', 'private_key', 'client_email']
        missing_fields = [field for field in required_fields if field not in creds]
        
        if missing_fields:
            print(f"Missing fields: {', '.join(missing_fields)}")
            return False
        
        print("All required fields present")
        
        # Check project ID
        if creds.get('project_id') != 'code-portal-web':
            print(f"Project ID: {creds.get('project_id')} (expected: code-portal-web)")
        
        print("Firebase credentials file is valid!")
        return True
        
    except Exception as e:
        print(f"Error reading file: {e}")
        return False

def test_connection():
    """Test Firebase connection."""
    print("\nTesting Firebase connection...")
    
    try:
        from google.cloud import firestore
        from app.config import Config
        
        client = Config.get_firestore_client()
        collections = list(client.collections())
        
        print(f"Connection successful! Found {len(collections)} collections")
        return True
        
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

def main():
    """Main function."""
    print("Firebase Credentials Checker")
    print("=" * 40)
    
    # Load environment
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    # Check file
    if check_firebase_file():
        print("\nTesting connection...")
        if test_connection():
            print("\nSUCCESS: Firebase is working!")
            return
    
    print("\nTO FIX:")
    print("1. Go to: https://console.firebase.google.com/project/code-portal-web/settings/serviceaccounts/adminsdk")
    print("2. Click 'Generate new private key'")
    print("3. Download the JSON file")
    print("4. Save as 'firebase-service-account.json' in your project folder")
    print("5. Run this script again")

if __name__ == "__main__":
    main()
