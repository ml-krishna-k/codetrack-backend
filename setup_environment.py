#!/usr/bin/env python3
"""
Setup script to help configure the Firestore Query API environment.
"""
import os
import json
from pathlib import Path

def create_env_file():
    """Create .env file with user's Firebase project details."""
    
    print("🔧 Setting up environment configuration...")
    print("=" * 50)
    
    # Firebase project details from user
    firebase_project_id = "code-portal-web"
    
    print(f"📋 Detected Firebase Project: {firebase_project_id}")
    print()
    
    # Get Gemini API key from user
    print("🤖 Gemini AI Configuration:")
    print("1. Go to: https://makersuite.google.com/app/apikey")
    print("2. Create a new API key")
    print("3. Copy the key (starts with 'AIzaSy...')")
    print()
    
    gemini_api_key = input("Enter your Gemini API key: ").strip()
    
    if not gemini_api_key or not gemini_api_key.startswith('AIzaSy'):
        print("❌ Invalid Gemini API key format. Please try again.")
        return False
    
    # Create .env file content
    env_content = f"""# Firebase Configuration
FIREBASE_PROJECT_ID={firebase_project_id}
FIREBASE_CREDENTIALS_PATH=./firebase-service-account.json
FIRESTORE_COLLECTION=users

# Google Gemini AI Configuration
GEMINI_API_KEY={gemini_api_key}
GEMINI_MODEL=gemini-1.5-flash

# Query Configuration
MAX_QUERY_RESULTS=100
LOG_LEVEL=INFO
"""
    
    # Write .env file
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env file successfully!")
    print()
    
    return True

def create_firebase_instructions():
    """Create instructions for Firebase Admin SDK setup."""
    
    instructions = """
# 🔥 Firebase Admin SDK Setup Instructions

## Step 1: Download Service Account Key

1. **Go to Firebase Console**: https://console.firebase.google.com/
2. **Select your project**: code-portal-web
3. **Click the gear icon** (⚙️) → **Project Settings**
4. **Go to "Service Accounts" tab**
5. **Click "Generate new private key"**
6. **Download the JSON file** and save it as `firebase-service-account.json` in your project root

## Step 2: Verify Firestore is Enabled

1. **In Firebase Console**, go to **Firestore Database**
2. **Click "Create database"** if not already created
3. **Choose "Start in test mode"** for development
4. **Select a location** (choose closest to your users)

## Step 3: Test the Setup

Run this command to test your configuration:
```bash
python -c "from app.config import Config; print('✅ Configuration valid!' if Config.validate_config() else '❌ Configuration invalid!')"
```

## Step 4: Start the API Server

```bash
python -m app.main
```

The API will be available at: http://localhost:8000

## Step 5: Test the API

```bash
curl -X POST "http://localhost:8000/api/v1/query" \\
     -H "Content-Type: application/json" \\
     -d '{"query": "Find users with age greater than 25"}'
```

## Troubleshooting

### If you get Firebase connection errors:
- Verify the service account JSON file is in the project root
- Check that Firestore is enabled in your Firebase project
- Ensure the project ID matches: code-portal-web

### If you get Gemini API errors:
- Verify your API key is correct
- Check your API quota in Google AI Studio
- Ensure billing is enabled if required

### If you get import errors:
- Run: pip install -r requirements.txt
- Check Python version (3.8+ required)
"""
    
    with open('FIREBASE_SETUP.md', 'w') as f:
        f.write(instructions)
    
    print("📝 Created FIREBASE_SETUP.md with detailed instructions!")

def main():
    """Main setup function."""
    
    print("🚀 Firestore Query API Setup")
    print("=" * 50)
    print()
    
    # Check if .env already exists
    if os.path.exists('.env'):
        overwrite = input("⚠️  .env file already exists. Overwrite? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("❌ Setup cancelled.")
            return
    
    # Create environment file
    if create_env_file():
        create_firebase_instructions()
        
        print("🎉 Setup completed successfully!")
        print()
        print("📋 Next steps:")
        print("1. Download Firebase service account JSON (see FIREBASE_SETUP.md)")
        print("2. Save it as 'firebase-service-account.json' in project root")
        print("3. Run: python -m app.main")
        print()
        print("📖 For detailed instructions, see: FIREBASE_SETUP.md")
    else:
        print("❌ Setup failed. Please try again.")

if __name__ == "__main__":
    main()
