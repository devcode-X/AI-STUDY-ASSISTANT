# Manual Render Setup Guide

## Step-by-Step Instructions for Manual Render Deployment

### Step 1: Source Code Section

**Source Code:**
- ✅ Already selected: `bytebender77 / deploy_hack`
- If wrong, click "Edit" and select your correct repository

---

### Step 2: Service Type

**Select a service type:**
- ✅ Choose: **Web Service**
- This runs your FastAPI backend continuously

---

### Step 3: Name

**Name:**
- Enter: `kapture-backend` (or any name you prefer)
- This will be your service URL: `https://kapture-backend.onrender.com`

---

### Step 4: Project (Optional)

**Project:**
- Leave as "Select a project…" (optional)
- You can create a project later to group services

---

### Step 5: Environment

**Environment:**
- Leave as "Select an environment…" (optional)
- Or select "Production" if you have multiple environments

---

### Step 6: Language ⚠️ IMPORTANT

**Language:**
- ❌ **DON'T use "Docker"** (Render auto-detected this)
- ✅ **Change to: "Python 3"**
- Click the dropdown and select "Python 3"

**Why:** Your app uses Python/FastAPI, not Docker

---

### Step 7: Branch

**Branch:**
- ✅ Keep: `main`
- This is the branch Render will watch for changes

---

### Step 8: Region

**Region:**
- ✅ Keep: **Oregon (US West)** (or choose closest to you)
- All services should be in the same region

---

### Step 9: Root Directory

**Root Directory:**
- ✅ **Leave EMPTY** (don't enter anything)
- Your `main.py` is in the root, so no subdirectory needed
- Only use this if your backend code is in a subfolder (like `backend/`)

---

### Step 10: Instance Type

**Instance Type:**
- ✅ Select: **Free** ($0/month)
- This is enough for development/testing
- Upgrade later if needed

**Free Tier Includes:**
- 512 MB RAM
- 0.1 CPU
- 750 hours/month
- Spins down after 15 min inactivity

---

### Step 11: Build & Start Commands

After selecting "Python 3", Render will show these fields:

**Build Command:**
```
pip install -r requirements.txt
```

**Start Command:**
```
uvicorn main:app --host 0.0.0.0 --port $PORT
```

✅ These should auto-fill, but verify they're correct!

---

### Step 12: Environment Variables

Click **"Add Environment Variable"** and add:

#### Variable 1: OpenAI API Key
- **Name:** `OPENAI_API_KEY`
- **Value:** `your-actual-openai-api-key-here`
- ✅ **Mark as "Secret"** (click the lock icon)

#### Variable 2: Python Version (Optional)
- **Name:** `PYTHON_VERSION`
- **Value:** `3.11.0`

#### Variable 3: CORS Origins (Set after frontend deploy)
- **Name:** `CORS_ORIGINS`
- **Value:** `https://your-frontend-url.vercel.app` (set this after deploying frontend)

---

### Step 13: Advanced Settings (Optional)

Click "Advanced" if you want to configure:

**Health Check Path:**
- Set to: `/` (default)
- Render will check this to see if your service is running

**Auto-Deploy:**
- ✅ Keep enabled (default)
- Auto-deploys when you push to `main` branch

---

### Step 14: Deploy!

1. Review all settings
2. Click **"Create Web Service"**
3. Wait 5-10 minutes for first deployment
4. You'll see build logs in real-time

---

## ✅ Complete Settings Summary

```
Source Code: bytebender77/deploy_hack
Service Type: Web Service
Name: kapture-backend
Project: (empty/optional)
Environment: (empty/optional)
Language: Python 3 ⚠️ (NOT Docker!)
Branch: main
Region: Oregon (US West)
Root Directory: (empty)
Instance Type: Free

Build Command: pip install -r requirements.txt
Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT

Environment Variables:
  - OPENAI_API_KEY = (your key) [SECRET]
  - PYTHON_VERSION = 3.11.0 (optional)
  - CORS_ORIGINS = (set after frontend deploy)
```

---

## 🚨 Common Mistakes to Avoid

1. ❌ **Don't select "Docker"** - Use "Python 3" instead
2. ❌ **Don't set Root Directory** - Leave empty (main.py is in root)
3. ❌ **Don't forget OPENAI_API_KEY** - Required for your app to work
4. ❌ **Don't use wrong Start Command** - Must use `$PORT` variable

---

## 🔍 After Deployment

### Check Deployment Status:

1. **Build Logs:**
   - Watch the build process in real-time
   - Look for "Build successful" message

2. **Service URL:**
   - Your backend will be at: `https://kapture-backend.onrender.com`
   - Test it: Visit the URL in browser
   - Should see: `{"message": "Study Agent API is running."}`

3. **API Docs:**
   - Visit: `https://kapture-backend.onrender.com/docs`
   - Should see Swagger UI with all your endpoints

---

## 📝 Next Steps After Backend Deploys

1. **Note your backend URL:** `https://kapture-backend.onrender.com`

2. **Deploy Frontend to Vercel:**
   - Use the same GitHub repo
   - Set Root Directory to `frontend`
   - Set `VITE_API_URL` = your Render backend URL

3. **Update CORS:**
   - Go back to Render → Your Service → Environment
   - Update `CORS_ORIGINS` = your Vercel frontend URL
   - Redeploy backend

---

## 🆘 Troubleshooting

### Build Fails?
- Check build logs for errors
- Verify `requirements.txt` has all dependencies
- Make sure Python version is correct (3.11.0)

### Service Won't Start?
- Check start command is correct
- Verify `main.py` exists in root
- Check environment variables are set

### API Not Responding?
- Wait a few minutes (first request after spin-down is slow)
- Check service status in Render dashboard
- Verify health check path is `/`

### Can't Connect from Frontend?
- Check `CORS_ORIGINS` includes your frontend URL
- Verify backend URL is correct in frontend env vars
- Make sure backend is running (not spun down)

---

## 💡 Pro Tips

1. **Use Free tier first** - Test everything, upgrade later if needed
2. **Monitor logs** - Check Render dashboard for any errors
3. **Set up alerts** - Get notified if service goes down
4. **Custom domain** - Add your own domain later (free on Render)
5. **Database** - Add PostgreSQL database later if needed (also free tier)

---

## ✅ Quick Checklist

Before clicking "Create Web Service":

- [ ] Language set to "Python 3" (NOT Docker)
- [ ] Root Directory is EMPTY
- [ ] Build Command: `pip install -r requirements.txt`
- [ ] Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- [ ] Instance Type: Free
- [ ] OPENAI_API_KEY environment variable added
- [ ] Branch: main
- [ ] Service name is set

**Ready to deploy!** 🚀

