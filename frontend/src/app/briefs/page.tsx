"use client";
import { useEffect, useState } from "react";
import { api, ContentBrief, Cluster } from "@/lib/api";

export default function BriefsPage() {
  const [briefs,   setBriefs]   = useState<ContentBrief[]>([]);
  const [clusters, setClusters] = useState<Cluster[]>([]);
  const [selected, setSelected] = useState<ContentBrief | null>(null);
  const [loading,  setLoading]  = useState(true);
  const [busy,     setBusy]     = useState(false);
  const [useAI,    setUseAI]    = useState(true);
  const [msg,      setMsg]      = useState("");

  const flash = (m: string) => { setMsg(m); setTimeout(() => setMsg(""), 4000); };

  const load = async () => {
    const [b, c] = await Promise.all([api.briefs.list(), api.clusters.list()]);
    setBriefs(b); setClusters(c); setLoading(false);
  };
  useEffect(() => { load(); }, []);

  const handleGenerateAll = async () => {
    setBusy(true);
    try {
      const res = await api.briefs.generateAll(useAI);
      setBriefs(res);
      flash(`✅ Generated ${res.length} briefs`);
    } catch (e) {
      const error = e as Error;
      flash(`❌ ${error.message}`);
    }
    finally { setBusy(false); }
  };

  const handleGenerateOne = async (clusterId: number) => {
    setBusy(true);
    try {
      const b = await api.briefs.generate(clusterId, useAI);
      setBriefs(prev => {
        const filtered = prev.filter(x => x.cluster_id !== clusterId);
        return [b, ...filtered];
      });
      setSelected(b);
      flash("✅ Brief generated");
    } catch (e) {
      const error = e as Error;
      flash(`❌ ${error.message}`);
    }
    finally { setBusy(false); }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Content Briefs</h1>
          <p className="text-slate-500 text-sm mt-1">{briefs.length} briefs generated</p>
        </div>
        <div className="flex items-center gap-3">
          {/* AI Toggle */}
          <label className="flex items-center gap-2 cursor-pointer">
            <span className="text-xs text-slate-400">{useAI ? "🤖 Gemini AI" : "📄 Template"}</span>
            <div className={`relative w-10 h-5 rounded-full transition-colors ${
              useAI ? "bg-indigo-500" : "bg-white/10"
            }`} onClick={() => setUseAI(!useAI)}>
              <div className={`absolute top-0.5 w-4 h-4 rounded-full bg-white transition-transform ${
                useAI ? "translate-x-5" : "translate-x-0.5"
              }`} />
            </div>
          </label>
          <button onClick={handleGenerateAll} className="btn-primary" disabled={busy || clusters.length === 0}>
            {busy ? (
              <span className="flex items-center gap-2">
                <span className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                {useAI ? "AI Generating…" : "Generating…"}
              </span>
            ) : useAI ? "🤖 AI Generate All" : "📝 Generate All Briefs"}
          </button>
        </div>
      </div>

      {msg && <div className="glass px-4 py-3 text-sm text-slate-200">{msg}</div>}

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="grid grid-cols-12 gap-6">
          {/* Brief List */}
          <div className="col-span-4 space-y-3">
            {clusters.length === 0 && briefs.length === 0 && (
              <div className="glass p-6 text-center">
                <p className="text-2xl mb-2">📝</p>
                <p className="text-slate-400 text-sm">Run clustering first, then generate briefs.</p>
              </div>
            )}
            {clusters.map(c => {
              const brief = briefs.find(b => b.cluster_id === c.id);
              return (
                <div key={c.id}
                  className={`glass p-4 cursor-pointer transition-all hover:border-indigo-500/40
                    ${selected?.cluster_id === c.id ? "border-indigo-500/60" : ""}`}
                  onClick={() => brief && setSelected(brief)}>
                  <div className="flex items-center justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <p className="text-xs text-slate-500">#{c.priority_rank} · {c.topic_theme}</p>
                      <p className="font-medium text-white text-sm truncate mt-0.5">{c.name}</p>
                      <p className="text-xs text-indigo-300 truncate">{c.pillar_keyword}</p>
                    </div>
                    <div className="shrink-0">
                      {brief ? (
                        <span className="badge badge-transactional">✓ Ready</span>
                      ) : (
                        <button onClick={e => { e.stopPropagation(); handleGenerateOne(c.id); }}
                          className="btn-ghost text-xs py-1 px-3" disabled={busy}>
                          Generate
                        </button>
                      )}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Brief Detail */}
          <div className="col-span-8">
            {!selected ? (
              <div className="glass p-10 flex flex-col items-center justify-center h-full min-h-64 text-center">
                <p className="text-4xl mb-3">📋</p>
                <p className="text-slate-400">Select a brief from the list to preview</p>
              </div>
            ) : (
              <div className="glass p-6 space-y-5 font-mono text-xs leading-relaxed text-slate-300
                              overflow-y-auto max-h-[75vh]">
                <div className="border-b border-white/10 pb-4">
                  <h2 className="font-bold text-white text-base font-sans">{selected.page_title}</h2>
                  <div className="flex flex-wrap gap-2 mt-2">
                    <span className="badge badge-info">{selected.search_intent}</span>
                    <span className="badge badge-commercial">{selected.target_country}</span>
                    <span className="badge badge-transactional">{selected.word_count_target} words</span>
                  </div>
                </div>

                <Section label="META TITLE">{selected.meta_title}</Section>
                <Section label="META DESCRIPTION">{selected.meta_description}</Section>
                <Section label="H1">{selected.h1}</Section>

                <div>
                  <Label>H2 STRUCTURE</Label>
                  <ol className="list-decimal list-inside space-y-1 mt-1">
                    {selected.h2_structure.map((h, i) => <li key={i} className="text-slate-300">{h}</li>)}
                  </ol>
                </div>

                <div>
                  <Label>FAQ IDEAS</Label>
                  <ul className="list-disc list-inside space-y-1 mt-1">
                    {selected.faq_ideas.map((f, i) => <li key={i} className="text-slate-300">{f}</li>)}
                  </ul>
                </div>

                <div>
                  <Label>SECONDARY KEYWORDS</Label>
                  <div className="flex flex-wrap gap-1.5 mt-1">
                    {selected.secondary_keywords.map((k, i) => (
                      <span key={i} className="bg-white/5 border border-white/10 rounded px-2 py-0.5 text-xs text-slate-300">{k}</span>
                    ))}
                  </div>
                </div>

                <div>
                  <Label>SEMANTIC TERMS</Label>
                  <div className="flex flex-wrap gap-1.5 mt-1">
                    {selected.semantic_terms.map((t, i) => (
                      <span key={i} className="bg-indigo-500/10 border border-indigo-500/20 rounded px-2 py-0.5 text-xs text-indigo-300">{t}</span>
                    ))}
                  </div>
                </div>

                <div>
                  <Label>INTERNAL LINKS</Label>
                  <ul className="space-y-0.5 mt-1">
                    {selected.internal_links.map((l, i) => <li key={i} className="text-slate-400">{l}</li>)}
                  </ul>
                </div>

                <div className="grid grid-cols-2 gap-3 pt-2 border-t border-white/10">
                  <Section label="SCHEMA">{selected.schema_type}</Section>
                  <Section label="CTA">{selected.cta}</Section>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function Label({ children }: { children: React.ReactNode }) {
  return <p className="text-[10px] font-bold text-slate-500 uppercase tracking-widest mb-1">{children}</p>;
}

function Section({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <Label>{label}</Label>
      <p className="text-slate-200">{children}</p>
    </div>
  );
}
