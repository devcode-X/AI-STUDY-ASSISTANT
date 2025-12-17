# How to Deploy Backend + Frontend from Same Repository

## 🎯 Key Concept: One Repository, Two Deployments

You have **ONE GitHub repository** with both backend and frontend code. You'll deploy it to **TWO different platforms**, each pointing to a different folder:

```
Your GitHub Repo (hackinfity_kapture)
│
├── main.py              ← Render deploys THIS (backend)
├── requirements.txt
├── render.yaml
│
└── frontend/           ← Vercel deploys THIS (frontend)
    ├── package.json
    ├── src/
    └── dist/
```

---

## 📦 Step-by-Step Deployment

### Step 1: Push Everything to GitHub (One Time)

```bash
# Make sure all your code is in GitHub
git add .
git commit -m "Ready for deployment"
git push origin main
```

**Important:** Push everything - both backend AND frontend folders to the same repository.

---

### Step 2: Deploy Backend to Render

#### A. Create Render Service

1. Go to https://render.com
2. Sign up/Login
3. Click **"New"** → **"Blueprint"** (or "Web Service" for manual)
4. Connect your GitHub account
5. Select your repository: `hackinfity_kapture`

#### B. Render Auto-Configuration

Render will detect `render.yaml` and auto-configure:
- ✅ **Root Directory:** `.` (root - where main.py is)
- ✅ **Build Command:** `pip install -r requirements.txt`
- ✅ **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`

**You don't need to change anything!** Render knows to look in the root directory.

#### C. Set Environment Variables

In Render dashboard:
- `OPENAI_API_KEY` = your OpenAI API key
- `CORS_ORIGINS` = (set this after deploying frontend)

#### D. Deploy

Click "Create Web Service" → Wait for deployment

**Backend URL:** `https://kapture-backend.onrender.com` (or your custom name)

---

### Step 3: Deploy Frontend to Vercel

#### A. Create Vercel Project

1. Go to https://vercel.com
2. Sign up/Login
3. Click **"Add New Project"**
4. Import your GitHub repository: `hackinfity_kapture`

#### B. Configure Vercel Settings

**Important Settings:**

```
Framework Preset: Vite (auto-detected)
Root Directory: frontend          ← Point to frontend folder!
Build Command: npm run build       ← Runs in frontend/ directory
Output Directory: dist             ← Output from frontend/dist
```

**How to set Root Directory:**
1. Click "Edit" next to "Root Directory"
2. Select or type: `frontend`
3. Vercel will now:
   - Look for `package.json` in `frontend/`
   - Run `npm install` in `frontend/`
   - Run `npm run build` in `frontend/`
   - Deploy from `frontend/dist/`

#### C. Set Environment Variables

In Vercel dashboard:
- `VITE_API_URL` = `https://kapture-backend.onrender.com` (your Render backend URL)

#### D. Deploy

Click "Deploy" → Wait for build

**Frontend URL:** `https://kapture.vercel.app` (or your custom name)

---

## 🔄 How It Works

### Same Repository, Different Targets:

```
GitHub Repository: hackinfity_kapture
│
├── Render Deployment
│   ├── Watches: Root directory (.)
│   ├── Looks for: main.py, requirements.txt
│   ├── Builds: Python backend
│   └── Deploys: FastAPI server
│
└── Vercel Deployment
    ├── Watches: frontend/ directory
    ├── Looks for: frontend/package.json
    ├── Builds: React app
    └── Deploys: Static files from frontend/dist/
```

### Automatic Deploys:

- **Push to GitHub** → Both platforms detect changes
- **Render** checks root directory → Deploys backend if `main.py` changes
- **Vercel** checks `frontend/` directory → Deploys frontend if frontend files change
- **Both can deploy independently!**

---

## 📋 Complete Configuration Summary

### Render (Backend) Configuration:

```
Repository: hackinfity_kapture
Root Directory: . (root - default)
Build Command: pip install -r requirements.txt
Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
Environment Variables:
  - OPENAI_API_KEY
  - CORS_ORIGINS (set after frontend deploy)
```

