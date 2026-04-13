"""
Research router — fetch real keyword data from Google SERP via Scrape.do.
"""
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Keyword
from app.services.serp_scraper import research_keyword, bulk_research
from app.services.clustering import classify_intent, classify_content_type, calc_opportunity_score

router = APIRouter(prefix="/research", tags=["Research"])


class ResearchRequest(BaseModel):
    keywords: List[str]
    country: str = "USA"
    auto_save: bool = True   # Automatically save to DB


class ResearchResult(BaseModel):
    keyword_text: str
    country: str
    monthly_volume: int
    keyword_difficulty: float
    search_intent: str
    opportunity_score: float
    paa_questions: List[str]
    related_searches: List[str]
    serp_features: List[str]
    suggestions: List[str]
    saved: bool = False


@router.post("", response_model=List[ResearchResult])
async def research_keywords(req: ResearchRequest, db: Session = Depends(get_db)):
    """
    Research keywords using Google SERP scraping.
    Returns real volume estimates, difficulty, PAA questions, related searches.
    Optionally saves enriched keywords to DB.
    """
    if not req.keywords:
        raise HTTPException(status_code=400, detail="Provide at least 1 keyword.")
    if len(req.keywords) > 20:
        raise HTTPException(status_code=400, detail="Max 20 keywords per request (rate limit).")

    results = await bulk_research(req.keywords, req.country)
    output = []

    for data in results:
        intent = classify_intent(data["keyword_text"])
        content_type = classify_content_type(intent, data["keyword_text"])
        opp = calc_opportunity_score(data["monthly_volume"], data["keyword_difficulty"], intent)

        saved = False
        if req.auto_save:
            # Check if keyword already exists
            existing = db.query(Keyword).filter(
                Keyword.keyword_text == data["keyword_text"],
                Keyword.country == data["country"],
            ).first()

            if existing:
                # Update existing with fresh data
                existing.monthly_volume = data["monthly_volume"]
                existing.keyword_difficulty = data["keyword_difficulty"]
                existing.search_intent = intent
                existing.content_type = content_type
                existing.opportunity_score = opp
            else:
                kw = Keyword(
                    keyword_text=data["keyword_text"],
                    country=data["country"],
                    monthly_volume=data["monthly_volume"],
                    keyword_difficulty=data["keyword_difficulty"],
                    cpc=data["cpc"],
                    search_intent=intent,
                    content_type=content_type,
                    opportunity_score=opp,
                )
                db.add(kw)
            saved = True

        output.append(ResearchResult(
            keyword_text=data["keyword_text"],
            country=data["country"],
            monthly_volume=data["monthly_volume"],
            keyword_difficulty=data["keyword_difficulty"],
            search_intent=intent,
            opportunity_score=opp,
            paa_questions=data.get("paa_questions", []),
            related_searches=data.get("related_searches", []),
            serp_features=data.get("serp_features", []),
            suggestions=data.get("suggestions", []),
            saved=saved,
        ))

    if req.auto_save:
        db.commit()

    return output


@router.post("/single", response_model=ResearchResult)
async def research_single(keyword: str, country: str = "USA", db: Session = Depends(get_db)):
    """Research a single keyword and save to DB."""
    data = await research_keyword(keyword, country)
    intent = classify_intent(data["keyword_text"])
    content_type = classify_content_type(intent, data["keyword_text"])
    opp = calc_opportunity_score(data["monthly_volume"], data["keyword_difficulty"], intent)

    # Save to DB
    existing = db.query(Keyword).filter(
        Keyword.keyword_text == keyword,
        Keyword.country == country,
    ).first()

    if existing:
        existing.monthly_volume = data["monthly_volume"]
        existing.keyword_difficulty = data["keyword_difficulty"]
        existing.search_intent = intent
        existing.content_type = content_type
        existing.opportunity_score = opp
    else:
        kw = Keyword(
            keyword_text=keyword,
            country=country,
            monthly_volume=data["monthly_volume"],
            keyword_difficulty=data["keyword_difficulty"],
            cpc=0.0,
            search_intent=intent,
            content_type=content_type,
            opportunity_score=opp,
        )
        db.add(kw)

    db.commit()

    return ResearchResult(
        keyword_text=keyword,
        country=country,
        monthly_volume=data["monthly_volume"],
        keyword_difficulty=data["keyword_difficulty"],
        search_intent=intent,
        opportunity_score=opp,
        paa_questions=data.get("paa_questions", []),
        related_searches=data.get("related_searches", []),
        serp_features=data.get("serp_features", []),
        suggestions=data.get("suggestions", []),
        saved=True,
    )
