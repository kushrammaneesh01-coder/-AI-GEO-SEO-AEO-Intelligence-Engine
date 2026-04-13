"""
Content Brief Generator Service
Template-driven: works 100% offline, no paid AI APIs required.
"""
import json
from typing import List
from sqlalchemy.orm import Session
from app.models import Keyword, Cluster, ContentBrief


# ─── Lookup Maps ─────────────────────────────────────────────────────────────

FORMAT_MAP = {
    "Informational": "Long-form guide (1,800–2,500 words)",
    "Commercial":    "Comparison / review page (2,000–2,800 words)",
    "Transactional": "Service / landing page (800–1,200 words)",
    "Navigational":  "Landing page (600–1,000 words)",
}
SCHEMA_MAP = {
    "Informational": "HowTo + FAQPage",
    "Commercial":    "Review + FAQPage",
    "Transactional": "LocalBusiness + FAQPage",
    "Navigational":  "WebPage",
}
CTA_MAP = {
    "Informational": "Download our free {topic} guide",
    "Commercial":    "Compare top {topic} options and find the best fit",
    "Transactional": "Get a free quote for {topic} today",
    "Navigational":  "Access {topic} resources here",
}
WORD_COUNT_MAP = {
    "Informational": 2000,
    "Commercial":    2400,
    "Transactional": 1000,
    "Navigational":  700,
}


# ─── H2 Structure Generator ───────────────────────────────────────────────────

def _h2s(keyword: str, intent: str, country: str) -> List[str]:
    kw = keyword.title()
    year = 2025
    templates = {
        "Informational": [
            f"What Is {kw}?",
            f"Why {kw} Matters in {country}",
            f"How {kw} Works — Step by Step",
            "Key Factors to Consider",
            "Common Mistakes to Avoid",
            "Expert Tips for Best Results",
            "Frequently Asked Questions",
            "Conclusion & Next Steps",
        ],
        "Commercial": [
            f"Best Options for {kw} in {country} ({year})",
            "How We Evaluated and Ranked Each Option",
            "Top Picks: Detailed Reviews",
            "Side-by-Side Comparison Table",
            f"Pricing Guide: What to Expect",
            "How to Choose the Right Option for You",
            "Frequently Asked Questions",
            "Final Verdict",
        ],
        "Transactional": [
            f"Why Choose Our {kw} Service",
            f"How Our {kw} Process Works",
            "What's Included",
            f"Pricing for {kw}",
            "Service Coverage Areas",
            "What Our Clients Say",
            "Frequently Asked Questions",
            f"Get Started with {kw} Today",
        ],
        "Navigational": [
            f"About {kw}",
            "Key Features & Benefits",
            "How to Get Started",
            "Resources & Support",
            "Frequently Asked Questions",
        ],
    }
    return templates.get(intent, templates["Informational"])


# ─── FAQ Generator ────────────────────────────────────────────────────────────

def _faqs(keyword: str, intent: str, country: str) -> List[str]:
    kw = keyword.lower()
    base = [
        f"What is the best {kw}?",
        f"How much does {kw} cost in {country}?",
        f"Is {kw} worth it?",
        f"What are alternatives to {kw}?",
        f"How long does it take to see results with {kw}?",
        f"How do I get started with {kw}?",
    ]
    extras = {
        "Informational": [f"How do I learn {kw} fast?", f"What are common mistakes with {kw}?"],
        "Transactional": [f"How do I hire the best {kw} provider?", f"What should I look for in a {kw} service?"],
        "Commercial":    [f"Which {kw} option offers the best value?", f"Are there free {kw} options?"],
    }
    return (base + extras.get(intent, []))[:6]


# ─── Semantic Terms Generator ─────────────────────────────────────────────────

def _semantic(keyword: str) -> List[str]:
    additions = ["guide", "tips", "strategy", "best practices", "overview", "complete guide", "how to", "checklist"]
    entities  = ["expert", "agency", "service", "platform", "tool", "solution", "provider", "consultant"]
    words = keyword.split()
    anchor = words[0] if words else keyword
    terms = [f"{keyword} {a}" for a in additions[:4]] + [f"{anchor} {e}" for e in entities[:4]]
    return list(dict.fromkeys(terms))[:8]  # dedupe, keep order


# ─── Main Generate Function ───────────────────────────────────────────────────

def generate_brief(cluster_id: int, db: Session) -> ContentBrief:
    cluster: Cluster = db.query(Cluster).filter(Cluster.id == cluster_id).first()
    if not cluster:
        raise ValueError(f"Cluster {cluster_id} not found")

    # Delete existing brief for this cluster (idempotent)
    db.query(ContentBrief).filter(ContentBrief.cluster_id == cluster_id).delete()

    keywords: List[Keyword] = db.query(Keyword).filter(Keyword.cluster_id == cluster_id).all()
    primary   = cluster.pillar_keyword
    intent    = cluster.topic_theme if cluster.topic_theme in FORMAT_MAP else "Informational"
    country   = keywords[0].country if keywords else "USA"
    secondary = [k.keyword_text for k in keywords if k.keyword_text != primary][:5]
    year      = 2025

    meta_title = f"{primary.title()} in {country} [{year} Guide]"[:100]
    meta_desc  = (
        f"Discover everything about {primary} in {country}. "
        f"Our {year} guide covers best practices, expert tips, and FAQs."
    )[:160]

    internal = [f"→ {cluster.name} Overview (pillar)"] + [
        f"→ {k.keyword_text.title()} (cluster)" for k in keywords[1:3]
    ]

    brief = ContentBrief(
        cluster_id=cluster_id,
        page_title=f"{primary.title()} — The Complete {country} Guide ({year})",
        primary_keyword=primary,
        secondary_keywords=json.dumps(secondary),
        search_intent=intent,
        target_country=country,
        content_format=FORMAT_MAP[intent],
        meta_title=meta_title,
        meta_description=meta_desc,
        h1=f"The Complete Guide to {primary.title()} in {country} ({year})",
        h2_structure=json.dumps(_h2s(primary, intent, country)),
        faq_ideas=json.dumps(_faqs(primary, intent, country)),
        semantic_terms=json.dumps(_semantic(primary)),
        internal_links=json.dumps(internal),
        schema_type=SCHEMA_MAP[intent],
        cta=CTA_MAP[intent].format(topic=primary.title()),
        word_count_target=WORD_COUNT_MAP[intent],
    )
    db.add(brief)
    db.commit()
    db.refresh(brief)
    return brief
