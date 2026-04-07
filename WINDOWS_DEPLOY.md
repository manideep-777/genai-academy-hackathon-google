# 🪟 Windows PowerShell Deployment Commands

## The Issue
PowerShell uses **backtick `` ` ``** for line continuation, not backslash `\`

## ✅ CORRECT Command for PowerShell

### Option 1: Using Backticks (Multi-line)
```powershell
gcloud run deploy smart-planner `
  --source . `
  --region us-central1 `
  --allow-unauthenticated `
  --set-env-vars GOOGLE_API_KEY=your api key
```

### Option 2: Single Line (Easiest)
```powershell
gcloud run deploy smart-planner --source . --region us-central1 --allow-unauthenticated --set-env-vars GOOGLE_API_KEY=your-api-key
```

## 🚀 Copy & Paste This (Single Line)

```powershell
gcloud run deploy smart-planner --source . --region us-central1 --allow-unauthenticated --set-env-vars GOOGLE_API_KEY=your-api key
```

## What Will Happen

```
Building using Dockerfile and deploying container to Cloud Run service [smart-planner]...
✓ Building and deploying... Done.
  ✓ Uploading sources
  ✓ Building Container (2-3 minutes)
  ✓ Creating Revision
  ✓ Routing traffic
Done.
Service [smart-planner] revision [smart-planner-00001-xxx] has been deployed.
Service URL: https://smart-planner-xxxxx-uc.a.run.app
```

## Get Your URL After Deployment

```powershell
gcloud run services describe smart-planner --region us-central1 --format 'value(status.url)'
```

## Alternative: Use Git Bash or WSL

If you prefer Unix-style commands:

### Git Bash (if installed)
```bash
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your-api key
```

### WSL (Windows Subsystem for Linux)
```bash
wsl
gcloud run deploy smart-planner \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your-api key
```

## Quick Reference

| Shell | Line Continuation |
|-------|-------------------|
| PowerShell | `` ` `` (backtick) |
| Bash/Zsh | `\` (backslash) |
| Cmd | `^` (caret) |

---

**Just copy the single-line version above and paste it in PowerShell!** 🚀
