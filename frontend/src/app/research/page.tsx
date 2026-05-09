"use client";
import { useState } from "react";
import { api, ResearchResult } from "@/lib/api";

const INTENT_BADGE: Record<string, string> = {
  Informational:  "badge-info",
  Commercial:     "badge-commercial",
  Transactional:  "badge-transactional",
  Navigational:   "badge-navigational",
};

export default function ResearchPage() {
  const [input, setInput]       = useState("");
  const [country, setCountry]   = useState("USA");
  const [results, setResults]   = useState<ResearchResult[]>([]);
  const [selected, setSelected] = useState<ResearchResult | null>(null);
  const [loading, setLoading]   = useState(false);
  const [msg, setMsg]           = useState("");

  const flash = (m: string) => { setMsg(m); setTimeout(() => setMsg(""), 5000); };

  const handleResearch = async () => {
    const keywords = input.split("\n").map(k => k.trim()).filter(Boolean);
    if (!keywords.length) return flash("❌ Enter at least 1 keyword");
    if (keywords.length > 20) return flash("❌ Max 20 keywords at a time");

    setLoading(true);
    try {
      const res = await api.research.bulk(keywords, country);
      setResults(res);
      if (res.length > 0) setSelected(res[0]);
      flash(`✅ Researched ${res.length} keywords — saved to DB`);
    } catch (e) {
      const error = e as Error;
      flash(`❌ ${error.message}`);
    }
    finally { setLoading(false); }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">🔍 Keyword Research</h1>
        <p className="text-slate-500 text-sm mt-1">
          Scrape real Google SERP data — volume estimates, difficulty, PAA questions, related searches
        </p>
      </div>

      {msg && <div className="glass px-4 py-3 text-sm text-slate-200">{msg}</div>}

      {/* Input */}
      <div className="glass p-6">
        <h2 className="font-semibold text-white mb-3">Enter Keywords (one per line)</h2>
        <div className="flex gap-4">
          <textarea
            className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500 min-h-32 resize-y font-mono"
            placeholder={"solar panel installation cost\nbest solar companies USA\nhow do solar panels work\nsolar tax credit 2025"}
            value={input} onChange={e => setInput(e.target.value)} rows={5}
          />
          <div className="flex flex-col gap-3 w-44">
            <select
              className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
              value={country} onChange={e => setCountry(e.target.value)}>
              <option value="USA">🇺🇸 USA</option>
              <option value="UK">🇬🇧 UK</option>
              <option value="Global">🌐 Global</option>
            </select>
            <button onClick={handleResearch} className="btn-primary h-12" disabled={loading}>
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Scraping…
                </span>
              ) : "🚀 Research"}
            </button>
            <p className="text-[10px] text-slate-600">Max 20 keywords/batch</p>
          </div>
        </div>
      </div>

      {/* Results */}
      {results.length > 0 && (
        <div className="grid grid-cols-12 gap-6">
          {/* Results List */}
          <div className="col-span-5 space-y-2">
            <h2 className="font-semibold text-white text-sm mb-2">Results ({results.length})</h2>
            {results.map((r, i) => (
              <div key={i}
                className={`glass p-4 cursor-pointer transition-all hover:border-indigo-500/40
                  ${selected?.keyword_text === r.keyword_text ? "border-indigo-500/60" : ""}`}
                onClick={() => setSelected(r)}>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-white font-medium truncate">{r.keyword_text}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-xs text-slate-500">Vol: <span className="text-indigo-300">{r.monthly_volume.toLocaleString()}</span></span>
                      <span className="text-xs text-slate-500">KD: <span className="text-purple-300">{r.keyword_difficulty}</span></span>
                      <span className="text-xs text-amber-400">{r.opportunity_score}</span>
                    </div>
                  </div>
                  <span className={`badge ${INTENT_BADGE[r.search_intent] ?? "badge-info"}`}>{r.search_intent}</span>
                </div>
                {r.serp_features.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {r.serp_features.map((f, j) => (
                      <span key={j} className="bg-white/5 border border-white/10 rounded px-1.5 py-0.5 text-[10px] text-slate-400">{f}</span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Detail Panel */}
          <div className="col-span-7">
            {!selected ? (
              <div className="glass p-10 text-center">
                <p className="text-slate-400">Select a keyword to view SERP intelligence</p>
              </div>
            ) : (
              <div className="glass p-6 space-y-5">
                <div className="border-b border-white/10 pb-4">
                  <h2 className="text-lg font-bold text-white">{selected.keyword_text}</h2>
                  <div className="flex flex-wrap gap-2 mt-2">
                    <span className={`badge ${INTENT_BADGE[selected.search_intent] ?? "badge-info"}`}>{selected.search_intent}</span>
                    <span className="badge badge-commercial">{selected.country}</span>
                    {selected.saved && <span className="badge badge-transactional">✓ Saved</span>}
                  </div>
                </div>

                {/* Metrics */}
                <div className="grid grid-cols-3 gap-3">
                  <div className="bg-white/5 rounded-xl p-3 text-center">
                    <p className="text-2xl font-bold text-indigo-400">{selected.monthly_volume.toLocaleString()}</p>
                    <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Est. Volume</p>
                  </div>
                  <div className="bg-white/5 rounded-xl p-3 text-center">
                    <p className="text-2xl font-bold text-purple-400">{selected.keyword_difficulty}</p>
                    <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Difficulty</p>
                  </div>
                  <div className="bg-white/5 rounded-xl p-3 text-center">
                    <p className="text-2xl font-bold text-amber-400">{selected.opportunity_score}</p>
                    <p className="text-[10px] text-slate-500 uppercase tracking-wider mt-1">Opp Score</p>
                  </div>
                </div>

                {/* PAA Questions */}
                {selected.paa_questions.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-2">People Also Ask</p>
                    <ul className="space-y-1.5">
                      {selected.paa_questions.map((q, i) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-indigo-400 mt-0.5 text-xs">❓</span>
                          <span className="text-sm text-slate-300">{q}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Autocomplete Suggestions */}
                {selected.suggestions.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-2">Autocomplete Suggestions</p>
                    <div className="flex flex-wrap gap-1.5">
                      {selected.suggestions.map((s, i) => (
                        <span key={i} className="bg-indigo-500/10 border border-indigo-500/20 rounded-lg px-2.5 py-1 text-xs text-indigo-300">{s}</span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Related Searches */}
                {selected.related_searches.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-2">Related Searches</p>
                    <div className="flex flex-wrap gap-1.5">
                      {selected.related_searches.map((r, i) => (
                        <span key={i} className="bg-white/5 border border-white/10 rounded-lg px-2.5 py-1 text-xs text-slate-300">{r}</span>
                      ))}
                    </div>
                  </div>
                )}

                {/* SERP Features */}
                {selected.serp_features.length > 0 && (
                  <div>
                    <p className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-2">SERP Features</p>
                    <div className="flex flex-wrap gap-2">
                      {selected.serp_features.map((f, i) => (
                        <span key={i} className="bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-1.5 text-xs text-emerald-300 font-medium">{f}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
