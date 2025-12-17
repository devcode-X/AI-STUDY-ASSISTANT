# Deployment Guide for Render

This guide will help you deploy Kapture AI Study Assistant to Render.

## Prerequisites

1. A GitHub account
2. A Render account (sign up at https://render.com)
3. An OpenAI API key

## Step 1: Prepare Your Repository

1. Push your code to GitHub (if not already done):
```bash
git add .
git commit -m "Prepare for Render deployment"
git push origin main
```

## Step 2: Deploy Backend to Render

### Option A: Using render.yaml (Recommended)

1. Go to your Render Dashboard
2. Click "New" → "Blueprint"
3. Connect your GitHub repository
4. Render will automatically detect `render.yaml` and deploy both services

### Option B: Manual Setup

1. **Create Web Service:**
   - Go to Render Dashboard → "New" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name:** `kapture-backend`
     - **Environment:** `Python 3`
     - **Build Command:** `pip install -r requirements.txt`
     - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
     - **Plan:** Free

2. **Set Environment Variables:**
   - `OPENAI_API_KEY` - Your OpenAI API key (mark as secret)
   - `CORS_ORIGINS` - Your frontend URL (e.g., `https://your-frontend.onrender.com`)
   - `PYTHON_VERSION` - `3.11.0`

3. **Deploy:**
   - Click "Create Web Service"
   - Wait for deployment to complete
   - Note your backend URL (e.g., `https://kapture-backend.onrender.com`)

## Step 3: Deploy Frontend

### Option A: Deploy to Render (Static Site)

1. **Create Static Site:**
   - Go to Render Dashboard → "New" → "Static Site"
   - Connect your GitHub repository
   - Configure:
     - **Name:** `kapture-frontend`
     - **Build Command:** `cd frontend && npm install && npm run build`
     - **Publish Directory:** `frontend/dist`
     - **Environment Variable:**
       - `VITE_API_URL` - Your backend URL (e.g., `https://kapture-backend.onrender.com`)

2. **Deploy:**
   - Click "Create Static Site"
   - Wait for deployment

### Option B: Deploy to Vercel (Recommended for Frontend)

1. Go to https://vercel.com
2. Import your GitHub repository
3. Configure:
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
   - **Environment Variable:**
     - `VITE_API_URL` - Your Render backend URL

4. Deploy

### Option C: Deploy to Netlify

1. Go to https://netlify.com
2. Import your GitHub repository
3. Configure:
   - **Base directory:** `frontend`
   - **Build command:** `npm run build`
   - **Publish directory:** `frontend/dist`
   - **Environment Variable:**
     - `VITE_API_URL` - Your Render backend URL

4. Deploy

## Step 4: Update CORS Settings

After deploying the frontend, update your backend CORS settings:

1. Go to Render Dashboard → Your Backend Service → Environment
2. Add/Update `CORS_ORIGINS`:
   - For Vercel: `https://your-app.vercel.app`
   - For Netlify: `https://your-app.netlify.app`
   - For Render: `https://your-frontend.onrender.com`
   - Multiple origins: `https://app1.com,https://app2.com`

3. Redeploy the backend service

## Step 5: Test Your Deployment

1. Visit your frontend URL
2. Try uploading a document
3. Test all features:
   - Generate flashcards
   - Take quizzes
   - Ask questions
   - Create revision plans
   - View analytics

## Environment Variables Reference

### Backend (Render)
- `OPENAI_API_KEY` (Required) - Your OpenAI API key
- `CORS_ORIGINS` (Optional) - Comma-separated frontend URLs
- `PORT` (Auto-set by Render) - Server port
- `PYTHON_VERSION` (Optional) - Python version (default: 3.11.0)

### Frontend (Vercel/Netlify/Render)
- `VITE_API_URL` (Required) - Your backend API URL

## Troubleshooting

### Backend Issues

1. **Build Fails:**
   - Check Python version (should be 3.11+)
   - Verify all dependencies in `requirements.txt`
   - Check build logs in Render dashboard

2. **API Not Responding:**
   - Verify `OPENAI_API_KEY` is set correctly
   - Check server logs in Render dashboard
   - Ensure port is set to `$PORT` (Render's dynamic port)

3. **CORS Errors:**
   - Update `CORS_ORIGINS` with your frontend URL
   - Ensure no trailing slashes in URLs
   - Redeploy after changing environment variables

### Frontend Issues

1. **Build Fails:**
   - Check Node.js version (should be 16+)
   - Verify `VITE_API_URL` is set
   - Check build logs

2. **Cannot Connect to Backend:**
   - Verify `VITE_API_URL` points to your backend URL
   - Check backend is running and accessible
   - Verify CORS settings on backend

3. **API Calls Fail:**
   - Check browser console for errors
   - Verify backend URL is correct
   - Ensure backend is deployed and running

## Database Notes

- **SQLite (Default):** Works for small deployments, but data is lost on redeploy
- **PostgreSQL (Recommended):** Use Render's PostgreSQL service for persistent data
  - Add PostgreSQL database in Render
  - Update `DATABASE_URL` in backend environment variables
  - Update `main.py` to use PostgreSQL connection string

## Free Tier Limitations

- **Render Free Tier:**
  - 750 hours/month (enough for 1 service running 24/7)
  - Services spin down after 15 minutes of inactivity
  - First request after spin-down takes ~30 seconds

- **Vercel Free Tier:**
  - Unlimited deployments
  - 100GB bandwidth/month
  - No spin-down

- **Netlify Free Tier:**
  - 100GB bandwidth/month
  - 300 build minutes/month
  - No spin-down

## Production Recommendations

1. **Use PostgreSQL** instead of SQLite for database
2. **Set up monitoring** with Render's built-in metrics
3. **Configure custom domains** for both services
4. **Set up automatic backups** for database
5. **Use environment-specific configurations**
6. **Enable HTTPS** (automatic on Render/Vercel/Netlify)

## Quick Deploy Commands

If using Render CLI:
```bash
# Install Render CLI
npm install -g render-cli

# Login
render login

# Deploy from render.yaml
render deploy
```

## Support

- Render Docs: https://render.com/docs
- Vercel Docs: https://vercel.com/docs
- Netlify Docs: https://docs.netlify.com

