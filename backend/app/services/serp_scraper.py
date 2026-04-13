"""
SERP Scraper Service — scrapes Google via Scrape.do to get real keyword data.
Replaces manual keyword input with actual search engine intelligence.
"""
import os
import re
import json
import logging
from typing import List, Dict, Optional
from urllib.parse import quote_plus

import httpx
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

SCRAPE_DO_KEY = os.getenv("SCRAPE_DO_API_KEY", "")
SCRAPE_DO_BASE = "https://api.scrape.do"


async def scrape_google_serp(keyword: str, country: str = "us", num_results: int = 10) -> Dict:
    """
    Scrape Google SERP for a keyword via Scrape.do.
    Returns: title, snippets, PAA questions, related searches, SERP features.
    """
    geo = "us" if country.upper() == "USA" else "uk" if country.upper() == "UK" else "us"
    google_url = f"https://www.google.com/search?q={quote_plus(keyword)}&num={num_results}&gl={geo}&hl=en"

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                SCRAPE_DO_BASE,
                params={
                    "token": SCRAPE_DO_KEY,
                    "url": google_url,
                    "geoCode": geo,
                },
            )
            resp.raise_for_status()
            html = resp.text
    except Exception as e:
        logger.error(f"Scrape.do error for '{keyword}': {e}")
        return _fallback_serp_data(keyword, country)

    return _parse_serp_html(html, keyword, country)


def _parse_serp_html(html: str, keyword: str, country: str) -> Dict:
    """Parse raw Google SERP HTML into structured data."""
    from html.parser import HTMLParser
    import re

    result = {
        "keyword": keyword,
        "country": country,
        "organic_results": [],
        "paa_questions": [],
        "related_searches": [],
        "serp_features": [],
        "estimated_volume": _estimate_volume_from_serp(html),
        "estimated_difficulty": 0,
    }

    # Extract organic result titles and snippets
    # Pattern: <h3 class="...">Title</h3>
    title_pattern = re.compile(r'<h3[^>]*>(.*?)</h3>', re.DOTALL)
    titles = title_pattern.findall(html)
    for i, title in enumerate(titles[:10]):
        clean = re.sub(r'<[^>]+>', '', title).strip()
        if clean and len(clean) > 5:
            result["organic_results"].append({
                "position": i + 1,
                "title": clean,
            })

    # Extract People Also Ask questions
    paa_pattern = re.compile(r'data-q="([^"]+)"', re.DOTALL)
    paa_matches = paa_pattern.findall(html)
    if not paa_matches:
        # Alternative PAA pattern
        paa_pattern2 = re.compile(r'aria-expanded="false"[^>]*>([^<]+\?)', re.DOTALL)
        paa_matches = paa_pattern2.findall(html)
    result["paa_questions"] = [q.strip() for q in paa_matches[:8] if len(q.strip()) > 10]

    # Extract related searches
    related_pattern = re.compile(r'<div[^>]*class="[^"]*BNeawe[^"]*"[^>]*>([^<]+)</div>', re.DOTALL)
    related = related_pattern.findall(html)
    # Filter to likely related search terms
    result["related_searches"] = [
        r.strip() for r in related
        if len(r.strip()) > 5 and len(r.strip()) < 80 and keyword.split()[0].lower() in r.lower()
    ][:8]

    # Detect SERP features
    if "featured-snippet" in html.lower() or "data-attrid" in html:
        result["serp_features"].append("Featured Snippet")
    if "People also ask" in html or "data-q=" in html:
        result["serp_features"].append("PAA")
    if "video-carousel" in html.lower() or "youtube.com/watch" in html:
        result["serp_features"].append("Video Carousel")
    if "local-pack" in html.lower() or "maps.google" in html:
        result["serp_features"].append("Local Pack")
    if "knowledge-panel" in html.lower() or "kp-header" in html:
        result["serp_features"].append("Knowledge Panel")
    if "shopping" in html.lower() or "merchant" in html.lower():
        result["serp_features"].append("Shopping")

    # Estimate difficulty based on SERP competitors
    result["estimated_difficulty"] = _estimate_difficulty(result["organic_results"], html)

    return result


def _estimate_volume_from_serp(html: str) -> int:
    """Rough volume estimate from SERP signals (about X results)."""
    match = re.search(r'About ([\d,]+) results', html)
    if match:
        total = int(match.group(1).replace(",", ""))
        # Rough heuristic: map total results to search volume range
        if total > 1_000_000_000:
            return 100_000
        elif total > 100_000_000:
            return 50_000
        elif total > 10_000_000:
            return 10_000
        elif total > 1_000_000:
            return 5_000
        elif total > 100_000:
            return 1_000
        else:
            return 500
    return 1_000  # default


def _estimate_difficulty(organic_results: List[Dict], html: str) -> float:
    """Estimate keyword difficulty based on SERP."""
    difficulty = 30  # baseline

    # More organic results with strong titles = harder
    if len(organic_results) >= 8:
        difficulty += 10

    # Big brand signals
    big_brands = ["wikipedia", "amazon", "youtube", "reddit", "forbes", "nytimes", "gov", "edu"]
    brand_count = sum(1 for b in big_brands if b in html.lower())
    difficulty += brand_count * 5

    # Featured snippet = competitive
    if "featured-snippet" in html.lower():
        difficulty += 10

    return min(round(difficulty, 1), 95)


def _fallback_serp_data(keyword: str, country: str) -> Dict:
    """Fallback data when scraping fails."""
    return {
        "keyword": keyword,
        "country": country,
        "organic_results": [],
        "paa_questions": [
            f"What is {keyword}?",
            f"How does {keyword} work?",
            f"How much does {keyword} cost?",
            f"Is {keyword} worth it?",
        ],
        "related_searches": [],
        "serp_features": [],
        "estimated_volume": 1000,
        "estimated_difficulty": 30,
    }


async def research_keyword(keyword: str, country: str = "USA") -> Dict:
    """
    Full keyword research: SERP scrape + auto-complete suggestions.
    Returns enriched keyword data ready for DB insertion.
    """
    serp_data = await scrape_google_serp(keyword, country)

    # Also fetch Google Autocomplete suggestions
    suggestions = await _get_autocomplete(keyword, country)

    return {
        "keyword_text": keyword,
        "country": country,
        "monthly_volume": serp_data["estimated_volume"],
        "keyword_difficulty": serp_data["estimated_difficulty"],
        "cpc": 0.0,  # Can't get CPC from SERP alone
        "serp_data": serp_data,
        "suggestions": suggestions,
        "paa_questions": serp_data["paa_questions"],
        "related_searches": serp_data["related_searches"],
        "serp_features": serp_data["serp_features"],
    }


async def _get_autocomplete(keyword: str, country: str = "USA") -> List[str]:
    """Fetch Google Autocomplete suggestions via Scrape.do."""
    geo = "us" if country.upper() == "USA" else "uk"
    url = f"https://suggestqueries.google.com/complete/search?client=chrome&q={quote_plus(keyword)}&gl={geo}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                SCRAPE_DO_BASE,
                params={"token": SCRAPE_DO_KEY, "url": url},
            )
            data = json.loads(resp.text)
            if isinstance(data, list) and len(data) > 1:
                return data[1][:10]
    except Exception as e:
        logger.warning(f"Autocomplete error for '{keyword}': {e}")

    return []


async def bulk_research(keywords: List[str], country: str = "USA") -> List[Dict]:
    """Research multiple keywords sequentially (rate-limit friendly)."""
    results = []
    for kw in keywords:
        res = await research_keyword(kw, country)
        results.append(res)
    return results
