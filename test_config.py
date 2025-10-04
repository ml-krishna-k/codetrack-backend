#!/usr/bin/env python3
"""
Test script to verify Firebase and Gemini configuration.
"""
import os
import sys
from pathlib import Path

def test_environment_variables():
    """Test if environment variables are set correctly."""
    print("🔍 Testing Environment Variables...")
    print("-" * 40)
    
    required_vars = [
        'FIREBASE_PROJECT_ID',
        'FIREBASE_CREDENTIALS_PATH', 
        'GEMINI_API_KEY'
    ]
    
    all_good = True
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if 'API_KEY' in var:
                display_value = f"{value[:10]}..." if len(value) > 10 else "***"
            else:
                display_value = value
            print(f"✅ {var}: {display_value}")
        else:
            print(f"❌ {var}: Not set")
            all_good = False
    
    return all_good

def test_firebase_credentials():
    """Test if Firebase credentials file exists and is valid."""
    print("\n🔥 Testing Firebase Credentials...")
    print("-" * 40)
    
    creds_path = os.getenv('FIREBASE_CREDENTIALS_PATH', './firebase-service-account.json')
    
    if not os.path.exists(creds_path):
        print(f"❌ Credentials file not found: {creds_path}")
        return False
    
    try:
        with open(creds_path, 'r') as f:
            creds = json.load(f)
        
        required_fields = ['type', 'project_id', 'private_key', 'client_email']
        for field in required_fields:
            if field not in creds:
                print(f"❌ Missing field in credentials: {field}")
                return False
        
        print(f"✅ Credentials file valid: {creds_path}")
        print(f"✅ Project ID: {creds.get('project_id')}")
        print(f"✅ Service Account: {creds.get('client_email')}")
        return True
        
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON in credentials file: {creds_path}")
        return False
    except Exception as e:
        print(f"❌ Error reading credentials: {str(e)}")
        return False

def test_gemini_api():
    """Test Gemini API key format."""
    print("\n🤖 Testing Gemini API Key...")
    print("-" * 40)
    
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("❌ GEMINI_API_KEY not set")
        return False
    
    if not api_key.startswith('AIzaSy'):
        print("❌ Invalid Gemini API key format (should start with 'AIzaSy')")
        return False
    
    print(f"✅ Gemini API key format valid: {api_key[:10]}...")
    return True

def test_imports():
    """Test if all required packages can be imported."""
    print("\n📦 Testing Package Imports...")
    print("-" * 40)
    
    packages = [
        ('fastapi', 'FastAPI'),
        ('google.cloud.firestore', 'Firestore'),
        ('google.generativeai', 'Gemini AI'),
        ('pydantic', 'Pydantic'),
        ('uvicorn', 'Uvicorn')
    ]
    
    all_good = True
    
    for package, name in packages:
        try:
            __import__(package)
            print(f"✅ {name}: Available")
        except ImportError as e:
            print(f"❌ {name}: Not installed - {str(e)}")
            all_good = False
    
    return all_good

def test_app_config():
    """Test if the app configuration loads correctly."""
    print("\n⚙️  Testing App Configuration...")
    print("-" * 40)
    
    try:
        # Add current directory to path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from app.config import Config
        
        # Test configuration validation
        is_valid = Config.validate_config()
        
        if is_valid:
            print("✅ App configuration valid")
            print(f"✅ Firebase Project: {Config.FIREBASE_PROJECT_ID}")
            print(f"✅ Gemini Model: {Config.GEMINI_MODEL}")
            print(f"✅ Max Results: {Config.MAX_QUERY_RESULTS}")
            return True
        else:
            print("❌ App configuration invalid")
            return False
            
    except Exception as e:
        print(f"❌ Error loading app configuration: {str(e)}")
        return False

def main():
    """Run all configuration tests."""
    print("🧪 Firestore Query API Configuration Test")
    print("=" * 50)
    
    # Load environment variables from .env file
    if os.path.exists('.env'):
        print("📄 Loading environment variables from .env file...")
        from dotenv import load_dotenv
        load_dotenv()
    else:
        print("⚠️  No .env file found. Using system environment variables.")
    
    print()
    
    # Run all tests
    tests = [
        test_environment_variables,
        test_firebase_credentials,
        test_gemini_api,
        test_imports,
        test_app_config
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with error: {str(e)}")
            results.append(False)
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print("🎉 All tests passed! Your configuration is ready.")
        print("\n🚀 You can now start the API server:")
        print("   python -m app.main")
    else:
        print(f"⚠️  {passed}/{total} tests passed.")
        print("\n🔧 Please fix the issues above before starting the server.")
        print("\n📖 For setup help, run: python setup_environment.py")

if __name__ == "__main__":
    main()
