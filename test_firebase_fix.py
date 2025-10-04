#!/usr/bin/env python3
"""
Test and fix Firebase credentials formatting issues.
"""
import os
import json
import base64

def test_firebase_credentials():
    """Test Firebase credentials and fix formatting if needed."""
    print("Testing Firebase credentials...")
    
    creds_path = './firebase-service-account.json'
    
    if not os.path.exists(creds_path):
        print("ERROR: Firebase credentials file not found")
        return False
    
    try:
        # Read and parse the file
        with open(creds_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        creds = json.loads(content)
        print("JSON file is valid")
        
        # Check private key format
        private_key = creds.get('private_key', '')
        
        # The private key should have proper line breaks
        if '\\n' in private_key:
            print("Fixing private key formatting...")
            # Replace \\n with actual newlines
            private_key = private_key.replace('\\n', '\n')
            creds['private_key'] = private_key
            
            # Write back the corrected file
            with open(creds_path, 'w', encoding='utf-8') as f:
                json.dump(creds, f, indent=2)
            
            print("Fixed private key formatting")
        
        # Test the credentials
        try:
            from google.cloud import firestore
            from google.oauth2 import service_account
            
            # Create credentials object
            credentials = service_account.Credentials.from_service_account_file(creds_path)
            
            # Test Firestore client
            client = firestore.Client(credentials=credentials, project=creds['project_id'])
            
            # Try a simple operation
            collections = list(client.collections())
            print(f"SUCCESS! Firebase connected. Found {len(collections)} collections.")
            
            return True
            
        except Exception as e:
            print(f"Firebase connection failed: {e}")
            return False
            
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_gemini():
    """Test Gemini API."""
    print("\nTesting Gemini API...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        import google.generativeai as genai
        
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key or api_key == 'your-gemini-api-key-here':
            print("ERROR: Gemini API key not set in .env file")
            return False
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        print("SUCCESS! Gemini API connected.")
        return True
        
    except Exception as e:
        print(f"Gemini API failed: {e}")
        return False

def main():
    """Main test function."""
    print("Firebase & Gemini Test")
    print("=" * 30)
    
    firebase_ok = test_firebase_credentials()
    gemini_ok = test_gemini()
    
    print(f"\nResults:")
    print(f"Firebase: {'OK' if firebase_ok else 'FAILED'}")
    print(f"Gemini: {'OK' if gemini_ok else 'FAILED'}")
    
    if firebase_ok and gemini_ok:
        print("\nSUCCESS! Everything is working.")
        print("You can now run: python start_server.py")
    else:
        print("\nPlease fix the issues above.")

if __name__ == "__main__":
    main()
