# 🚀 AI SEO Platform — GEO + SEO + AEO Intelligence Engine

An AI-powered MVP for keyword clustering, content brief generation, and SEO intelligence — built with **FastAPI** + **Next.js** + **Tailwind CSS**.

## ✨ Features

- **Keyword Input** — Manual add or CSV upload
- **Auto-Classification** — Intent (Informational / Commercial / Transactional / Navigational)
- **TF-IDF Clustering** — Groups keywords into semantic clusters using cosine similarity
- **Opportunity Scoring** — `(Volume × 1/KD) × Intent Weight` — prioritized by ROI
- **Content Brief Generator** — Full SEO briefs with H1, H2, FAQs, meta tags, schema, CTA
- **Dashboard** — Stats overview, top priority clusters, quick actions
- **Export** — Download data as JSON or CSV

## 🏗️ Architecture

```
seo-platform/
├── backend/               # FastAPI (Python)
│   ├── app/
│   │   ├── main.py        # Entry point
│   │   ├── database.py    # SQLAlchemy + SQLite
│   │   ├── models.py      # ORM: Keywords, Clusters, Briefs
│   │   ├── schemas.py     # Pydantic v2 schemas
│   │   ├── routers/       # keywords, clusters, briefs, export
│   │   └── services/      # clustering.py, brief_gen.py
│   ├── requirements.txt
│   └── .env
├── frontend/              # Next.js 16 + Tailwind
│   ├── src/
│   │   ├── app/           # Dashboard, Keywords, Clusters, Briefs, Export pages
│   │   ├── components/    # Sidebar
│   │   └── lib/api.ts     # Typed API client
│   └── .env.local
├── start-backend.bat      # One-click backend startup
└── start-frontend.bat     # One-click frontend startup
```

## 🛠️ Local Setup

### Prerequisites

- **Python 3.9+**
- **Node.js 18+**
- **npm**

### Backend

```bash
cd seo-platform/backend
python -m venv venv

# Windows
.\venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Backend runs at: **http://localhost:8000**
Swagger docs: **http://localhost:8000/docs**

### Frontend

```bash
cd seo-platform/frontend
npm install
npm run dev
```

Frontend runs at: **http://localhost:3000**

### One-Click (Windows)

```
Double-click start-backend.bat   (Terminal 1)
Double-click start-frontend.bat  (Terminal 2)
```

## 📡 API Endpoints

| Method | Route                          | Description                    |
|--------|--------------------------------|--------------------------------|
| POST   | `/api/keywords`                | Add single keyword             |
| POST   | `/api/keywords/bulk`           | Add multiple keywords          |
| POST   | `/api/keywords/upload`         | Upload CSV file                |
| GET    | `/api/keywords`                | List all keywords              |
| DELETE | `/api/keywords/{id}`           | Delete a keyword               |
| POST   | `/api/clusters/generate`       | Run TF-IDF clustering          |
| GET    | `/api/clusters`                | List all clusters              |
| GET    | `/api/clusters/{id}`           | Cluster details + keywords     |
| POST   | `/api/briefs/generate/{id}`    | Generate brief for cluster     |
| POST   | `/api/briefs/generate-all`     | Generate all briefs            |
| GET    | `/api/briefs`                  | List all briefs                |
| GET    | `/api/briefs/{id}`             | Get single brief               |
| GET    | `/api/export/json`             | Export all data as JSON        |
| GET    | `/api/export/csv`              | Export keywords as CSV         |
| GET    | `/api/stats`                   | Dashboard summary              |

## 🗄️ Database

Uses **SQLite** by default (zero config).

To switch to **PostgreSQL**, update `backend/.env`:

```
DATABASE_URL=postgresql://user:password@localhost:5432/seo_platform
```

Then install the driver:

```bash
pip install psycopg2-binary
```

## 🚀 Free Deployment Guide

### Backend → Railway

1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Set root directory to `seo-platform/backend`
3. Railway auto-detects Python
4. Set environment variables:
   - `DATABASE_URL` — Railway provisions PostgreSQL (use the connection string)
5. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. Deploy → Railway gives you a URL like `https://your-app.railway.app`

### Frontend → Vercel

1. Go to [vercel.com](https://vercel.com) → New Project → Import from GitHub
2. Set root directory to `seo-platform/frontend`
3. Vercel auto-detects Next.js
4. Set environment variable:
   - `NEXT_PUBLIC_API_URL` = your Railway backend URL (e.g. `https://your-app.railway.app`)
5. Deploy → Vercel gives you a URL like `https://your-app.vercel.app`

### Alternative: Render (Free Tier)

1. [render.com](https://render.com) → New Web Service → Connect GitHub
2. Root directory: `seo-platform/backend`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add PostgreSQL database from Render dashboard
6. Set `DATABASE_URL` in environment variables

## 📊 CSV Format

```csv
keyword_text,country,monthly_volume,keyword_difficulty,cpc
solar panel installation cost,USA,50000,45,2.50
best solar companies,USA,30000,55,3.00
how do solar panels work,USA,90000,38,0.80
```

Only `keyword_text` is required. Other columns are optional (defaults: USA, 0, 0, 0).

## 🔧 Tech Stack

| Layer      | Technology                    |
|------------|-------------------------------|
| Backend    | Python 3.9 + FastAPI          |
| Frontend   | Next.js 16 + Tailwind CSS     |
| Database   | SQLite (local) / PostgreSQL   |
| Clustering | scikit-learn (TF-IDF)         |
| Styling    | Glassmorphism dark theme      |
| Export     | JSON + CSV                    |

## 📝 License

MIT
