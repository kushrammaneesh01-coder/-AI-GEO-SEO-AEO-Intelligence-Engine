"""
Keyword Clustering Service
Uses TF-IDF + cosine similarity — no heavy ML, fully local.
"""
import json
from collections import Counter
from typing import List, Dict

from sqlalchemy.orm import Session
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import Keyword, Cluster


# ─── Intent Classification ────────────────────────────────────────────────────

INTENT_SIGNALS = {
    "Transactional": ["buy", "price", "cost", "hire", "near me", "service", "quote", "get", "order", "book"],
    "Commercial":    ["best", "top", "vs", "compare", "review", "alternative", "ranked", "rating"],
    "Navigational":  ["login", "sign in", "account", "website", "official", "portal"],
    "Informational": ["what is", "how to", "why", "guide", "tutorial", "learn", "explain", "tips"],
}

def classify_intent(keyword: str) -> str:
    kw = keyword.lower()
    for intent, signals in INTENT_SIGNALS.items():
        if any(s in kw for s in signals):
            return intent
    return "Informational"


# ─── Content Type Mapping ─────────────────────────────────────────────────────

def classify_content_type(intent: str, keyword: str) -> str:
    kw = keyword.lower()
    if any(q in kw for q in ["how", "what", "why", "when", "who", "?"]):
        return "FAQ"
    return {
        "Transactional": "Landing Page",
        "Commercial":    "Comparison Page",
        "Navigational":  "Landing Page",
    }.get(intent, "Blog Post")


# ─── Opportunity Score ────────────────────────────────────────────────────────

INTENT_WEIGHT = {
    "Transactional": 1.5,
    "Commercial": 1.3,
    "Informational": 1.0,
    "Navigational": 0.7,
}

def calc_opportunity_score(volume: int, difficulty: float, intent: str) -> float:
    diff = max(difficulty, 1.0)
    raw = (volume * (1 / diff)) * INTENT_WEIGHT.get(intent, 1.0)
    return round(min(raw / 100, 100.0), 2)


# ─── TF-IDF Clustering ────────────────────────────────────────────────────────

def _tfidf_cluster(texts: List[str], threshold: float = 0.30) -> Dict[int, List[int]]:
    """Group keyword indices by cosine similarity threshold."""
    if len(texts) <= 1:
        return {i: [i] for i in range(len(texts))}

    try:
        vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=1)
        mat = vec.fit_transform(texts)
        sim = cosine_similarity(mat)
    except Exception:
        return {i: [i] for i in range(len(texts))}

    visited, clusters, cid = set(), {}, 0
    for i in range(len(texts)):
        if i in visited:
            continue
        group = [i]
        visited.add(i)
        for j in range(i + 1, len(texts)):
            if j not in visited and sim[i][j] >= threshold:
                group.append(j)
                visited.add(j)
        clusters[cid] = group
        cid += 1
    return clusters


def _cluster_label(texts: List[str]) -> str:
    """Generate a human-readable cluster name from keyword texts."""
    words = []
    for t in texts:
        words += [w for w in t.split() if len(w) > 3]
    top = [w for w, _ in Counter(words).most_common(3)]
    return " ".join(top).title() if top else (texts[0].title() if texts else "Unnamed")


# ─── Main Run Function ────────────────────────────────────────────────────────

def run_clustering(db: Session) -> List[dict]:
    """
    1. Enrich all keywords with intent + opportunity score.
    2. Clear old clusters.
    3. Re-cluster using TF-IDF.
    4. Persist clusters and update keyword FK.
    """
    keywords: List[Keyword] = db.query(Keyword).all()
    if not keywords:
        return []

    # --- Step 1: Enrich keywords -------------------------------------------------
    for kw in keywords:
        intent = classify_intent(kw.keyword_text)
        kw.search_intent = intent
        kw.content_type = classify_content_type(intent, kw.keyword_text)
        kw.opportunity_score = calc_opportunity_score(
            kw.monthly_volume, kw.keyword_difficulty, intent
        )
        kw.cluster_id = None  # reset

    # --- Step 2: Clear old clusters ----------------------------------------------
    db.query(Cluster).delete()
    db.flush()

    # --- Step 3: Cluster ---------------------------------------------------------
    texts = [kw.keyword_text for kw in keywords]
    raw_clusters = _tfidf_cluster(texts, threshold=0.28)

    # --- Step 4: Persist ---------------------------------------------------------
    results = []
    # Sort clusters by total volume descending for priority ranking
    cluster_items = [
        (cid, [keywords[i] for i in indices])
        for cid, indices in raw_clusters.items()
    ]
    cluster_items.sort(key=lambda x: sum(k.monthly_volume for k in x[1]), reverse=True)

    for rank, (_, kwds) in enumerate(cluster_items, start=1):
        kw_texts = [k.keyword_text for k in kwds]
        total_vol = sum(k.monthly_volume for k in kwds)
        avg_diff  = sum(k.keyword_difficulty for k in kwds) / len(kwds)
        avg_opp   = sum(k.opportunity_score for k in kwds) / len(kwds)
        pillar    = max(kwds, key=lambda x: x.monthly_volume)
        intents   = [k.search_intent for k in kwds]
        dominant_intent = Counter(intents).most_common(1)[0][0]

        cluster = Cluster(
            name=_cluster_label(kw_texts),
            pillar_keyword=pillar.keyword_text,
            topic_theme=dominant_intent,
            avg_difficulty=round(avg_diff, 2),
            total_volume=total_vol,
            opportunity_score=round(avg_opp, 2),
            priority_rank=rank,
        )
        db.add(cluster)
        db.flush()

        for kw in kwds:
            kw.cluster_id = cluster.id

        results.append({
            "id": cluster.id,
            "name": cluster.name,
            "pillar_keyword": cluster.pillar_keyword,
            "keyword_count": len(kwds),
            "total_volume": total_vol,
            "avg_difficulty": round(avg_diff, 2),
            "opportunity_score": round(avg_opp, 2),
            "priority_rank": rank,
        })

    db.commit()
    return results
