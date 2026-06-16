"""
FastAPI entry point for the AI SEO Platform.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import keywords, clusters, briefs, export, research
from app.models import Keyword, Cluster, ContentBrief  # noqa: ensure models registered
from app.schemas import StatsResponse
from sqlalchemy import func
from app.database import SessionLocal

# ─── Create tables on startup ────────────────────────────────────────────────
Base.metadata.create_all(bind=engine)

# ─── App ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="AI SEO Platform API",
    description="GEO + SEO + AEO content intelligence engine — powered by Gemini AI + SERP scraping",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

import os

# ─── CORS ────────────────────────────────────────────────────────────────────
allow_origins_env = os.getenv("ALLOW_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
allow_origins = [origin.strip() for origin in allow_origins_env.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(keywords.router, prefix="/api")
app.include_router(clusters.router, prefix="/api")
app.include_router(briefs.router,   prefix="/api")
app.include_router(export.router,   prefix="/api")
app.include_router(research.router, prefix="/api")


# ─── Health / Stats ──────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"message": "AI SEO Platform API", "status": "running", "docs": "/docs"}


@app.get("/api/stats", response_model=StatsResponse)
def stats():
    db = SessionLocal()
    try:
        from app.models import Keyword as KW, Cluster as CL, ContentBrief as CB
        total_kw      = db.query(func.count(KW.id)).scalar() or 0
        total_cl      = db.query(func.count(CL.id)).scalar() or 0
        total_br      = db.query(func.count(CB.id)).scalar() or 0
        avg_opp       = db.query(func.avg(KW.opportunity_score)).scalar() or 0.0

        # Top intent
        intent_row = (
            db.query(KW.search_intent, func.count(KW.id).label("cnt"))
            .group_by(KW.search_intent)
            .order_by(func.count(KW.id).desc())
            .first()
        )
        top_intent = intent_row[0] if intent_row else "N/A"

        # Top country
        country_row = (
            db.query(KW.country, func.count(KW.id).label("cnt"))
            .group_by(KW.country)
            .order_by(func.count(KW.id).desc())
            .first()
        )
        top_country = country_row[0] if country_row else "N/A"

        return StatsResponse(
            total_keywords=total_kw,
            total_clusters=total_cl,
            total_briefs=total_br,
            avg_opportunity_score=round(float(avg_opp), 2),
            top_intent=top_intent,
            top_country=top_country,
        )
    finally:
        db.close()
