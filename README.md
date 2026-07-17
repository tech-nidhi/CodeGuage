# CodeLens AI — Project Startup Guide

This workspace contains two main components:
1. `codelens-ai`: The FastAPI backend with an AST-based analyzer and PostgreSQL.
2. `frontend`: The Next.js developer dashboard with Monaco Editor, Recharts, and Tailwind CSS.

---

## ⚡ Quick Start

To launch both the backend and frontend automatically, run the helper script in your terminal from this root folder:

```bash
./start.sh
```

The script will:
- Check if Docker is running.
- Start the backend via Docker Compose (`docker compose up -d --build`).
- Wait for the FastAPI app to report healthy.
- Verify frontend dependencies (`npm install` if `node_modules` is missing).
- Boot the Next.js dev server (`npm run dev`).

Once complete, access the app at:
- **Frontend Workspace**: [http://localhost:3000](http://localhost:3000)
- **FastAPI API Server**: [http://localhost:8000](http://localhost:8000)
- **API Health Check**: [http://localhost:8000/v1/health](http://localhost:8000/v1/health)

---

## 🛠️ Manual Startup Instructions

If you prefer to start the components manually in separate terminal windows, follow these steps:

### 1. Start the Backend
The backend runs inside Docker with a PostgreSQL database.

1. Navigate to the backend directory:
   ```bash
   cd codelens-ai
   ```
2. Build and start the Docker containers:
   ```bash
   docker compose up -d --build
   ```
3. Verify backend health:
   ```bash
   curl -s http://127.0.0.1:8000/v1/health
   ```

### 2. Start the Frontend
The frontend requires Node.js installed locally.

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install package dependencies:
   ```bash
   npm install
   ```
3. Start the Next.js Turbopack development server:
   ```bash
   npm run dev
   ```
4. Open [http://localhost:3000](http://localhost:3000) in your web browser.
