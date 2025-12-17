# Deploy Frontend to Netlify

This guide will help you deploy the Kapture frontend to Netlify.

## Prerequisites

1. A GitHub account with your code pushed
2. A Netlify account (sign up at https://netlify.com)
3. Your Render backend URL (e.g., `https://kapture-backend.onrender.com`)

## Step 1: Deploy via Netlify Dashboard

### Method 1: Import from GitHub (Recommended)

1. **Go to Netlify Dashboard:**
   - Visit https://app.netlify.com
   - Click "Add new site" → "Import an existing project"

2. **Connect to GitHub:**
   - Click "GitHub" or "GitLab" to connect your repository
   - Authorize Netlify to access your repositories
   - Select your repository: `hackinfity_kapture` (or your repo name)

3. **Configure Build Settings:**
   Netlify should auto-detect settings from `netlify.toml`, but verify:
   - **Base directory:** `frontend`
   - **Build command:** `npm install && npm run build`
   - **Publish directory:** `frontend/dist`

4. **Set Environment Variables:**
   - Click "Show advanced" → "New variable"
   - Add: `VITE_API_URL` = `https://your-backend-url.onrender.com`
     - Replace with your actual Render backend URL
   - Click "Deploy site"

5. **Wait for Deployment:**
   - Netlify will install dependencies and build your app
   - This takes 2-5 minutes
   - You'll get a URL like: `https://random-name-123.netlify.app`

### Method 2: Deploy via Netlify CLI

1. **Install Netlify CLI:**
   ```bash
   npm install -g netlify-cli
   ```

2. **Login to Netlify:**
   ```bash
   netlify login
   ```

3. **Navigate to project root:**
   ```bash
   cd /path/to/hackinfity_kapture
   ```

4. **Initialize and deploy:**
   ```bash
   netlify init
   ```
   - Follow prompts to link your site
   - Set build command: `cd frontend && npm install && npm run build`
   - Set publish directory: `frontend/dist`

5. **Set environment variable:**
   ```bash
   netlify env:set VITE_API_URL https://your-backend-url.onrender.com
   ```

6. **Deploy:**
   ```bash
   netlify deploy --prod
   ```

## Step 2: Update Backend CORS

After deploying to Netlify, update your Render backend CORS settings:

1. **Get your Netlify URL:**
   - Your site will be at: `https://your-site-name.netlify.app`

2. **Update Render Environment Variables:**
   - Go to Render Dashboard → Your Backend Service → Environment
   - Update `CORS_ORIGINS` to: `https://your-site-name.netlify.app`
   - Or add multiple: `https://your-site-name.netlify.app,https://localhost:3000`

3. **Redeploy Backend:**
   - Render will auto-redeploy when you save environment variables
   - Or manually trigger a redeploy

## Step 3: Test Your Deployment

1. Visit your Netlify URL
2. Test all features:
   - Upload a document
   - Generate flashcards
   - Take quizzes
   - Ask questions
   - Create revision plans
   - View analytics

## Environment Variables

### Required:
- `VITE_API_URL` - Your Render backend URL (e.g., `https://kapture-backend.onrender.com`)

### Optional:
- `NODE_VERSION` - Node.js version (default: 18, set in netlify.toml)

## Custom Domain (Optional)

1. Go to Netlify Dashboard → Your Site → Domain settings
2. Click "Add custom domain"
3. Follow instructions to configure DNS
4. Netlify will automatically provision SSL certificate

## Continuous Deployment

Netlify automatically deploys when you push to your connected branch (usually `main`):

1. Make changes to your code
2. Push to GitHub:
   ```bash
   git add .
   git commit -m "Your changes"
   git push origin main
   ```
3. Netlify will automatically:
   - Detect the push
   - Build your site
   - Deploy the new version

## Troubleshooting

### Build Fails

1. **Check Build Logs:**
   - Go to Netlify Dashboard → Deploys → Click on failed deploy
   - Check the build log for errors

2. **Common Issues:**
   - **Node version mismatch:** Update `NODE_VERSION` in `netlify.toml`
   - **Missing dependencies:** Ensure `package.json` has all dependencies
   - **Build command error:** Verify build command works locally

3. **Test Locally:**
   ```bash
   cd frontend
   npm install
   npm run build
   ```

### API Connection Issues

1. **Check Environment Variable:**
   - Verify `VITE_API_URL` is set correctly in Netlify
   - Must be the full URL (including `https://`)

2. **Check CORS:**
   - Verify backend `CORS_ORIGINS` includes your Netlify URL
   - Check browser console for CORS errors

3. **Check Backend:**
   - Verify backend is running on Render
   - Test backend URL directly: `https://your-backend.onrender.com/`

### Routing Issues (404 on refresh)

- The `_redirects` file should handle this
- If issues persist, check `netlify.toml` redirect rules

### Environment Variables Not Working

- Environment variables must start with `VITE_` to be available in Vite builds
- After changing env vars, trigger a new deploy
- Rebuild the site: Netlify Dashboard → Deploys → Trigger deploy

## Netlify Free Tier Limits

- **100GB bandwidth/month** - Usually plenty for most sites
- **300 build minutes/month** - Enough for ~150 builds
- **100 sites** - More than enough
- **Automatic HTTPS** - Included
- **Custom domains** - Supported
- **No spin-down** - Always available

## Production Checklist

- [ ] Backend deployed to Render
- [ ] Frontend deployed to Netlify
- [ ] `VITE_API_URL` set correctly
- [ ] `CORS_ORIGINS` updated on backend
- [ ] All features tested
- [ ] Custom domain configured (optional)
- [ ] SSL certificate active (automatic)

## Quick Reference

**Netlify Site URL:** `https://your-site-name.netlify.app`  
**Backend API URL:** `https://your-backend.onrender.com`  
**Environment Variable:** `VITE_API_URL=https://your-backend.onrender.com`

## Support

- Netlify Docs: https://docs.netlify.com
- Netlify Community: https://community.netlify.com
- Build Logs: Netlify Dashboard → Deploys → [Deploy] → Build log

