FROM node:24-alpine AS topography-build
WORKDIR /app/next-app
COPY next-app/package.json next-app/package-lock.json ./
RUN npm ci
COPY next-app/ ./
RUN npm run build:topography

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY --from=topography-build /app/static/topography /app/static/topography

EXPOSE 8501

HEALTHCHECK --interval=10s --timeout=5s --start-period=20s CMD ["python", "-c", "from urllib.request import urlopen; assert urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3).read().strip() == b'ok'"]

CMD ["streamlit", "run", "app.py", \
     "--server.port=8501", \
     "--server.address=0.0.0.0", \
     "--server.headless=true", \
     "--browser.gatherUsageStats=false"]
