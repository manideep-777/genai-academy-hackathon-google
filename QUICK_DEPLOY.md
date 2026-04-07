# 🚀 Quick Deploy to Cloud Run (5 Minutes)

## Step 1: Install Google Cloud SDK

### Windows:
```bash
# Download installer
https://cloud.google.com/sdk/docs/install#windows
```

### Mac:
```bash
brew install --cask google-cloud-sdk
```

### Linux:
```bash
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
```

### OR Use Cloud Shell (No Install!)
Visit: https://shell.cloud.google.com/

## Step 2: Login and Setup

```bash
# Login
gcloud auth login

# Create or select project
gcloud projects create smart-planner-demo
gcloud config set project smart-planner-demo

# Enable APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

## Step 3: Get Your Gemini API Key

1. Go to: https://aistudio.google.com/apikey
2. Click "Create API Key"
3. Copy the key

## Step 4: Deploy

### Option A: One Command (Easiest)

```bash
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_api_key_here
```

### Option B: Using Script

```bash
# Set your API key
export GOOGLE_API_KEY=your_api_key_here

# Set project (if different)
export GCP_PROJECT_ID=smart-planner-demo

# Run deployment script
./deploy.sh
```

## Step 5: Done! 🎉

You'll get a URL like:
```
https://smart-planner-xxxxx-uc.a.run.app
```

Open it in your browser and start planning!

## 📋 Full Example Session

```bash
# 1. Login
gcloud auth login

# 2. Create project
gcloud projects create smart-planner-demo
gcloud config set project smart-planner-demo

# 3. Enable services
gcloud services enable run.googleapis.com cloudbuild.googleapis.com

# 4. Deploy (replace YOUR_KEY with actual key)
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=YOUR_KEY

# 5. Wait 2-3 minutes...

# 6. Get URL
gcloud run services describe smart-planner \
  --region us-central1 \
  --format 'value(status.url)'

# 7. Open in browser!
```

## 🎯 What Happens

1. **Builds Container** (1-2 min)
   - Packages your app
   - Installs dependencies
   - Creates Docker image

2. **Deploys to Cloud Run** (30 sec)
   - Uploads to Google Cloud
   - Creates service
   - Gets public URL

3. **Ready!** (Total: 2-3 min)
   - App is live
   - Auto-scaling enabled
   - HTTPS by default

## 💡 Tips

### Update Your App
```bash
# Just deploy again!
gcloud run deploy smart-planner --source . --region us-central1
```

### View Logs
```bash
gcloud run services logs tail smart-planner --region us-central1
```

### Test API
```bash
# Get URL first
URL=$(gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)')

# Test health
curl $URL/health

# Test planning
curl -X POST $URL/plan-day \
  -H "Content-Type: application/json" \
  -d '{"goal": "meeting at 5pm"}'
```

### Delete Service
```bash
gcloud run services delete smart-planner --region us-central1
```

## 🔧 Troubleshooting

### "Permission Denied"
```bash
# Enable billing
gcloud billing accounts list
gcloud billing projects link smart-planner-demo --billing-account=ACCOUNT_ID
```

### "Project not found"
```bash
# List projects
gcloud projects list

# Set correct project
gcloud config set project YOUR_PROJECT_ID
```

### "API not enabled"
```bash
# Enable required APIs
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com
```

## ✅ Success Checklist

- [ ] gcloud CLI installed (or using Cloud Shell)
- [ ] Logged in with `gcloud auth login`
- [ ] Project created and selected
- [ ] APIs enabled
- [ ] Gemini API key obtained
- [ ] Deploy command run successfully
- [ ] Got deployment URL
- [ ] Tested in browser
- [ ] App is working!

## 🎓 Show to Judges

Once deployed, you can say:

> "This is deployed on Google Cloud Run, a serverless container platform. It auto-scales from 0 to many instances based on traffic, costs only when in use, and includes automatic HTTPS. I can show you the live deployment right now..."

Then open the URL and demo it!

---

**Need help?** See full guide: `DEPLOYMENT_GUIDE.md`
