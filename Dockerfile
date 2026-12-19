FROM node:22-bookworm-slim AS web
WORKDIR /build/frontend
COPY frontend/package.json ./
RUN npm install --legacy-peer-deps --no-audit --no-fund
COPY frontend/ ./
ENV EXPO_NO_DOTENV=1
ENV EXPO_PUBLIC_BACKEND_URL=""
ENV CI=1
RUN npx expo export --platform web --output-dir dist

FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=web /build/frontend/dist ./static
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
