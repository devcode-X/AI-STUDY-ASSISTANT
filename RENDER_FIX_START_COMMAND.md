# Fix Render Start Command Error

## 🚨 Problem

Render is trying to run:
```
gunicorn your_application.wsgi
```

But your app is FastAPI and needs:
```
uvicorn main:app --host 0.0.0.0 --port $PORT
```

---

## ✅ Quick Fix

### Step 1: Go to Render Dashboard

1. Go to https://dashboard.render.com
2. Click on your service: `deploy_hack` (or whatever you named it)

### Step 2: Go to Settings

1. Click **"Settings"** tab (top menu)
2. Scroll down to **"Build & Deploy"** section

### Step 3: Fix Start Command

1. Find **"Start Command"** field
2. **Delete** the current value: `gunicorn your_application.wsgi`
3. **Enter** the correct command:
   ```
   uvicorn main:app --host 0.0.0.0 --port $PORT
   ```
4. Click **"Save Changes"**

### Step 4: Manual Deploy

1. Go to **"Manual Deploy"** tab (or "Events" tab)
2. Click **"Manual Deploy"** → **"Deploy latest commit"**
3. Wait for deployment to complete

---

## 📋 Complete Settings Check

While you're in Settings, verify these are correct:

### Build & Deploy Section:

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT` ⚠️ Fix this!

### Environment Section:

- **OPENAI_API_KEY** - Your OpenAI API key
- **PYTHON_VERSION** - `3.11.0` (optional)
- **CORS_ORIGINS** - `https://deploy-hack.vercel.app` (set after fixing)

---

## 🎯 Visual Guide

```
Render Dashboard
│
├── Your Service (deploy_hack)
│   │
│   ├── Settings Tab
│   │   │
│   │   └── Build & Deploy Section
│   │       │
│   │       ├── Build Command: pip install -r requirements.txt ✅
│   │       │
│   │       └── Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT ⚠️ FIX THIS!
│   │
│   └── Manual Deploy Tab
│       └── Click "Deploy latest commit"
```

---

## ✅ After Fixing

You should see:
```
==> Build successful 🎉
==> Deploying...
==> Running 'uvicorn main:app --host 0.0.0.0 --port $PORT'
==> Your service is live at https://...
```

---

## 🔍 Why This Happened

Render auto-detected your app as Django/Flask and set the wrong start command. FastAPI uses `uvicorn`, not `gunicorn`.

---

## 🚀 Quick Steps Summary

1. Render Dashboard → Your Service → Settings
2. Find "Start Command"
3. Change to: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Save Changes
5. Manual Deploy → Deploy latest commit
6. Wait for success! ✅

---

## 🆘 Still Not Working?

### Check These:

1. **Verify main.py exists:**
   - Should be in root directory
   - Contains `app = FastAPI(...)`

2. **Check Build Command:**
   - Should be: `pip install -r requirements.txt`
   - Not: `pip install -r requirements.txt && ...`

3. **Check Python Version:**
   - Environment variable: `PYTHON_VERSION = 3.11.0`
   - Or Render auto-detects from runtime.txt

4. **Check Root Directory:**
   - Should be empty (root directory)
   - Not set to a subdirectory

5. **Check Logs:**
   - Go to "Logs" tab
   - Look for any error messages
   - Share error if still failing

---

## ✅ Success Indicators

After fixing, you should see:

```
✓ Build successful
✓ Deploying...
✓ Running 'uvicorn main:app --host 0.0.0.0 --port $PORT'
✓ Service is live
```

And when you visit your backend URL:
```json
{"message": "Study Agent API is running."}
```

---

## 🎯 Next Steps After Fix

1. ✅ Backend deployed successfully
2. ✅ Test backend URL in browser
3. ✅ Update CORS_ORIGINS in Render
4. ✅ Test frontend → backend connection
5. ✅ Verify all features work

---

## 💡 Pro Tip

Save the correct start command somewhere - you might need it again if you recreate the service or if Render resets settings.

**Correct Start Command:**
```
uvicorn main:app --host 0.0.0.0 --port $PORT
```

**Important Notes:**
- Must use `$PORT` (Render's dynamic port)
- Must use `0.0.0.0` (not `localhost` or `127.0.0.1`)
- `main:app` means `main.py` file, `app` variable

