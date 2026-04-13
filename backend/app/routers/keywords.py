"""
Keywords router — manual add, CSV upload, list, delete.
"""
import csv
import io
from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Keyword
from app.schemas import KeywordCreate, KeywordResponse
from app.services.clustering import classify_intent, classify_content_type, calc_opportunity_score

router = APIRouter(prefix="/keywords", tags=["Keywords"])


def _enrich_and_create(data: KeywordCreate, db: Session) -> Keyword:
    intent = data.search_intent or classify_intent(data.keyword_text)
    content_type = classify_content_type(intent, data.keyword_text)
    opp = calc_opportunity_score(data.monthly_volume, data.keyword_difficulty, intent)

    kw = Keyword(
        keyword_text=data.keyword_text.strip(),
        country=data.country.upper(),
        monthly_volume=data.monthly_volume,
        keyword_difficulty=data.keyword_difficulty,
        cpc=data.cpc,
        search_intent=intent,
        content_type=content_type,
        opportunity_score=opp,
    )
    db.add(kw)
    return kw


@router.post("", response_model=KeywordResponse, status_code=201)
def add_keyword(payload: KeywordCreate, db: Session = Depends(get_db)):
    """Add a single keyword manually."""
    kw = _enrich_and_create(payload, db)
    db.commit()
    db.refresh(kw)
    return kw


@router.post("/bulk", response_model=List[KeywordResponse], status_code=201)
def add_keywords_bulk(payload: List[KeywordCreate], db: Session = Depends(get_db)):
    """Add multiple keywords at once."""
    kws = [_enrich_and_create(p, db) for p in payload]
    db.commit()
    for kw in kws:
        db.refresh(kw)
    return kws


@router.post("/upload", response_model=List[KeywordResponse], status_code=201)
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Upload a CSV file. Required column: keyword_text
    Optional: country, monthly_volume, keyword_difficulty, cpc
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted.")

    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))

    if "keyword_text" not in (reader.fieldnames or []):
        raise HTTPException(status_code=422, detail="CSV must contain a 'keyword_text' column.")

    created = []
    for row in reader:
        text = row.get("keyword_text", "").strip()
        if not text:
            continue
        data = KeywordCreate(
            keyword_text=text,
            country=row.get("country", "USA"),
            monthly_volume=int(row.get("monthly_volume", 0) or 0),
            keyword_difficulty=float(row.get("keyword_difficulty", 0) or 0),
            cpc=float(row.get("cpc", 0) or 0),
        )
        created.append(_enrich_and_create(data, db))

    db.commit()
    for kw in created:
        db.refresh(kw)
    return created


@router.get("", response_model=List[KeywordResponse])
def list_keywords(skip: int = 0, limit: int = 200, db: Session = Depends(get_db)):
    return db.query(Keyword).offset(skip).limit(limit).all()


@router.delete("/{keyword_id}", status_code=204)
def delete_keyword(keyword_id: int, db: Session = Depends(get_db)):
    kw = db.query(Keyword).filter(Keyword.id == keyword_id).first()
    if not kw:
        raise HTTPException(status_code=404, detail="Keyword not found")
    db.delete(kw)
    db.commit()


@router.delete("", status_code=204)
def delete_all_keywords(db: Session = Depends(get_db)):
    """Clear all keywords and reset clusters."""
    from app.models import Cluster, ContentBrief
    db.query(ContentBrief).delete()
    db.query(Keyword).delete()
    db.query(Cluster).delete()
    db.commit()
