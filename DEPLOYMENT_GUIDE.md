# 🚀 Deploy to Google Cloud Run - Step-by-Step Guide

## Prerequisites

1. **Google Cloud Account**
   - Create one at: https://cloud.google.com/
   - $300 free credit for new accounts

2. **Install Google Cloud SDK**
   ```bash
   # Download from: https://cloud.google.com/sdk/docs/install
   # Or use Cloud Shell (browser-based, no install needed)
   ```

3. **Your API Key**
   - Get it from: https://aistudio.google.com/apikey

## 🎯 Quick Deploy (2 Methods)

### Method 1: One-Click Deploy (Easiest)

```bash
# 1. Login to Google Cloud
gcloud auth login

# 2. Set your project
gcloud config set project YOUR_PROJECT_ID

# 3. Deploy (will build and deploy automatically)
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_api_key_here
```

That's it! Your app will be live at a URL like:
```
https://smart-planner-xxxxx-uc.a.run.app
```

### Method 2: Using Deployment Script

```bash
# Make script executable (Linux/Mac)
chmod +x deploy.sh

# Edit deploy.sh and add your API key
# Then run:
./deploy.sh
```

## 📋 Detailed Step-by-Step Guide

### Step 1: Set Up Google Cloud Project

```bash
# Login
gcloud auth login

# Create new project (or use existing)
gcloud projects create my-planner-app --name="Smart Planner"

# Set as active project
gcloud config set project my-planner-app

# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

### Step 2: Prepare Your Code

Ensure you have:
- ✅ `Dockerfile` (already exists)
- ✅ `requirements.txt` (already exists)
- ✅ All Python files (already exists)
- ✅ `index.html` (already exists)

### Step 3: Set Environment Variables

Create a `.env.yaml` file:

```yaml
GOOGLE_API_KEY: "your_api_key_here"
```

**⚠️ IMPORTANT:** Add `.env.yaml` to `.gitignore`:
```bash
echo ".env.yaml" >> .gitignore
```

### Step 4: Deploy to Cloud Run

```bash
# Deploy with environment variables
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --platform managed \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --cpu 1 \
  --timeout 300 \
  --max-instances 10 \
  --env-vars-file .env.yaml
```

**What these flags mean:**
- `--source .` → Build from current directory
- `--region us-central1` → Deploy to US Central region
- `--allow-unauthenticated` → Public access (no login required)
- `--port 8080` → App listens on port 8080
- `--memory 512Mi` → Allocate 512MB RAM
- `--cpu 1` → 1 vCPU
- `--timeout 300` → 5 minute timeout (for long-running requests)
- `--max-instances 10` → Auto-scale up to 10 instances
- `--env-vars-file` → Load environment variables

### Step 5: Wait for Deployment

You'll see output like:
```
Building using Dockerfile and deploying container to Cloud Run service [smart-planner]...
✓ Building and deploying... Done.
  ✓ Uploading sources
  ✓ Building Container
  ✓ Creating Revision
  ✓ Routing traffic
Done.
Service [smart-planner] revision [smart-planner-00001-abc] has been deployed.
Service URL: https://smart-planner-xxxxx-uc.a.run.app
```

### Step 6: Test Your Deployment

```bash
# Get the URL
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)'

# Test API
curl https://your-app-url.run.app/health

# Test planning
curl -X POST https://your-app-url.run.app/plan-day \
  -H "Content-Type: application/json" \
  -d '{"goal": "meeting at 5pm, prepare for interview"}'
```

### Step 7: Open in Browser

```bash
# Open automatically
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)' | xargs open

# Or manually visit the URL
# https://smart-planner-xxxxx-uc.a.run.app
```

## 🎛️ Alternative: Using Google Cloud Console (UI)

### Via Web Interface:

1. **Go to Cloud Run**
   - Visit: https://console.cloud.google.com/run

2. **Click "Create Service"**

3. **Select "Deploy one revision from an existing container image"**
   - Or click "Set up with Cloud Build"

4. **Configure:**
   - Service name: `smart-planner`
   - Region: `us-central1`
   - Authentication: Allow unauthenticated
   - Container port: `8080`

5. **Add Environment Variable:**
   - Name: `GOOGLE_API_KEY`
   - Value: Your API key

6. **Click "Create"**

7. **Wait for deployment** (2-3 minutes)

8. **Click on the service URL** to open your app

## 🔄 Update/Redeploy

To update your deployed app:

```bash
# Just deploy again
gcloud run deploy smart-planner \
  --source . \
  --region us-central1

