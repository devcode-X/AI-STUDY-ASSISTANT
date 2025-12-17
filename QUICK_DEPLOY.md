# Quick Deployment Guide

## 🚀 Deploy in 5 Minutes

### Backend (Render)

1. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

2. **Deploy to Render:**
   - Go to https://render.com
   - Click "New" → "Blueprint"
   - Connect GitHub repo
   - Render will auto-detect `render.yaml`
   - Set `OPENAI_API_KEY` environment variable
   - Deploy!

3. **Get Backend URL:**
   - Copy your backend URL (e.g., `https://kapture-backend.onrender.com`)

### Frontend (Netlify)

1. **Deploy to Netlify:**
   - Go to https://netlify.com
   - Click "Add new site" → "Import an existing project"
   - Connect GitHub repo
   - Settings (auto-detected from `netlify.toml`):
     - Base directory: `frontend`
     - Build command: `npm install && npm run build`
     - Publish directory: `frontend/dist`
   - Add environment variable:
     - `VITE_API_URL` = `https://your-backend-url.onrender.com`
   - Deploy!

2. **Update Backend CORS:**
   - Go to Render → Your Backend → Environment
   - Set `CORS_ORIGINS` = `https://your-site.netlify.app`
   - Redeploy backend

### ✅ Done!

Your app is now live:
- Frontend: `https://your-site.netlify.app`
- Backend: `https://your-backend.onrender.com`

## 📝 Environment Variables

### Render (Backend)
- `OPENAI_API_KEY` - Your OpenAI API key
- `CORS_ORIGINS` - Your Netlify frontend URL

### Netlify (Frontend)
- `VITE_API_URL` - Your Render backend URL

## 🔧 Troubleshooting

**Build fails?** Check build logs in Netlify/Render dashboard  
**CORS errors?** Update `CORS_ORIGINS` on Render  
**API not working?** Verify `VITE_API_URL` is set correctly

For detailed guides, see:
- `DEPLOYMENT.md` - Full deployment guide
- `NETLIFY_DEPLOY.md` - Netlify-specific guide

