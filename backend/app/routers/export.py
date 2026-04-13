"""
Export router — download all data as JSON or CSV.
"""
import csv
import io
import json
from datetime import datetime

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Keyword, Cluster, ContentBrief

router = APIRouter(prefix="/export", tags=["Export"])


@router.get("/json")
def export_json(db: Session = Depends(get_db)):
    """Export all keywords, clusters, and briefs as a single JSON."""
    keywords = db.query(Keyword).all()
    clusters = db.query(Cluster).all()
    briefs   = db.query(ContentBrief).all()

    def kw_dict(k):
        return {
            "id": k.id, "keyword_text": k.keyword_text, "country": k.country,
            "monthly_volume": k.monthly_volume, "keyword_difficulty": k.keyword_difficulty,
            "cpc": k.cpc, "search_intent": k.search_intent, "content_type": k.content_type,
            "opportunity_score": k.opportunity_score, "cluster_id": k.cluster_id,
        }

    def cl_dict(c):
        return {
            "id": c.id, "name": c.name, "pillar_keyword": c.pillar_keyword,
            "topic_theme": c.topic_theme, "avg_difficulty": c.avg_difficulty,
            "total_volume": c.total_volume, "opportunity_score": c.opportunity_score,
            "priority_rank": c.priority_rank,
        }

    def br_dict(b):
        def safe_json(val):
            if isinstance(val, str):
                try: return json.loads(val)
                except: return []
            return val or []
        return {
            "id": b.id, "cluster_id": b.cluster_id, "page_title": b.page_title,
            "primary_keyword": b.primary_keyword,
            "secondary_keywords": safe_json(b.secondary_keywords),
            "meta_title": b.meta_title, "meta_description": b.meta_description,
            "h1": b.h1, "h2_structure": safe_json(b.h2_structure),
            "faq_ideas": safe_json(b.faq_ideas),
            "semantic_terms": safe_json(b.semantic_terms),
            "schema_type": b.schema_type, "cta": b.cta,
            "word_count_target": b.word_count_target,
        }

    payload = {
        "exported_at": datetime.utcnow().isoformat(),
        "keywords":  [kw_dict(k) for k in keywords],
        "clusters":  [cl_dict(c) for c in clusters],
        "briefs":    [br_dict(b) for b in briefs],
    }
    return JSONResponse(content=payload)


@router.get("/csv")
def export_csv(db: Session = Depends(get_db)):
    """Export keywords + cluster assignment as a CSV download."""
    keywords = db.query(Keyword).all()
    cluster_map = {c.id: c.name for c in db.query(Cluster).all()}

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id", "keyword_text", "country", "monthly_volume", "keyword_difficulty",
        "cpc", "search_intent", "content_type", "opportunity_score", "cluster_name",
    ])
    for k in keywords:
        writer.writerow([
            k.id, k.keyword_text, k.country, k.monthly_volume, k.keyword_difficulty,
            k.cpc, k.search_intent, k.content_type, k.opportunity_score,
            cluster_map.get(k.cluster_id, ""),
        ])

    output.seek(0)
    filename = f"seo_keywords_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
