# Deployment Guide

## Quick Deploy Options

### Option 1: Render (Recommended - Free Tier Available)

1. Create account at https://render.com
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Environment**: Python 3.11
5. Click "Create Web Service"

Your app will be live at: `https://your-app-name.onrender.com`

### Option 2: Railway (Easy & Fast)

1. Go to https://railway.app
2. Click "Start a New Project" → "Deploy from GitHub repo"
3. Railway auto-detects the Dockerfile and deploys automatically
4. Get your public URL from the dashboard

### Option 3: Fly.io (Global Edge Network)

```bash
# Install flyctl
curl -L https://fly.io/install.sh | sh

# Login
fly auth login

# Deploy
fly launch
fly deploy
```

### Option 4: Docker + Any Cloud Provider

Build and push to Docker Hub:
```bash
docker build -t yourusername/tourism-agent .
docker push yourusername/tourism-agent
```

Then deploy to:
- AWS ECS
- Google Cloud Run
- Azure Container Instances
- DigitalOcean App Platform

## Environment Variables

You **MUST** set the following environment variable in your deployment dashboard:

- `GROQ_API_KEY`: Your Groq API key (get one from [console.groq.com](https://console.groq.com))

Without this key, the AI features will fail (though the app will fallback to regex).

## Health Check Endpoint

For deployment monitoring, you can add this to `main.py`:

```python
@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

## Free Tier Limitations

Most free tiers have:
- Sleep after 15 min inactivity (Render)
- 500 hours/month (Railway)
- Limited compute resources

For production, consider paid tiers.

## Post-Deployment Testing

Test your deployed app:
```bash
# Replace with your actual URL
curl "https://your-app.onrender.com/plan?place=Paris"
```

## Troubleshooting

**Issue**: App crashes with "Address already in use"
**Fix**: Ensure `--host 0.0.0.0 --port $PORT` in start command

**Issue**: Static files not loading
**Fix**: Check that `static/` directory is included in deployment

**Issue**: Slow first request
**Fix**: Free tier apps sleep after inactivity; first request wakes them up
