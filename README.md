# Streamlit App on Google Cloud Run

A simple Streamlit application configured for deployment on Google Cloud Run.

## Local Development

1. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the app:
```bash
streamlit run main.py
```

## Deployment to Google Cloud Run

1. Make sure you have the Google Cloud CLI installed and authenticated
2. Set your project ID:
```bash
gcloud config set project YOUR_PROJECT_ID
```

3. Build and deploy:
```bash
gcloud run deploy streamlit-app \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080
```

## Key Configuration for Cloud Run

- Uses `PORT` environment variable (Cloud Run automatically sets this)
- Streamlit configured with `--server.headless=true` for serverless deployment
- CORS and XSRF protection disabled for Cloud Run compatibility
- Binds to `0.0.0.0` address to accept external traffic