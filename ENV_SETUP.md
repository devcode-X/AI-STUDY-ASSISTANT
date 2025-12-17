# Environment Variables Setup

Create a `.env` file in the root directory with the following variables:

```env
# OpenAI API Key (Required)
OPENAI_API_KEY=your_openai_api_key_here

# Backend Configuration
PORT=8000
PYTHON_VERSION=3.11.0

# Database (SQLite for local, PostgreSQL for production)
DATABASE_URL=sqlite:///./study_assistant.db

# Frontend API URL (for local development)
VITE_API_URL=http://localhost:8000

# CORS Origins (comma-separated, or use * for all)
# For production, set this to your frontend URL
CORS_ORIGINS=*
```

## For Render Deployment

Set these environment variables in your Render dashboard:

### Backend Service:
- `OPENAI_API_KEY` - Your OpenAI API key (mark as secret)
- `CORS_ORIGINS` - Your frontend URL (e.g., `https://your-frontend.vercel.app`)
- `PYTHON_VERSION` - `3.11.0` (optional)

### Frontend Service:
- `VITE_API_URL` - Your backend URL (e.g., `https://kapture-backend.onrender.com`)

