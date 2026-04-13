"""
SQLAlchemy ORM models for the SEO Platform.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Keyword(Base):
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    keyword_text = Column(String(500), nullable=False, index=True)
    country = Column(String(10), default="USA")
    monthly_volume = Column(Integer, default=0)
    keyword_difficulty = Column(Float, default=0.0)
    cpc = Column(Float, default=0.0)
    search_intent = Column(String(50), default="Informational")
    content_type = Column(String(50), default="Blog Post")
    ai_search_signal = Column(Boolean, default=False)
    opportunity_score = Column(Float, default=0.0)
    cluster_id = Column(Integer, ForeignKey("clusters.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    cluster = relationship("Cluster", back_populates="keywords")


class Cluster(Base):
    __tablename__ = "clusters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    pillar_keyword = Column(String(500))
    topic_theme = Column(String(200))
    avg_difficulty = Column(Float, default=0.0)
    total_volume = Column(Integer, default=0)
    opportunity_score = Column(Float, default=0.0)
    priority_rank = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    keywords = relationship("Keyword", back_populates="cluster")
    brief = relationship("ContentBrief", back_populates="cluster", uselist=False)


class ContentBrief(Base):
    __tablename__ = "content_briefs"

    id = Column(Integer, primary_key=True, index=True)
    cluster_id = Column(Integer, ForeignKey("clusters.id"), nullable=False)
    page_title = Column(String(500))
    primary_keyword = Column(String(500))
    secondary_keywords = Column(Text)   # JSON array string
    search_intent = Column(String(50))
    target_country = Column(String(10))
    content_format = Column(String(150))
    meta_title = Column(String(100))
    meta_description = Column(String(200))
    h1 = Column(String(500))
    h2_structure = Column(Text)         # JSON array string
    faq_ideas = Column(Text)            # JSON array string
    semantic_terms = Column(Text)       # JSON array string
    internal_links = Column(Text)       # JSON array string
    schema_type = Column(String(100))
    cta = Column(String(500))
    word_count_target = Column(Integer, default=1500)
    created_at = Column(DateTime, default=datetime.utcnow)

    cluster = relationship("Cluster", back_populates="brief")
