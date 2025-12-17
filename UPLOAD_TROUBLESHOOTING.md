# Fix File Upload Issue - Troubleshooting Guide

## 🔍 Common Causes & Fixes

### Issue 1: CORS Not Configured ✅ Most Common

**Symptoms:**
- Browser console shows CORS error
- "Access to XMLHttpRequest blocked by CORS policy"
- Network tab shows OPTIONS request failing

**Fix:**

1. **Go to Render Dashboard:**
   - Your Backend Service → Environment tab
   - Add/Update: `CORS_ORIGINS`
   - Value: `https://deploy-hack.vercel.app`
   - **Important:** No trailing slash, include `https://`

2. **Save and Redeploy:**
   - Render will auto-redeploy
   - Wait 2-3 minutes

3. **Verify:**
   - Check browser console - CORS errors should be gone

---

### Issue 2: API URL Not Set in Vercel

**Symptoms:**
- Upload tries to go to `http://localhost:8000`
- Network tab shows wrong backend URL
- 404 errors

**Fix:**

1. **Go to Vercel Dashboard:**
   - Your Project → Settings → Environment Variables
   - Check `VITE_API_URL` exists
   - Value should be: `https://your-backend.onrender.com`
   - **Important:** Must include `https://`, no trailing slash

2. **Redeploy Frontend:**
   - Go to Deploys tab
   - Click "Redeploy" → "Redeploy"
   - Wait for build to complete

3. **Verify:**
   - Open browser console
   - Check Network tab
   - API calls should go to your Render backend URL

---

### Issue 3: Axios Headers Issue

**Symptoms:**
- Upload fails with 400/415 error
- "Unsupported Media Type"
- Backend receives request but rejects it

**Fix:**

The issue is that axios might be setting Content-Type incorrectly. Update the upload function:

**File:** `frontend/src/services/api.js`

**Change this:**
```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}
```

**To this:**
```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    // Let axios set Content-Type automatically for FormData
    transformRequest: [(data) => data],
  })
  return response.data
}
```

**OR better yet, remove Content-Type header entirely:**
```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  // Don't set Content-Type - let browser set it with boundary
  const response = await api.post('/upload', formData)
  return response.data
}
```

---

### Issue 4: File Size Too Large

**Symptoms:**
- Upload works for small files
- Fails for larger files
- Timeout errors

**Fix:**

1. **Check Backend Limits:**
   - Your backend allows up to 100MB (MAX_FILE_SIZE)
   - But Render free tier has memory limits

2. **Check File Size:**
   - Try uploading a smaller file first (< 10MB)
   - If small files work, it's a size issue

3. **Render Memory:**
   - Free tier: 512MB RAM
   - Large PDFs might exceed this
   - Consider upgrading or optimizing

---

### Issue 5: Backend Not Running

**Symptoms:**
- Network timeout
- "Failed to fetch"
- Connection refused

**Fix:**

1. **Check Backend Status:**
   - Visit your Render backend URL directly
   - Should see: `{"message": "Study Agent API is running."}`
   - If not, backend is down or spun down

2. **Render Spin-Down:**
   - Free tier spins down after 15 min inactivity
   - First request takes ~30 seconds to wake up
   - Wait and try again

3. **Check Render Logs:**
   - Render Dashboard → Logs tab
   - Look for errors
   - Check if service is running

---

## 🔧 Step-by-Step Fix

### Step 1: Check Browser Console

1. Open your frontend: https://deploy-hack.vercel.app
2. Press **F12** → **Console** tab
3. Try uploading a file
4. Look for errors:
   - CORS errors?
   - Network errors?
   - 404/500 errors?

### Step 2: Check Network Tab

1. Press **F12** → **Network** tab
2. Try uploading a file
3. Look for the `/upload` request:
   - What URL is it going to?
   - What's the status code?
   - What's the error message?

### Step 3: Fix Based on Error

**CORS Error:**
- Update `CORS_ORIGINS` in Render

**Wrong URL:**
- Update `VITE_API_URL` in Vercel
- Redeploy frontend

**400/415 Error:**
- Fix axios headers (see Issue 3)

**Timeout:**
- Backend might be spun down
- Wait 30 seconds and try again

**500 Error:**
- Check Render logs
- Backend might have an error

---

## ✅ Quick Fix Checklist

- [ ] **CORS_ORIGINS** set in Render = `https://deploy-hack.vercel.app`
- [ ] **VITE_API_URL** set in Vercel = your Render backend URL
- [ ] Frontend redeployed after env var changes
- [ ] Backend redeployed after CORS update
- [ ] Browser console checked for errors
- [ ] Network tab checked for request details
- [ ] Backend URL accessible (visit directly)

---

## 🧪 Test Steps

1. **Test Backend Directly:**
   ```
   Visit: https://your-backend.onrender.com/
   Should see: {"message": "Study Agent API is running."}
   ```

2. **Test API Docs:**
   ```
   Visit: https://your-backend.onrender.com/docs
   Should see Swagger UI
   ```

3. **Test Upload via API Docs:**
   - Go to `/docs`
   - Try `/upload` endpoint
   - Upload a test file
   - If this works, issue is in frontend
   - If this fails, issue is in backend

4. **Test Frontend:**
   - Open browser console (F12)
   - Try uploading
   - Check console for errors
   - Check Network tab for request details

---

## 🔍 Debug Code

Add this to your frontend to see what's happening:

**In `frontend/src/services/api.js`:**

```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  console.log('Uploading to:', API_BASE_URL)
  console.log('File:', file.name, file.size, file.type)
  
  try {
    const response = await api.post('/upload', formData, {
      // Remove Content-Type header - let browser set it
      headers: {},
    })
    console.log('Upload success:', response.data)
    return response.data
  } catch (error) {
    console.error('Upload error:', error)
    console.error('Error response:', error.response)
    throw error
  }
}
```

This will help you see:
- What URL it's trying to use
- File details
- Exact error from backend

---

## 🚨 Most Likely Fix

**90% of upload issues are CORS or API URL:**

1. **Set CORS_ORIGINS in Render:**
   ```
   https://deploy-hack.vercel.app
   ```

2. **Set VITE_API_URL in Vercel:**
   ```
   https://your-backend.onrender.com
   ```

3. **Redeploy both**

4. **Clear browser cache and try again**

---

## 📝 Update API Service (Recommended Fix)

Update `frontend/src/services/api.js` to fix the upload function:

```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  // Create a new axios instance without default JSON headers for this request
  const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
    headers: {
      // Don't set Content-Type - browser will set it with boundary
    },
  })
  return response.data
}
```

Or use the existing api instance but override headers:

```javascript
export const uploadDocument = async (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post('/upload', formData, {
    headers: {
      // Remove Content-Type to let browser set it automatically
    },
    // Override default headers
  })
  return response.data
}
```

---

## 🆘 Still Not Working?

Share these details:

1. **Browser Console Error** (screenshot or copy text)
2. **Network Tab Details:**
   - Request URL
   - Status Code
   - Response body
3. **Backend URL** (to verify it's accessible)
4. **File size** you're trying to upload
5. **Error message** shown in frontend

With these, I can provide a more specific fix!

