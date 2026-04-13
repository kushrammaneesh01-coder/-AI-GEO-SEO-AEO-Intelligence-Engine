"""
AI Content Brief Generator — uses Gemini (primary) or Groq (fallback).
Generates production-quality SEO content briefs using real AI.
"""
import os
import json
import logging
from typing import List, Optional

import httpx
from dotenv import load_dotenv
from sqlalchemy.orm import Session

from app.models import Keyword, Cluster, ContentBrief

load_dotenv()
logger = logging.getLogger(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")


# ─── Gemini API Call ──────────────────────────────────────────────────────────

async def _call_gemini(prompt: str) -> Optional[str]:
    """Call Google Gemini 2.0 Flash API."""
    if not GEMINI_API_KEY:
        return None

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 4096,
        },
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        logger.error(f"Gemini API error: {e}")
        return None


# ─── Groq API Call (Fallback) ─────────────────────────────────────────────────

async def _call_groq(prompt: str) -> Optional[str]:
    """Call Groq API with Llama model as fallback."""
    if not GROQ_API_KEY:
        return None

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llama-3.1-70b-versatile",
        "messages": [
            {"role": "system", "content": "You are an expert SEO content strategist. Always respond in valid JSON format."},
            {"role": "user", "content": prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 4096,
    }

    try:
        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return None


# ─── AI Call (Gemini first, Groq fallback) ────────────────────────────────────

async def _call_ai(prompt: str) -> Optional[str]:
    """Try Gemini first, then Groq as fallback."""
    result = await _call_gemini(prompt)
    if result:
        logger.info("Brief generated via Gemini API")
        return result

    result = await _call_groq(prompt)
    if result:
        logger.info("Brief generated via Groq API (fallback)")
        return result

    logger.warning("All AI APIs failed — using template fallback")
    return None


# ─── Brief Generation Prompt ─────────────────────────────────────────────────

def _build_prompt(
    pillar_keyword: str,
    secondary_keywords: List[str],
    intent: str,
    country: str,
    paa_questions: List[str] = None,
) -> str:
    kws_str = ", ".join(secondary_keywords[:5]) if secondary_keywords else "none"
    paa_str = "\n".join(f"- {q}" for q in (paa_questions or [])[:6])

    return f"""You are an expert SEO content strategist specializing in {country} market.

Generate a detailed SEO content brief for the following keyword cluster.

PRIMARY KEYWORD: {pillar_keyword}
SECONDARY KEYWORDS: {kws_str}
SEARCH INTENT: {intent}
TARGET COUNTRY: {country}
YEAR: 2025

PEOPLE ALSO ASK QUESTIONS:
{paa_str if paa_str else "- Generate relevant FAQs"}

Generate a complete content brief in this EXACT JSON format (no markdown, just raw JSON):
{{
  "page_title": "compelling page title with keyword + year",
  "meta_title": "under 60 chars, includes primary keyword",
  "meta_description": "under 160 chars, compelling, includes keyword",
  "h1": "clear H1 heading with primary keyword",
  "content_format": "e.g. Long-form guide (2000-2500 words)",
  "word_count_target": 2000,
  "h2_structure": [
    "H2 section 1",
    "H2 section 2",
    "... 6-8 sections covering the topic comprehensively"
  ],
  "faq_ideas": [
    "FAQ question 1?",
    "FAQ question 2?",
    "... 5-6 real questions users would ask"
  ],
  "semantic_terms": [
    "LSI term 1", "LSI term 2", "... 8-10 related terms for topical coverage"
  ],
  "internal_links": [
    "→ Related Topic 1 (pillar)",
    "→ Related Topic 2 (cluster)"
  ],
  "schema_type": "appropriate schema markup type",
  "cta": "compelling call-to-action text"
}}

RULES:
- Make the brief specific to {country} market (use local terminology, laws, agencies)
- H2s must cover the topic deeply — not generic filler
- FAQs should be real questions people search for
- Semantic terms should improve topical authority
- Meta title MUST be under 60 characters
- Meta description MUST be under 160 characters
- Respond ONLY with valid JSON, no other text"""


# ─── Parse AI Response ────────────────────────────────────────────────────────

def _parse_ai_brief(raw: str) -> Optional[dict]:
    """Extract JSON from AI response (handles markdown code blocks)."""
    # Strip markdown code blocks
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        # Remove first and last lines (```json and ```)
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1])

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Try to find JSON in the text
        start = cleaned.find("{")
        end = cleaned.rfind("}") + 1
        if start >= 0 and end > start:
            try:
                return json.loads(cleaned[start:end])
            except json.JSONDecodeError:
                pass
    return None


# ─── Main AI Brief Generator ─────────────────────────────────────────────────

async def generate_ai_brief(cluster_id: int, db: Session) -> ContentBrief:
    """
    Generate a content brief using AI (Gemini/Groq).
    Falls back to template-based generation if AI fails.
    """
    cluster: Cluster = db.query(Cluster).filter(Cluster.id == cluster_id).first()
    if not cluster:
        raise ValueError(f"Cluster {cluster_id} not found")

    # Delete existing brief for this cluster
    db.query(ContentBrief).filter(ContentBrief.cluster_id == cluster_id).delete()

    keywords: List[Keyword] = db.query(Keyword).filter(Keyword.cluster_id == cluster_id).all()
    primary = cluster.pillar_keyword
    intent = cluster.topic_theme if cluster.topic_theme else "Informational"
    country = keywords[0].country if keywords else "USA"
    secondary = [k.keyword_text for k in keywords if k.keyword_text != primary][:5]

    # Build prompt and call AI
    prompt = _build_prompt(primary, secondary, intent, country)
    raw_response = await _call_ai(prompt)

    if raw_response:
        parsed = _parse_ai_brief(raw_response)
        if parsed:
            brief = ContentBrief(
                cluster_id=cluster_id,
                page_title=parsed.get("page_title", f"{primary.title()} — Complete Guide"),
                primary_keyword=primary,
                secondary_keywords=json.dumps(secondary),
                search_intent=intent,
                target_country=country,
                content_format=parsed.get("content_format", "Long-form guide (2000-2500 words)"),
                meta_title=parsed.get("meta_title", f"{primary.title()} Guide 2025")[:100],
                meta_description=parsed.get("meta_description", f"Learn about {primary}")[:200],
                h1=parsed.get("h1", f"Complete Guide to {primary.title()}"),
                h2_structure=json.dumps(parsed.get("h2_structure", [])),
                faq_ideas=json.dumps(parsed.get("faq_ideas", [])),
                semantic_terms=json.dumps(parsed.get("semantic_terms", [])),
                internal_links=json.dumps(parsed.get("internal_links", [])),
                schema_type=parsed.get("schema_type", "HowTo + FAQPage"),
                cta=parsed.get("cta", f"Learn more about {primary}"),
                word_count_target=parsed.get("word_count_target", 2000),
            )
            db.add(brief)
            db.commit()
            db.refresh(brief)
            return brief

    # Fallback to template-based generation
    logger.info(f"Falling back to template brief for cluster {cluster_id}")
    from app.services.brief_gen import generate_brief
    return generate_brief(cluster_id, db)
