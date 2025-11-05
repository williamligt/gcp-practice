FROM python:3.11

WORKDIR /app

# Copy requirements first
COPY requirements.txt ./

# Install dependencies
RUN pip install --no-cache-dir --upgrade pip
RUN pip --disable-pip-version-check --no-cache-dir install -r requirements.txt

# Copy app and config
COPY . ./

EXPOSE 8080

CMD streamlit run main.py --server.port=${PORT:-8080} --server.address=0.0.0.0 --server.headless=true --server.enableCORS=false --server.enableXsrfProtection=false --server.enableWebsocketCompression=false --server.runOnSave=false --server.allowRunOnSave=false