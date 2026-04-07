# ⚡ Cloud Run Deployment - Quick Reference Card

## 🎯 FASTEST WAY (Copy & Paste)

```bash
# 1. Login
gcloud auth login

# 2. Set project (create if needed)
gcloud config set project YOUR_PROJECT_ID

# 3. Enable APIs
gcloud services enable run.googleapis.com cloudbuild.googleapis.com

# 4. Deploy (replace YOUR_API_KEY!)
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=YOUR_API_KEY

# 5. Done! Get URL:
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)'
```

**Time: 3 minutes total** ⏱️

---

## 📝 Step-by-Step (First Time)

### Before You Start
- [ ] Google Cloud account (https://cloud.google.com/)
- [ ] Gemini API key (https://aistudio.google.com/apikey)
- [ ] gcloud CLI installed (or use Cloud Shell)

### Deploy Commands
```bash
# Step 1: Login
gcloud auth login

# Step 2: Create project
gcloud projects create smart-planner-YOURNAME

# Step 3: Select project
gcloud config set project smart-planner-YOURNAME

# Step 4: Enable billing (if needed)
# Visit: https://console.cloud.google.com/billing

# Step 5: Enable services
gcloud services enable run.googleapis.com
gcloud services enable cloudbuild.googleapis.com

# Step 6: Deploy
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080 \
  --memory 512Mi \
  --timeout 300s \
  --set-env-vars GOOGLE_API_KEY=your_key_here

# Step 7: Wait 2-3 minutes...

# Step 8: Get your URL
gcloud run services describe smart-planner \
  --region us-central1 \
  --format 'value(status.url)'
```

---

## 🔄 Common Commands

### View Service Info
```bash
gcloud run services describe smart-planner --region us-central1
```

### Get URL
```bash
gcloud run services describe smart-planner \
  --region us-central1 \
  --format 'value(status.url)'
```

### View Logs
```bash
gcloud run services logs tail smart-planner --region us-central1
```

### Update Service
```bash
gcloud run deploy smart-planner --source . --region us-central1
```

### Delete Service
```bash
gcloud run services delete smart-planner --region us-central1
```

---

## 🧪 Test Your Deployment

```bash
# Save URL to variable
URL=$(gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)')

# Test health endpoint
curl $URL/health

# Test API
curl -X POST $URL/plan-day \
  -H "Content-Type: application/json" \
  -d '{"goal": "meeting at 5pm, prepare for interview"}'

# Open in browser
echo "Open this URL: $URL"
```

---

## 🐛 Quick Fixes

### Permission Error
```bash
# Check current project
gcloud config get-value project

# List your projects
gcloud projects list

# Switch project
gcloud config set project PROJECT_ID
```

### API Not Enabled
```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com
```

### Build Failed
```bash
# Check build logs
gcloud builds log $(gcloud builds list --limit 1 --format 'value(id)')
```

### Service Error
```bash
# Check service logs
gcloud run services logs read smart-planner --region us-central1 --limit 50
```

---

## 💡 Pro Tips

### Use Cloud Shell
- No installation needed
- Visit: https://shell.cloud.google.com/
- Everything pre-installed
- Free to use

### Update API Key
```bash
gcloud run services update smart-planner \
  --region us-central1 \
  --set-env-vars GOOGLE_API_KEY=new_key
```

### Custom Domain
```bash
gcloud run domain-mappings create \
  --service smart-planner \
  --domain yourdomain.com \
  --region us-central1
```

### Multiple Regions
```bash
# Deploy to Europe
gcloud run deploy smart-planner \
  --source . \
  --region europe-west1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_key
```

---

## 📊 Regions

Choose the closest region:

| Region | Location |
|--------|----------|
| us-central1 | Iowa, USA |
| us-east1 | South Carolina, USA |
| us-west1 | Oregon, USA |
| europe-west1 | Belgium |
| europe-west2 | London, UK |
| asia-east1 | Taiwan |
| asia-southeast1 | Singapore |

---

## 🎓 For Hackathon

### Share This
```
My Smart Day Planner is live at:
https://smart-planner-xxxxx.run.app

Try it yourself! No signup needed.
```

### Demo Script
1. "I've deployed this on Google Cloud Run"
2. "Here's the live URL..." [show URL]
3. "Let me create a plan..." [type goal]
4. "The system analyzes, generates tasks, schedules everything"
5. "Notice it respects the time constraints"

### Judge Questions
**Q: Where is it hosted?**
A: Google Cloud Run, serverless container platform

**Q: How does it scale?**
A: Auto-scales from 0 to multiple instances based on traffic

**Q: What's the cost?**
A: Free tier covers 2M requests/month. Beyond that, ~$0.40 per million requests.

**Q: Is it production-ready?**
A: Yes - HTTPS by default, auto-scaling, zero-downtime deployments

---

## 📱 Access Methods

### Direct URL
```
https://smart-planner-xxxxx-uc.a.run.app
```

### Using gcloud
```bash
gcloud run services proxy smart-planner --region us-central1
```

### Mobile/Tablet
- Works on any device
- Responsive design
- Touch-friendly

---

## ✅ Success Criteria

Your deployment is successful when:
- [ ] URL loads in browser
- [ ] UI appears correctly
- [ ] Can type a goal
- [ ] Can click "Create Plan"
- [ ] Gets tasks and schedule
- [ ] No errors in console

---

## 🆘 Need Help?

**Full Guides:**
- `DEPLOYMENT_GUIDE.md` - Complete documentation
- `QUICK_DEPLOY.md` - 5-minute start guide
- `DEPLOYMENT_CHECKLIST.md` - Detailed checklist

**Google Docs:**
- https://cloud.google.com/run/docs
- https://cloud.google.com/sdk/docs

**Community:**
- Stack Overflow: `google-cloud-run`
- Google Cloud Community

---

## 🎉 Ready to Deploy!

**Copy this command and run it:**

```bash
gcloud run deploy smart-planner --source . --region us-central1 --allow-unauthenticated --set-env-vars GOOGLE_API_KEY=YOUR_KEY_HERE
```

**Replace `YOUR_KEY_HERE` with your actual Gemini API key!**

---

**Good luck with your deployment!** 🚀
