# Fix PDF Upload Issue

## 🔍 What's Happening

The PDF extraction starts but then fails. The warnings you see are **harmless** - they're just pdfminer complaining about invalid color values in the PDF, but extraction should still work.

## ✅ What I Fixed

1. **Better Error Logging** - Now you'll see exactly where it fails
2. **Better Error Messages** - More helpful error details
3. **Proper Cleanup** - Temp files are cleaned up even on errors

## 🚀 Next Steps

### Step 1: Deploy the Fix

```bash
git add main.py
git commit - m "Improve upload error handling and logging"
git push origin main
```

Render will auto-deploy (or manually redeploy).

### Step 2: Check Render Logs

After deploying, try uploading again and check Render logs:

1. Go to Render Dashboard → Your Service → Logs
2. Try uploading a PDF
3. Look for the new detailed logs:
   - "Starting upload for file..."
   - "File read successfully..."
   - "Starting text extraction..."
   - "Text extraction completed..."
   - Any error messages

### Step 3: Common Issues & Fixes

#### Issue: "No text extracted"

**Possible causes:**
- PDF is image-based (scanned PDF, no text layer)
- PDF is corrupted
- PDF is password-protected
- PDF is empty

**Fix:**
- Try a different PDF
- Use a PDF with actual text (not scanned)
- Make sure PDF isn't password-protected

#### Issue: Timeout

**Possible causes:**
- PDF is too large/complex
- Render free tier timeout (30 seconds)

**Fix:**
- Try a smaller PDF first (< 5MB)
- If it works, the issue is file size
- Consider upgrading Render plan for larger files

#### Issue: Memory Error

**Possible causes:**
- PDF is too large for 512MB RAM (Render free tier)
- Complex PDF with many pages

**Fix:**
- Try smaller PDFs (< 10MB)
- Split large PDFs into smaller ones
- Upgrade Render plan if needed

#### Issue: Database Error

**Possible causes:**
- Database connection issue
- SQLite file permissions

**Fix:**
- Check Render logs for database errors
- If using PostgreSQL, check connection string

## 🧪 Test with Different Files

1. **Try a simple text PDF:**
   - Create a simple PDF with just text
   - Upload it
   - If this works, the issue is with your specific PDF

2. **Try a DOCX file:**
   - Upload a Word document
   - If this works, issue is PDF-specific

3. **Try a small PDF:**
   - Use a small PDF (< 1MB)
   - If this works, issue is file size

## 📊 Check Logs for Specific Errors

After the fix, the logs will show:

**Success:**
```
INFO: Starting upload for file: test.pdf, size: 123456
INFO: File read successfully, size: 123456 bytes
INFO: Temporary file created: /tmp/xyz
INFO: Starting text extraction...
INFO: Text extraction completed, length: 5000
INFO: Generated context_id: abc-123
INFO: Document saved to database successfully
```

**Failure - No Text:**
```
INFO: Starting upload for file: test.pdf
INFO: File read successfully
INFO: Starting text extraction...
INFO: Text extraction completed, length: 0
WARNING: No text extracted from document
ERROR: Could not extract any text from the document
```

**Failure - Exception:**
```
INFO: Starting upload for file: test.pdf
INFO: File read successfully
INFO: Starting text extraction...
ERROR: Error during file upload: [specific error message]
```

## 🔧 Additional Fixes You Can Try

### Option 1: Increase Timeout (if timeout issue)

In Render, you can't easily change timeout, but you can:
- Use smaller files
- Upgrade to paid plan (longer timeouts)

### Option 2: Use Alternative PDF Library

If pdfplumber fails, you could try pypdf2 or pdfminer directly, but pdfplumber is usually best.

### Option 3: Add File Size Check

Add this to prevent oversized files:

```python
# At start of upload_document function
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
if file.size and file.size > MAX_FILE_SIZE:
    raise HTTPException(status_code=400, detail=f"File too large. Maximum size is 50MB.")
```

## ✅ Quick Checklist

- [ ] Code fix deployed to Render
- [ ] Checked Render logs for detailed error
- [ ] Tried different PDF files
- [ ] Tried smaller PDF (< 5MB)
- [ ] Tried DOCX file (to test if PDF-specific)
- [ ] Checked file isn't password-protected
- [ ] Checked file isn't image-only (scanned)

## 🆘 Share These Details

If still not working, share:

1. **Render Logs** (after the fix):
   - Copy the full log output from upload attempt
   - Look for ERROR or WARNING messages

2. **File Details:**
   - File size
   - File type (PDF/DOCX)
   - Is it scanned or text-based?
   - Is it password-protected?

3. **Error Message:**
   - What error shows in frontend?
   - What error shows in browser console?

With these details, I can provide a more specific fix!

