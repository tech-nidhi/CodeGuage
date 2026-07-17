#!/bin/bash

# Terminate background jobs on exit (e.g. if the user hits Ctrl+C)
trap 'kill $(jobs -p) 2>/dev/null' EXIT

echo "============================================="
echo "        🚀 Starting CodeLens AI 🚀           "
echo "============================================="

# Get absolute path of workspace root
WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 1. Start the backend services
echo "-> Starting Backend Docker containers..."
cd "$WORKSPACE_DIR/codelens-ai"
if ! docker info >/dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

docker compose up -d --build

echo "-> Waiting for backend to be healthy..."
max_attempts=15
attempt=1
while [ $attempt -le $max_attempts ]; do
    status_code=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/v1/health || true)
    if [ "$status_code" = "200" ]; then
        echo "✅ Backend is healthy and running on port 8000!"
        break
    fi
    echo "   Waiting for backend (Attempt $attempt/$max_attempts)..."
    sleep 2
    attempt=$((attempt + 1))
done

if [ $attempt -gt $max_attempts ]; then
    echo "⚠️ Warning: Backend healthcheck timed out, but proceeding anyway..."
fi

# 2. Start the frontend
echo "-> Checking Frontend dependencies..."
cd "$WORKSPACE_DIR/frontend"

if [ ! -d "node_modules" ]; then
    echo "-> node_modules not found. Installing frontend dependencies..."
    npm install
fi

echo "-> Starting frontend development server..."
npm run dev
