# Firestore Query API with Gemini

A FastAPI backend that converts natural language queries to Firestore database queries using Google Gemini AI.

## Features

- Natural language to Firestore query conversion
- Selective field retrieval based on query context
- Clean JSON responses with proper Firestore object serialization
- RESTful API endpoints
- CORS enabled for frontend integration

## API Endpoints

- `GET /` - Backend health check
- `GET /health` - Detailed health check
- `GET /api` - API status
- `POST /api/v1/query` - Natural language query endpoint
- `GET /api/v1/collections` - List available collections
- `GET /api/v1/health` - API health check

## Environment Variables

Required environment variables:

- `FIREBASE_PROJECT_ID` - Your Firebase project ID
- `FIREBASE_CREDENTIALS_PATH` - Path to Firebase service account JSON file
- `GEMINI_API_KEY` - Google Gemini API key
- `GEMINI_MODEL` - Gemini model to use (default: gemini-2.5-flash)
- `FIRESTORE_COLLECTION` - Default collection name (default: users)
- `MAX_QUERY_RESULTS` - Maximum results per query (default: 100)

### Setting up Environment Variables

1. Copy the example configuration:

   ```bash
   cp config.example.env .env
   ```

2. Edit `.env` file with your actual values:

   ```bash
   # Update these values with your actual credentials
   FIREBASE_PROJECT_ID=your-project-id
   GEMINI_API_KEY=your-actual-gemini-api-key
   ```

3. **Important**: Never commit your `.env` file or `firebase-service-account.json` to version control. These files are already included in `.gitignore`.

## Repository Structure

This repository includes a comprehensive `.gitignore` file that excludes:

- **Sensitive files**: `.env`, `firebase-service-account.json`, API keys
- **Python artifacts**: `__pycache__/`, `*.pyc`, `*.pyo`, build directories
- **IDE files**: `.vscode/`, `.idea/`, editor-specific configurations
- **OS files**: `.DS_Store` (macOS), `Thumbs.db` (Windows)
- **Temporary files**: logs, cache, temporary directories

## Deployment on Render

1. Fork this repository
2. Connect your GitHub account to Render
3. Create a new Web Service
4. Connect your repository
5. Set environment variables in Render dashboard
6. Deploy

The service will be available at your Render URL.

## Local Development

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Set up environment variables in `.env` file

3. Run the server:
   ```bash
   uvicorn app.main:app --reload
   ```

## Frontend Integration

This backend is designed to work with any frontend framework. Example API call:

```javascript
const response = await fetch("https://your-render-url.com/api/v1/query", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    query: "show me students who solved more than 300 leetcode problems",
  }),
});

const data = await response.json();
```

## Query Examples

- "show me students who solved more than 300 leetcode problems"
- "find AI department students"
- "get phone number of student with registerNumber 312423205031"
- "find students with codeforces rating above 800"
