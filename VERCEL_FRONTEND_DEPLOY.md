# Deploy Frontend to Vercel - Step by Step Guide

## 🚀 Quick Overview

Deploy your React frontend to Vercel in 5 minutes!

---

## 📋 Prerequisites

Before starting, make sure:
- ✅ Your code is pushed to GitHub
- ✅ Your backend is deployed on Render (you'll need the backend URL)
- ✅ You have a Vercel account (sign up at https://vercel.com - it's free)

---

## Step 1: Go to Vercel

1. Visit https://vercel.com
2. Sign up or Log in
   - You can sign up with GitHub (recommended - easiest)
   - Or use email

---

## Step 2: Create New Project

1. Click **"Add New Project"** button (top right)
2. You'll see your GitHub repositories listed

---

## Step 3: Import Your Repository

1. Find your repository: `bytebender77/deploy_hack` (or your repo name)
2. Click **"Import"** next to your repository

---

## Step 4: Configure Project Settings

Vercel will show a configuration screen. Here's what to set:

### Framework Preset
- ✅ **Auto-detected:** Vite
- If not auto-detected, select "Vite" from dropdown

### Root Directory ⚠️ IMPORTANT
- Click **"Edit"** next to "Root Directory"
- Change from `.` (root) to: `frontend`
- This tells Vercel to look in the `frontend/` folder

### Build Command
- Should auto-fill: `npm run build`
- If not, enter: `npm run build`

### Output Directory
- Should auto-fill: `dist`
- If not, enter: `dist`

### Install Command
- Should auto-fill: `npm install`
- Leave as is

---

## Step 5: Environment Variables

Click **"Environment Variables"** section and add:

### Variable 1: API URL
- **Name:** `VITE_API_URL`
- **Value:** `https://kapture-backend.onrender.com`
  - Replace with your actual Render backend URL
  - Get this from your Render dashboard

Click **"Add"** after entering

---

## Step 6: Deploy!

1. Review all settings:
   ```
   Framework: Vite
   Root Directory: frontend
   Build Command: npm run build
   Output Directory: dist
   Environment Variables: VITE_API_URL = (your backend URL)
   ```

2. Click **"Deploy"** button

3. Wait 2-5 minutes for build to complete

---

## Step 7: Get Your Frontend URL

After deployment completes:
- Your frontend will be at: `https://kapture.vercel.app` (or similar)
- Vercel gives you a random name, or you can set a custom name

**Save this URL!** You'll need it for the next step.

---

## Step 8: Update Backend CORS

Now you need to tell your backend to accept requests from your frontend:

1. Go to **Render Dashboard**
2. Click on your backend service: `kapture-backend`
3. Go to **"Environment"** tab
4. Find or add: `CORS_ORIGINS`
5. Set value to: `https://kapture.vercel.app` (your Vercel URL)
6. Click **"Save Changes"**
7. Render will auto-redeploy

---

## ✅ Complete Settings Summary

### Vercel Configuration:
```
Repository: bytebender77/deploy_hack
Framework: Vite
Root Directory: frontend          ← KEY SETTING!
Build Command: npm run build
Output Directory: dist
Install Command: npm install

Environment Variables:
  VITE_API_URL = https://kapture-backend.onrender.com
```

---

## 🎯 Visual Guide

```
Vercel Dashboard
│
├── Add New Project
│   │
│   ├── Import: bytebender77/deploy_hack
│   │
│   ├── Framework: Vite
│   │
│   ├── Root Directory: frontend  ← Change this!
│   │
│   ├── Build: npm run build
│   │
│   ├── Output: dist
│   │
│   └── Environment Variables:
│       └── VITE_API_URL = https://...
│
└── Deploy!
```

---

## 🔍 After Deployment

### Test Your Deployment:

1. **Visit your Vercel URL:**
   - Should see your React app loading

2. **Test Features:**
   - Try uploading a document
   - Generate flashcards
   - Take a quiz
   - All should connect to your Render backend

3. **Check Browser Console:**
   - Press F12 → Console tab
   - Look for any errors
   - Should see API calls to your backend

---

## 🚨 Troubleshooting

### Build Fails?

**Error: "Cannot find package.json"**
- ✅ Check Root Directory is set to `frontend`
- ✅ Verify `frontend/package.json` exists in your repo

**Error: "Module not found"**
- ✅ Check build logs in Vercel
- ✅ Make sure all dependencies are in `package.json`
- ✅ Try rebuilding

**Error: "Build command failed"**
- ✅ Check Vercel build logs
- ✅ Verify `npm run build` works locally
- ✅ Test: `cd frontend && npm install && npm run build`

### Frontend Can't Connect to Backend?

**CORS Errors:**
- ✅ Check `CORS_ORIGINS` is set in Render
- ✅ Make sure it includes your Vercel URL
- ✅ Redeploy backend after updating CORS

**API Calls Fail:**
- ✅ Verify `VITE_API_URL` is set correctly in Vercel
- ✅ Check backend is running (visit backend URL in browser)
- ✅ Check browser console for error messages

**404 Errors:**
- ✅ Check `VITE_API_URL` has correct backend URL
- ✅ Make sure backend URL doesn't have trailing slash
- ✅ Verify backend is accessible

---

## 🔄 Automatic Deployments

Vercel automatically deploys when you push to GitHub:

1. **Push to GitHub:**
   ```bash
   git add .
   git commit -m "Update frontend"
   git push origin main
   ```

2. **Vercel detects changes:**
   - Watches `frontend/` directory
   - Only rebuilds if frontend files change

3. **Auto-deploys:**
   - Builds new version
   - Deploys automatically
   - You get a new deployment URL

---

## 📝 Custom Domain (Optional)

### Add Your Own Domain:

1. Go to Vercel Dashboard → Your Project → Settings → Domains
2. Click "Add Domain"
3. Enter your domain (e.g., `kapture.com`)
4. Follow DNS setup instructions
5. Vercel provides free SSL certificate

---

## 🎨 Vercel Features

### Preview Deployments:
- Every push creates a preview URL
- Test changes before merging
- Share preview links with team

### Analytics:
- View page views
- Performance metrics
- User analytics (optional)

### Environment Variables:
- Set different vars for production/preview
- Secure secret storage
- Easy management

---

## ✅ Deployment Checklist

Before deploying:
- [ ] Code pushed to GitHub
- [ ] Backend deployed on Render
- [ ] Backend URL noted
- [ ] Vercel account created

During deployment:
- [ ] Repository imported
- [ ] Root Directory set to `frontend`
- [ ] Build command: `npm run build`
- [ ] Output directory: `dist`
- [ ] `VITE_API_URL` environment variable set
- [ ] Deploy button clicked

After deployment:
- [ ] Frontend URL saved
- [ ] Backend CORS updated with frontend URL
- [ ] Tested frontend → backend connection
- [ ] All features working

---

## 🚀 Quick Start Commands

```bash
# 1. Make sure frontend code is pushed
git add frontend/
git commit -m "Ready for Vercel deployment"
git push origin main

# 2. Deploy to Vercel (via dashboard)
# - Go to vercel.com
# - Import repo
# - Set Root Directory: frontend
# - Set VITE_API_URL
# - Deploy!

# 3. Update Render CORS
# - Go to Render dashboard
# - Set CORS_ORIGINS = your Vercel URL
```

---

## 💡 Pro Tips

1. **Use same GitHub account** - Makes connecting easier
2. **Set custom project name** - Easier to find later
3. **Enable preview deployments** - Test before production
4. **Monitor build logs** - Catch errors early
5. **Set up notifications** - Get alerts on deployments

---

## 📊 Vercel Free Tier

**What you get:**
- ✅ Unlimited deployments
- ✅ 100GB bandwidth/month
- ✅ Automatic HTTPS
- ✅ Custom domains
- ✅ Preview deployments
- ✅ No spin-down (always fast)
- ✅ Global CDN

**Limits:**
- 100GB bandwidth/month (usually plenty)
- Build time limits (generous for small projects)

---

## 🎯 Summary

**To deploy frontend:**

1. Go to vercel.com
2. Import your GitHub repo
3. **Set Root Directory to `frontend`** ⚠️ Most important!
4. Set `VITE_API_URL` = your Render backend URL
5. Click Deploy
6. Update backend CORS with your Vercel URL

**That's it!** Your frontend will be live in minutes. 🎉

---

## 🆘 Need Help?

- Vercel Docs: https://vercel.com/docs
- Vercel Support: https://vercel.com/support
- Check build logs in Vercel dashboard
- Check browser console for frontend errors
- Check Render logs for backend errors

