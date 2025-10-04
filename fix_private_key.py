#!/usr/bin/env python3
"""
Fix Firebase private key formatting issues.
"""
import json
import os

def fix_private_key():
    """Fix the private key formatting in Firebase credentials."""
    print("Fixing Firebase private key formatting...")
    
    creds_path = './firebase-service-account.json'
    
    try:
        # Read the current file
        with open(creds_path, 'r', encoding='utf-8') as f:
            creds = json.load(f)
        
        # Get the private key
        private_key = creds.get('private_key', '')
        
        print(f"Original private key length: {len(private_key)}")
        contains_newline = '\\n' in private_key
        print(f"Contains \\n: {contains_newline}")
        
        # Fix the private key formatting
        # Remove any existing newlines and add proper ones
        private_key = private_key.replace('\\n', '\n')
        private_key = private_key.replace('\n\n', '\n')  # Remove double newlines
        
        # Ensure it starts and ends correctly
        if not private_key.startswith('-----BEGIN PRIVATE KEY-----'):
            print("ERROR: Private key doesn't start correctly")
            return False
        
        if not private_key.endswith('-----END PRIVATE KEY-----\n'):
            if private_key.endswith('-----END PRIVATE KEY-----'):
                private_key += '\n'
            else:
                print("ERROR: Private key doesn't end correctly")
                return False
        
        # Update the credentials
        creds['private_key'] = private_key
        
        # Write back to file
        with open(creds_path, 'w', encoding='utf-8') as f:
            json.dump(creds, f, indent=2)
        
        print("Private key formatting fixed!")
        print(f"New private key length: {len(private_key)}")
        
        return True
        
    except Exception as e:
        print(f"Error fixing private key: {e}")
        return False

def test_fixed_credentials():
    """Test the fixed credentials."""
    print("\nTesting fixed credentials...")
    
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
        print(f"Connection test failed: {e}")
        return False

def main():
    """Main function."""
    print("Firebase Private Key Fixer")
    print("=" * 30)
    
    if fix_private_key():
        if test_fixed_credentials():
            print("\nSUCCESS! Firebase is now working correctly.")
            print("You can run: python start_server.py")
        else:
            print("\nPrivate key was fixed but connection still failed.")
            print("Please check your Firebase project settings.")
    else:
        print("\nFailed to fix private key.")

if __name__ == "__main__":
    main()
