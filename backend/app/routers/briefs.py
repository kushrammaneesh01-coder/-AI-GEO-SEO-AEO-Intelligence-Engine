"""
Briefs router — generate and retrieve content briefs.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Cluster, ContentBrief
from app.schemas import ContentBriefResponse
from app.services.brief_gen import generate_brief

router = APIRouter(prefix="/briefs", tags=["Briefs"])


@router.post("/generate/{cluster_id}", response_model=ContentBriefResponse)
def generate_brief_for_cluster(cluster_id: int, db: Session = Depends(get_db)):
    """Generate (or regenerate) a content brief for a specific cluster."""
    cluster = db.query(Cluster).filter(Cluster.id == cluster_id).first()
    if not cluster:
        raise HTTPException(status_code=404, detail="Cluster not found")
    brief = generate_brief(cluster_id, db)
    return brief


@router.post("/generate-all", response_model=List[ContentBriefResponse])
def generate_all_briefs(db: Session = Depends(get_db)):
    """Generate briefs for all existing clusters."""
    clusters = db.query(Cluster).order_by(Cluster.priority_rank).all()
    if not clusters:
        raise HTTPException(status_code=400, detail="No clusters found. Run /clusters/generate first.")
    return [generate_brief(c.id, db) for c in clusters]


@router.get("", response_model=List[ContentBriefResponse])
def list_briefs(db: Session = Depends(get_db)):
    return db.query(ContentBrief).order_by(ContentBrief.created_at.desc()).all()


@router.get("/{brief_id}", response_model=ContentBriefResponse)
def get_brief(brief_id: int, db: Session = Depends(get_db)):
    brief = db.query(ContentBrief).filter(ContentBrief.id == brief_id).first()
    if not brief:
        raise HTTPException(status_code=404, detail="Brief not found")
    return brief
