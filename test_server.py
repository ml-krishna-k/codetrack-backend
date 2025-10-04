#!/usr/bin/env python3
"""
Test script to start the server and check for errors.
"""
import os
import sys

def test_server_startup():
    """Test if the server can start without errors."""
    print("Testing server startup...")
    
    try:
        # Load environment
        from dotenv import load_dotenv
        load_dotenv()
        
        # Test imports
        print("Testing imports...")
        from app.main import app
        print("✅ App imported successfully")
        
        # Test configuration
        from app.config import Config
        if Config.validate_config():
            print("✅ Configuration is valid")
        else:
            print("❌ Configuration validation failed")
            return False
        
        # Test Firebase
        try:
            client = Config.get_firestore_client()
            collections = list(client.collections())
            print(f"✅ Firebase connected ({len(collections)} collections)")
        except Exception as e:
            print(f"❌ Firebase error: {e}")
            return False
        
        # Test Gemini
        try:
            model = Config.get_gemini_model()
            print("✅ Gemini connected")
        except Exception as e:
            print(f"❌ Gemini error: {e}")
            return False
        
        print("\n🎉 All tests passed! Server should start successfully.")
        print("To start the server, run:")
        print("  python -m app.main")
        print("Or:")
        print("  uvicorn app.main:app --host 0.0.0.0 --port 8000")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_server_startup()
