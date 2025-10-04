#!/usr/bin/env python3
"""
Complete fix for Firebase private key formatting.
"""
import json

def fix_private_key_complete():
    """Fix the private key by adding proper headers."""
    print("Fixing Firebase private key with proper headers...")
    
    try:
        # Read the current file
        with open('./firebase-service-account.json', 'r', encoding='utf-8') as f:
            creds = json.load(f)
        
        # Get the private key (it's missing the headers)
        private_key_data = creds.get('private_key', '')
        
        print(f"Current private key length: {len(private_key_data)}")
        print(f"Starts with: {private_key_data[:50]}")
        
        # Add proper headers
        if not private_key_data.startswith('-----BEGIN PRIVATE KEY-----'):
            # The private key data is just the base64 content, need to add headers
            formatted_private_key = f"-----BEGIN PRIVATE KEY-----\n{private_key_data}\n-----END PRIVATE KEY-----\n"
        else:
            # Already has headers, just ensure proper formatting
            formatted_private_key = private_key_data.replace('\\n', '\n')
        
        # Update the credentials
        creds['private_key'] = formatted_private_key
        
        # Write back to file
        with open('./firebase-service-account.json', 'w', encoding='utf-8') as f:
            json.dump(creds, f, indent=2)
        
        print("Private key headers added!")
        print(f"New private key length: {len(formatted_private_key)}")
        
        return True
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_connection():
    """Test Firebase connection."""
    print("\nTesting Firebase connection...")
    
    try:
        from google.cloud import firestore
        from google.oauth2 import service_account
        
        # Load credentials
        credentials = service_account.Credentials.from_service_account_file('./firebase-service-account.json')
        
        # Create client
        client = firestore.Client(credentials=credentials, project='code-portal-web')
        
        # Test connection
        collections = list(client.collections())
        print(f"SUCCESS! Connected to Firebase. Found {len(collections)} collections.")
        
        return True
        
    except Exception as e:
        print(f"Connection failed: {e}")
        return False

def main():
    """Main function."""
    print("Complete Firebase Private Key Fix")
    print("=" * 40)
    
    if fix_private_key_complete():
        if test_connection():
            print("\nSUCCESS! Firebase is now working correctly.")
            print("You can run: python start_server.py")
        else:
            print("\nPrivate key was fixed but connection still failed.")
    else:
        print("\nFailed to fix private key.")

if __name__ == "__main__":
    main()
