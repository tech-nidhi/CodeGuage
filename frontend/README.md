# CodeLens AI — Developer Intelligence Portal

CodeLens AI is a premium developer intelligence platform built to evaluate code quality, readability, maintainability, complexity, and structural patterns. Acting like a virtual tech lead, it parses scripts through an AST-based analyzer and visualizes code attributes through circular dashboard dimensions, interactive VS Code-style editor highlighting, and telemetry charts.

---

## 🛠️ Technology Stack

- **Core Framework**: [Next.js 16 (App Router)](https://nextjs.org/) & React 19
- **Type Safety**: [TypeScript](https://www.typescript.org/)
- **Style Engine**: [Tailwind CSS v4](https://tailwindcss.com/) (modern CSS variable themes, fluid grids)
- **Code Workspace**: [Monaco Editor (`@monaco-editor/react`)](https://github.com/suren-atoyan/monaco-react)
- **API State Manager**: [TanStack Query (`@tanstack/react-query`)](https://tanstack.com/query/latest)
- **Interactive Visualizations**: [Recharts](https://recharts.org/) (Radar overlay, Telemetry Bar Chart, Historical Trends)
- **Micro-Animations**: [Framer Motion](https://www.framer.com/motion/) (glowing radial fills, hover effects)
- **Icon Set**: [Lucide React](https://lucide.dev/)

---

## 📁 Folder Architecture

The Next.js frontend maintains a modular, decoupled folder structure:

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx              # Sets up SEO, Providers wrapper, and structural grids
│   │   ├── page.tsx                # Marketing Landing Page with SVG product mockups
│   │   ├── globals.css             # Tailwind v4 directives, custom font imports, scrollbars
│   │   ├── globals.css             # Tailwind v4 theme variables, glassy panel utilities
│   │   └── analyze/
│   │       ├── page.tsx            # Editor Workspace (Monaco integration, templates, history)
│   │       └── [id]/
│   │           └── page.tsx        # Report Page (circular scores, findings, telemetry cards)
│   ├── components/
│   │   ├── ui/                     # Shared UI primitives (Card, Button, Badge, Skeleton)
│   │   ├── charts.tsx              # Recharts Radar, Bar, and line area trend charts
│   │   ├── code-editor.tsx         # Monaco Editor wrapper with line highlight and focal jump
│   │   ├── issue-card.tsx          # Warnings list card with severity banners and code links
│   │   ├── score-card.tsx          # SVG animated score rings (Excellent, Good, Critical)
│   │   ├── sidebar.tsx             # Interactive platform navigation & health metrics
│   │   └── layout-wrapper.tsx      # Conditional layout engine hiding sidebar on marketing routes
│   ├── hooks/
│   │   └── use-submissions.ts      # React Query hooks for health status, submission polling
│   └── lib/
│       └── api.ts                  # Axios/fetch wrappers mapping backend JSON structures
├── next.config.ts                  # Handles CORS rewrite proxy mapping to local port 8000
├── tsconfig.json
└── package.json
```

---

## ⚡ Setup & Startup Instructions

Follow these steps to run both the FastAPI backend and the Next.js frontend locally:

### 1. Launch the FastAPI Backend
The backend utilizes PostgreSQL and is pre-configured to run inside Docker.
Navigate to the backend directory and spin up the containers:
```bash
cd codelens-ai
docker compose up -d --build
```
This boots:
- A PostgreSQL database on port `5432`
- The FastAPI application server on `http://127.0.0.1:8000`

Verify the backend is healthy by calling:
```bash
curl -s http://127.0.0.1:8000/v1/health
```

### 2. Startup the Next.js Frontend
Open a new terminal session, navigate to the frontend folder, and install the dependencies:
```bash
cd frontend
npm install
```

Boot the Next.js development server:
```bash
npm run dev
```
The application will boot at **`http://localhost:3000`**.

---

## 🔗 CORS Bypass: Next.js API Rewrite Proxy

The backend FastAPI server does not register CORS middleware by default. To prevent browser connection errors when requesting resources from port `8000` from origin `localhost:3000`, a Next.js `rewrites` proxy rule is configured inside `next.config.ts`:

```typescript
// next.config.ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  async rewrites() {
    return [
      {
        source: "/v1/:path*",
        destination: "http://127.0.0.1:8000/v1/:path*", // Proxies transparently
      },
    ];
  },
};

export default nextConfig;
```

All API transactions point to `/v1/*` locally, which Next.js resolves on the server side, ensuring a seamless interface connection.

---

## 🌟 Interactive UX Features

### 🔍 Monaco Line Focus Highlighting
Clicking the line badge (e.g. `Line 11`) on any code warning card on the report dashboard will automatically scroll the read-only Monaco Editor view to center the code, position the cursor on that line, and briefly draw a custom indigo glowing background overlay across that code segment to isolate the violation.

### 🧪 Browser History Cache
Since the API backend does not expose a list submissions endpoint, the frontend registers all code analysis transactions made in this browser into `localStorage` (caching the full code, timestamp, score, and state). This populates the **Recent Workspace Submissions** list in real-time.

### 📊 Real-Time Server Health Indicator
The global sidebar incorporates a status monitor querying `/v1/health`. It displays whether the API server is online, the database connectivity status, the compiler version, and the active list of AST analyzers configured in FastAPI.
