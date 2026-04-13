// Central API client
const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function apiFetch<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "API error");
  }
  // 204 No Content — nothing to parse
  if (res.status === 204) return undefined as T;
  return res.json() as Promise<T>;
}

// ─── Types ────────────────────────────────────────────────────────────────────

export interface Keyword {
  id: number;
  keyword_text: string;
  country: string;
  monthly_volume: number;
  keyword_difficulty: number;
  cpc: number;
  search_intent: string;
  content_type: string;
  opportunity_score: number;
  cluster_id: number | null;
  created_at: string;
}

export interface Cluster {
  id: number;
  name: string;
  pillar_keyword: string;
  topic_theme: string;
  avg_difficulty: number;
  total_volume: number;
  opportunity_score: number;
  priority_rank: number;
  keyword_count: number;
  created_at: string;
}

export interface ContentBrief {
  id: number;
  cluster_id: number;
  page_title: string;
  primary_keyword: string;
  secondary_keywords: string[];
  search_intent: string;
  target_country: string;
  content_format: string;
  meta_title: string;
  meta_description: string;
  h1: string;
  h2_structure: string[];
  faq_ideas: string[];
  semantic_terms: string[];
  internal_links: string[];
  schema_type: string;
  cta: string;
  word_count_target: number;
  created_at: string;
}

export interface Stats {
  total_keywords: number;
  total_clusters: number;
  total_briefs: number;
  avg_opportunity_score: number;
  top_intent: string;
  top_country: string;
}

export interface ResearchResult {
  keyword_text: string;
  country: string;
  monthly_volume: number;
  keyword_difficulty: number;
  search_intent: string;
  opportunity_score: number;
  paa_questions: string[];
  related_searches: string[];
  serp_features: string[];
  suggestions: string[];
  saved: boolean;
}

// ─── API Calls ────────────────────────────────────────────────────────────────

export const api = {
  stats: ()                         => apiFetch<Stats>("/api/stats"),
  keywords: {
    list: ()                        => apiFetch<Keyword[]>("/api/keywords"),
    add:  (body: object)            => apiFetch<Keyword>("/api/keywords", { method: "POST", body: JSON.stringify(body) }),
    bulk: (body: object[])          => apiFetch<Keyword[]>("/api/keywords/bulk", { method: "POST", body: JSON.stringify(body) }),
    del:  (id: number)              => apiFetch<void>(`/api/keywords/${id}`, { method: "DELETE" }),
    clear: ()                       => apiFetch<void>("/api/keywords", { method: "DELETE" }),
    uploadCsv: (form: FormData)     => fetch(`${BASE}/api/keywords/upload`, { method: "POST", body: form }).then(r => r.json()),
  },
  clusters: {
    list: ()                        => apiFetch<Cluster[]>("/api/clusters"),
    generate: ()                    => apiFetch<Cluster[]>("/api/clusters/generate", { method: "POST" }),
  },
  briefs: {
    list: ()                        => apiFetch<ContentBrief[]>("/api/briefs"),
    get:  (id: number)              => apiFetch<ContentBrief>(`/api/briefs/${id}`),
    generate: (cid: number, ai = false)  => apiFetch<ContentBrief>(`/api/briefs/generate/${cid}?use_ai=${ai}`, { method: "POST" }),
    generateAll: (ai = false)            => apiFetch<ContentBrief[]>(`/api/briefs/generate-all?use_ai=${ai}`, { method: "POST" }),
  },
  research: {
    bulk: (keywords: string[], country = "USA") =>
      apiFetch<ResearchResult[]>("/api/research", {
        method: "POST",
        body: JSON.stringify({ keywords, country, auto_save: true }),
      }),
    single: (keyword: string, country = "USA") =>
      apiFetch<ResearchResult>(`/api/research/single?keyword=${encodeURIComponent(keyword)}&country=${country}`, { method: "POST" }),
  },
  export: {
    json: () => `${BASE}/api/export/json`,
    csv:  () => `${BASE}/api/export/csv`,
  },
};
