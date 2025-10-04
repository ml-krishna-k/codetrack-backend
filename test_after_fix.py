#!/usr/bin/env python3
"""
Test script to run after fixing Firebase credentials.
"""
import os

def test_firebase():
    """Test Firebase connection."""
    print("Testing Firebase connection...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        from app.config import Config
        
        # Test configuration
        if not Config.validate_config():
            print("Configuration validation failed")
            return False
        
        # Test Firestore client
        client = Config.get_firestore_client()
        collections = list(client.collections())
        
        print(f"SUCCESS! Firebase connected. Found {len(collections)} collections.")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def test_gemini():
    """Test Gemini connection."""
    print("Testing Gemini connection...")
    
    try:
        from app.config import Config
        
        model = Config.get_gemini_model()
        print("SUCCESS! Gemini connected.")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def main():
    """Main test function."""
    print("Testing API Configuration")
    print("=" * 30)
    
    firebase_ok = test_firebase()
    gemini_ok = test_gemini()
    
    print("\nResults:")
    print(f"Firebase: {'OK' if firebase_ok else 'FAILED'}")
    print(f"Gemini: {'OK' if gemini_ok else 'FAILED'}")
    
    if firebase_ok and gemini_ok:
        print("\nSUCCESS! Everything is working.")
        print("You can now run: python start_server.py")
    else:
        print("\nPlease fix the issues above.")

if __name__ == "__main__":
    main()
