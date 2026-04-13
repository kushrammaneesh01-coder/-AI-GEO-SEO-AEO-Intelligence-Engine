"""
Clusters router — generate clusters, list, detail view.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Cluster, Keyword
from app.schemas import ClusterResponse, ClusterDetailResponse
from app.services.clustering import run_clustering

router = APIRouter(prefix="/clusters", tags=["Clusters"])


@router.post("/generate", response_model=List[ClusterResponse])
def generate_clusters(db: Session = Depends(get_db)):
    """Re-run TF-IDF clustering on all keywords."""
    kw_count = db.query(Keyword).count()
    if kw_count == 0:
        raise HTTPException(status_code=400, detail="No keywords found. Add keywords first.")

    results = run_clustering(db)

    # Fetch full Cluster ORM objects for response
    ids = [r["id"] for r in results]
    clusters = db.query(Cluster).filter(Cluster.id.in_(ids)).all()

    # Attach keyword_count
    cluster_kw_count = {c.id: len(c.keywords) for c in clusters}

    response = []
    for c in sorted(clusters, key=lambda x: x.priority_rank):
        response.append(ClusterResponse(
            id=c.id,
            name=c.name,
            pillar_keyword=c.pillar_keyword,
            topic_theme=c.topic_theme,
            avg_difficulty=c.avg_difficulty,
            total_volume=c.total_volume,
            opportunity_score=c.opportunity_score,
            priority_rank=c.priority_rank,
            keyword_count=cluster_kw_count.get(c.id, 0),
            created_at=c.created_at,
        ))
    return response


@router.get("", response_model=List[ClusterResponse])
def list_clusters(db: Session = Depends(get_db)):
    clusters = db.query(Cluster).order_by(Cluster.priority_rank).all()
    return [
        ClusterResponse(
            **{k: getattr(c, k) for k in ClusterResponse.model_fields if k != "keyword_count"},
            keyword_count=len(c.keywords),
        )
        for c in clusters
    ]


@router.get("/{cluster_id}", response_model=ClusterDetailResponse)
def get_cluster(cluster_id: int, db: Session = Depends(get_db)):
    c = db.query(Cluster).filter(Cluster.id == cluster_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Cluster not found")
    return ClusterDetailResponse(
        **{k: getattr(c, k) for k in ClusterResponse.model_fields if k != "keyword_count"},
        keyword_count=len(c.keywords),
        keywords=c.keywords,
    )