# Or with different settings
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --memory 1Gi \
  --cpu 2
```

## 📊 Monitoring & Logs

### View Logs
```bash
# Stream logs in real-time
gcloud run services logs tail smart-planner --region us-central1

# Or view in console
# https://console.cloud.google.com/logs
```

### View Metrics
```bash
# Open metrics dashboard
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)' | sed 's|https://||' | xargs -I {} open "https://console.cloud.google.com/run/detail/us-central1/smart-planner/metrics"
```

## 💰 Cost Estimation

### Free Tier (Monthly):
- 2 million requests
- 360,000 GB-seconds of memory
- 180,000 vCPU-seconds

### Beyond Free Tier:
- **Requests:** $0.40 per million requests
- **Memory:** $0.0000025 per GB-second
- **CPU:** $0.00001 per vCPU-second

**Example:** 10,000 requests/month = **FREE**

## 🔒 Security Best Practices

### 1. Use Secret Manager (Recommended)

Instead of environment variables:

```bash
# Create secret
echo -n "your_api_key" | gcloud secrets create gemini-api-key --data-file=-

# Grant access to Cloud Run
gcloud secrets add-iam-policy-binding gemini-api-key \
  --member="serviceAccount:YOUR_PROJECT_NUMBER-compute@developer.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Deploy with secret
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --set-secrets GOOGLE_API_KEY=gemini-api-key:latest
```

### 2. Enable Authentication (Optional)

For private use:

```bash
# Deploy with authentication
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --no-allow-unauthenticated

# Access URL will require Google account login
```

### 3. Add Custom Domain

```bash
# Map custom domain
gcloud run domain-mappings create \
  --service smart-planner \
  --domain planner.yourdomain.com \
  --region us-central1
```

## 🐛 Troubleshooting

### Build Fails
```bash
# Check build logs
gcloud builds log $(gcloud builds list --limit 1 --format 'value(id)')
```

### App Crashes
```bash
# Check logs
gcloud run services logs read smart-planner --region us-central1 --limit 50
```

### Port Issues
- Ensure Dockerfile exposes port 8080
- Ensure FastAPI runs on 0.0.0.0:8080

### Environment Variables Not Working
```bash
# Verify they're set
gcloud run services describe smart-planner --region us-central1 --format 'value(spec.template.spec.containers[0].env)'
```

## 📱 Access Your App

After deployment, you can:

1. **Share the URL** with anyone
2. **Test from anywhere** in the world
3. **Auto-scales** based on traffic
4. **HTTPS** enabled by default
5. **Zero maintenance** required

## 🎓 For Hackathon Judges

### Show Them:

1. **Live Demo Link**
   ```
   https://smart-planner-xxxxx.run.app
   ```

2. **Architecture**
   - Containerized with Docker
   - Deployed on Google Cloud Run
   - Auto-scaling, serverless
   - Production-ready

3. **Features**
   - Multi-agent system
   - Intelligent planning
   - Beautiful UI
   - Mobile-responsive

## ⚡ Quick Commands Reference

```bash
# Deploy
gcloud run deploy smart-planner --source . --region us-central1 --allow-unauthenticated

# Get URL
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)'

# View logs
gcloud run services logs tail smart-planner --region us-central1

# Update
gcloud run deploy smart-planner --source . --region us-central1

# Delete
gcloud run services delete smart-planner --region us-central1
```

## ✅ Deployment Checklist

Before deploying:
- [ ] Google Cloud account created
- [ ] gcloud CLI installed (or use Cloud Shell)
- [ ] Project created/selected
- [ ] Gemini API key obtained
- [ ] `.env.yaml` created with API key
- [ ] `.env.yaml` added to `.gitignore`

Deploy:
- [ ] Run `gcloud run deploy` command
- [ ] Wait for build to complete
- [ ] Get deployment URL
- [ ] Test API endpoint
- [ ] Test UI in browser
- [ ] Share URL!

---

**Your app is now live on Google Cloud Run!** 🚀

Visit your URL and show off your Multi-Agent Smart Day Planner to the world! 🌍
