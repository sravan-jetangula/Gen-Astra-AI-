# Gen Astra AI - Deployment Guide

## 📋 Pre-Deployment Checklist

- [ ] Groq API key obtained
- [ ] Firebase project created
- [ ] Firebase Phone Auth enabled
- [ ] Service account credentials downloaded
- [ ] Code pushed to GitHub
- [ ] Environment variables prepared

## 🚀 Streamlit Cloud Deployment

### Step 1: Prepare Repository

1. **Initialize Git repository** (if not already done)
```bash
git init
git add .
git commit -m "Initial commit: Gen Astra AI"
```

2. **Create GitHub repository**
   - Go to https://github.com/new
   - Create repository named `gen-astra-ai`
   - Don't initialize with README (we already have one)

3. **Push code to GitHub**
```bash
git remote add origin https://github.com/YOUR_USERNAME/gen-astra-ai.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud

1. **Sign up for Streamlit Cloud**
   - Go to https://share.streamlit.io
   - Sign in with GitHub
   - Authorize Streamlit to access repositories

2. **Create New App**
   - Click "New app" button
   - Select your repository: `YOUR_USERNAME/gen-astra-ai`
   - Branch: `main`
   - Main file path: `app.py`

3. **Configure Advanced Settings**
   - Click "Advanced settings"
   - Python version: 3.9+ (recommended: 3.11)

4. **Add Secrets**
   
   In the secrets section, add:
   
   ```toml
   GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxx"
   FIREBASE_CREDENTIALS = "eyJ0eXBlIjoic2VydmljZV9hY2NvdW50Iiwi..."
   ```
   
   **How to get FIREBASE_CREDENTIALS:**
   
   ```bash
   # On Linux/Mac:
   base64 -w 0 firebase-credentials.json
   
   # On Windows PowerShell:
   [Convert]::ToBase64String([IO.File]::ReadAllBytes("firebase-credentials.json"))
   ```

5. **Deploy**
   - Click "Deploy!" button
   - Wait 2-5 minutes for initial deployment
   - App will be live at `https://YOUR_APP_NAME.streamlit.app`

### Step 3: Post-Deployment Verification

1. **Test the deployment**
   - Visit your app URL
   - Verify landing page loads correctly
   - Test authentication flow
   - Upload and analyze sample code
   - Verify all features work

2. **Monitor logs**
   - Click "Manage app" in Streamlit Cloud
   - View logs for any errors
   - Check resource usage

## 🔧 Local Testing (Before Deployment)

### Windows PowerShell

```powershell
# Set environment variables
$env:GROQ_API_KEY="your_groq_api_key"
$env:FIREBASE_CREDENTIALS="your_base64_credentials"

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

### Linux/Mac Terminal

```bash
# Set environment variables
export GROQ_API_KEY="your_groq_api_key"
export FIREBASE_CREDENTIALS="your_base64_credentials"

# Install dependencies
pip3 install -r requirements.txt

# Run app
streamlit run app.py
```

## 🔑 Environment Variables Reference

### GROQ_API_KEY
- **Required**: Yes
- **Source**: https://console.groq.com
- **Format**: String starting with `gsk_`
- **Example**: `gsk_1234567890abcdef`

### FIREBASE_CREDENTIALS
- **Required**: For production authentication
- **Source**: Firebase Console > Project Settings > Service Accounts
- **Format**: Base64-encoded JSON
- **Size**: ~2000-3000 characters

## 📊 Deployment Options Comparison

### Streamlit Cloud (Recommended)

**Pros:**
- Free tier available
- Easy deployment
- Automatic HTTPS
- GitHub integration
- No server management

**Cons:**
- Resource limits on free tier
- Public by default (can be made private)

**Cost:** Free tier → $20-$200/month for teams

### Alternative: Docker Deployment

1. **Create Dockerfile**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

2. **Build and Run**
```bash
docker build -t gen-astra-ai .
docker run -p 8501:8501 \
  -e GROQ_API_KEY="your_key" \
  -e FIREBASE_CREDENTIALS="your_creds" \
  gen-astra-ai
```

### Alternative: Heroku Deployment

1. **Create Procfile**
```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

2. **Deploy**
```bash
heroku create gen-astra-ai
heroku config:set GROQ_API_KEY="your_key"
heroku config:set FIREBASE_CREDENTIALS="your_creds"
git push heroku main
```

## 🔐 Security Best Practices

1. **Never commit secrets**
   - Use `.gitignore` for sensitive files
   - Use environment variables
   - Rotate API keys regularly

2. **Firebase Security Rules**
   - Configure proper authentication rules
   - Limit API access by domain (in production)
   - Enable rate limiting

3. **Streamlit Cloud Security**
   - Use secrets management
   - Enable password protection for private apps
   - Monitor usage and logs

## 🐛 Troubleshooting Deployment

### Issue: App won't start

**Check:**
- All dependencies in `requirements.txt`
- Python version compatibility (3.9+)
- No syntax errors in code
- Check deployment logs

### Issue: Environment variables not working

**Solution:**
```toml
# In Streamlit Cloud secrets, use:
GROQ_API_KEY = "value"  # Not GROQ_API_KEY="value"

# Format must match exactly
```

### Issue: Firebase authentication fails

**Check:**
- Base64 encoding is correct
- No line breaks in base64 string
- Firebase project has Phone Auth enabled
- Service account has proper permissions

### Issue: Import errors

**Solution:**
- Verify all imports in `requirements.txt`
- Check for version compatibility
- Update package versions if needed

## 📈 Scaling Considerations

### For High Traffic (1000+ users)

1. **Upgrade Streamlit Cloud tier**
   - Team or Enterprise plan
   - More resources and concurrent users

2. **Optimize code**
   - Cache API responses
   - Use session state efficiently
   - Implement request queuing

3. **Database upgrade**
   - Move from SQLite to PostgreSQL
   - Use managed database service

4. **Add CDN**
   - Serve static assets via CDN
   - Cache PDF reports

## 🎯 Post-Deployment Tasks

1. **Set up monitoring**
   - Track error rates
   - Monitor API usage
   - Set up alerts

2. **Create backup strategy**
   - Backup user history database
   - Export important analytics

3. **Documentation**
   - Update README with live URL
   - Create user guide
   - Document API limits

4. **Marketing**
   - Share on social media
   - Submit to showcases
   - Gather user feedback

## 📞 Support

For deployment issues:
- Check Streamlit docs: https://docs.streamlit.io
- Community forum: https://discuss.streamlit.io
- GitHub issues: Create issue in your repo

---

**Deployment Status Checklist:**

- [ ] Code pushed to GitHub
- [ ] Secrets configured in Streamlit Cloud
- [ ] App deployed successfully
- [ ] All features tested on production URL
- [ ] Firebase authentication working
- [ ] Groq API calls successful
- [ ] PDF generation working
- [ ] History persistence verified
- [ ] Custom domain configured (optional)
- [ ] Analytics set up (optional)

**Your app is ready to launch! 🚀**
