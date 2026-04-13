"""
Pydantic schemas for request validation and API responses.
"""
import json
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, field_validator


# ─── Keyword Schemas ─────────────────────────────────────────────────────────

class KeywordCreate(BaseModel):
    keyword_text: str
    country: str = "USA"
    monthly_volume: int = 0
    keyword_difficulty: float = 0.0
    cpc: float = 0.0
    search_intent: Optional[str] = None  # auto-classified if omitted


class KeywordResponse(BaseModel):
    id: int
    keyword_text: str
    country: str
    monthly_volume: int
    keyword_difficulty: float
    cpc: float
    search_intent: str
    content_type: str
    opportunity_score: float
    cluster_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Cluster Schemas ──────────────────────────────────────────────────────────

class ClusterResponse(BaseModel):
    id: int
    name: str
    pillar_keyword: str
    topic_theme: str
    avg_difficulty: float
    total_volume: int
    opportunity_score: float
    priority_rank: int
    keyword_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class ClusterDetailResponse(ClusterResponse):
    keywords: List[KeywordResponse] = []


# ─── Content Brief Schemas ────────────────────────────────────────────────────

class ContentBriefResponse(BaseModel):
    id: int
    cluster_id: int
    page_title: str
    primary_keyword: str
    secondary_keywords: List[str] = []
    search_intent: str
    target_country: str
    content_format: str
    meta_title: str
    meta_description: str
    h1: str
    h2_structure: List[str] = []
    faq_ideas: List[str] = []
    semantic_terms: List[str] = []
    internal_links: List[str] = []
    schema_type: str
    cta: str
    word_count_target: int
    created_at: datetime

    @field_validator(
        "secondary_keywords", "h2_structure", "faq_ideas",
        "semantic_terms", "internal_links", mode="before"
    )
    @classmethod
    def parse_json_list(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return []
        return v or []

    class Config:
        from_attributes = True


# ─── Stats Schema ─────────────────────────────────────────────────────────────

class StatsResponse(BaseModel):
    total_keywords: int
    total_clusters: int
    total_briefs: int
    avg_opportunity_score: float
    top_intent: str
    top_country: str
