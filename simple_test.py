#!/usr/bin/env python3
"""
Simple test without Unicode characters.
"""
import os

def test_everything():
    """Test all components."""
    print("Testing server components...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        from app.main import app
        print("OK: App imported successfully")
        
        from app.config import Config
        if Config.validate_config():
            print("OK: Configuration is valid")
        else:
            print("ERROR: Configuration validation failed")
            return False
        
        # Test Firebase
        try:
            client = Config.get_firestore_client()
            collections = list(client.collections())
            print(f"OK: Firebase connected ({len(collections)} collections)")
        except Exception as e:
            print(f"ERROR: Firebase error: {e}")
            return False
        
        # Test Gemini
        try:
            model = Config.get_gemini_model()
            print("OK: Gemini connected")
        except Exception as e:
            print(f"ERROR: Gemini error: {e}")
            return False
        
        print("\nSUCCESS: All tests passed!")
        print("To start the server, run:")
        print("  python -m app.main")
        
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    test_everything()