### Vercel (Frontend) Configuration:

```
Repository: hackinfity_kapture
Root Directory: frontend          ← KEY SETTING!
Framework: Vite
Build Command: npm run build
Output Directory: dist
Environment Variables:
  - VITE_API_URL = https://your-backend.onrender.com
```

---

## ✅ Verification Checklist

After deployment:

- [ ] Backend deployed on Render
- [ ] Frontend deployed on Vercel
- [ ] `VITE_API_URL` set in Vercel
- [ ] `CORS_ORIGINS` set in Render (to your Vercel URL)
- [ ] Test frontend → Can it connect to backend?
- [ ] Test upload → Does file upload work?
- [ ] Test API calls → Do all features work?

---

## 🎯 Key Points

1. **One Repository** - Both backend and frontend in same GitHub repo
2. **Two Deployments** - Render for backend, Vercel for frontend
3. **Different Folders** - Each platform points to different directory
4. **Independent Deploys** - Changes to backend don't trigger frontend rebuild (and vice versa)
5. **Auto-Deploy** - Both platforms watch the same repo but different folders

---

## 🔧 Troubleshooting

### Render can't find main.py?
- ✅ Check Root Directory is set to `.` (root)
- ✅ Verify `main.py` is in root of repository

### Vercel can't find package.json?
- ✅ Check Root Directory is set to `frontend`
- ✅ Verify `frontend/package.json` exists

### Frontend can't connect to backend?
- ✅ Check `VITE_API_URL` is set correctly in Vercel
- ✅ Check `CORS_ORIGINS` includes your Vercel URL in Render
- ✅ Verify backend URL is accessible

### Changes not deploying?
- ✅ Make sure you pushed to GitHub
- ✅ Check deployment logs in both platforms
- ✅ Verify you're pushing to the correct branch (usually `main`)

---

## 📸 Visual Guide

```
┌─────────────────────────────────────────┐
│     GitHub Repository                   │
│     hackinfity_kapture                  │
│                                         │
│  ├── main.py                           │
│  ├── requirements.txt                  │
│  ├── render.yaml                       │
│  └── frontend/                         │
│      ├── package.json                  │
│      └── src/                          │
└─────────────────────────────────────────┘
           │                    │
           │                    │
    ┌──────▼──────┐      ┌──────▼──────┐
    │   Render    │      │   Vercel    │
    │             │      │             │
    │ Root: .     │      │ Root:       │
    │ (backend)   │      │ frontend/   │
    │             │      │ (frontend)  │
    └─────────────┘      └─────────────┘
```

---

## 🚀 Quick Start Commands

```bash
# 1. Push everything to GitHub
git add .
git commit -m "Ready for deployment"
git push origin main

# 2. Deploy Backend (Render)
# - Go to render.com
# - Connect repo
# - Auto-detects render.yaml
# - Set OPENAI_API_KEY
# - Deploy!

# 3. Deploy Frontend (Vercel)
# - Go to vercel.com
# - Connect repo
# - Set Root Directory: frontend
# - Set VITE_API_URL
# - Deploy!

# 4. Update CORS
# - Render → Environment → CORS_ORIGINS = your Vercel URL
```

---

## 💡 Pro Tips

1. **Use same branch** - Both platforms should watch `main` branch
2. **Environment variables** - Set them in each platform's dashboard
3. **Custom domains** - Both platforms support free custom domains
4. **Monitor deployments** - Check logs if something fails
5. **Test locally first** - Make sure everything works before deploying

---

## ✅ Summary

**You DON'T need:**
- ❌ Separate repositories
- ❌ Different GitHub accounts
- ❌ Manual file uploads
- ❌ Changing directory structure

**You DO need:**
- ✅ One GitHub repository with both folders
- ✅ Render pointing to root (backend)
- ✅ Vercel pointing to `frontend/` (frontend)
- ✅ Environment variables set in both

**That's it!** Both platforms deploy from the same repo, just different folders. 🎉

