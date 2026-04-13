"use client";
import { useEffect, useState } from "react";
import { api, Cluster } from "@/lib/api";

const INTENT_COLOR: Record<string, string> = {
  Informational: "text-indigo-400",
  Commercial:    "text-amber-400",
  Transactional: "text-emerald-400",
  Navigational:  "text-red-400",
};

export default function ClustersPage() {
  const [clusters, setClusters] = useState<Cluster[]>([]);
  const [loading, setLoading]   = useState(true);
  const [running, setRunning]   = useState(false);
  const [msg, setMsg]           = useState("");

  const load = () => api.clusters.list().then(setClusters).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const flash = (m: string) => { setMsg(m); setTimeout(() => setMsg(""), 4000); };

  const handleGenerate = async () => {
    setRunning(true);
    try {
      const res = await api.clusters.generate();
      setClusters(res);
      flash(`✅ Generated ${res.length} clusters`);
    } catch (e: any) { flash(`❌ ${e.message}`); }
    finally { setRunning(false); }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Keyword Clusters</h1>
          <p className="text-slate-500 text-sm mt-1">TF-IDF semantic grouping · {clusters.length} clusters</p>
        </div>
        <button onClick={handleGenerate} className="btn-primary" disabled={running}>
          {running ? (
            <span className="flex items-center gap-2">
              <span className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              Clustering…
            </span>
          ) : "⚡ Run Clustering"}
        </button>
      </div>

      {msg && <div className="glass px-4 py-3 text-sm text-slate-200">{msg}</div>}

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
        </div>
      ) : clusters.length === 0 ? (
        <div className="glass p-10 text-center">
          <p className="text-4xl mb-3">🗂️</p>
          <p className="text-slate-400 font-medium">No clusters yet</p>
          <p className="text-slate-600 text-sm mt-1">Add keywords first, then click "Run Clustering".</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
          {clusters.map(c => (
            <div key={c.id} className="glass p-5 flex flex-col gap-3 hover:border-indigo-500/30 transition-colors">
              {/* Header */}
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="text-xs text-slate-500 font-medium">#{c.priority_rank} Priority</span>
                  <h3 className="font-semibold text-white text-sm mt-0.5 leading-tight">{c.name}</h3>
                </div>
                <span className={`badge ${
                  c.topic_theme === "Transactional" ? "badge-transactional" :
                  c.topic_theme === "Commercial"    ? "badge-commercial" :
                  c.topic_theme === "Navigational"  ? "badge-navigational" : "badge-info"
                }`}>{c.topic_theme}</span>
              </div>

              {/* Pillar */}
              <div className="bg-white/5 rounded-lg px-3 py-2">
                <p className="text-xs text-slate-500">Pillar Keyword</p>
                <p className="text-indigo-300 text-sm font-medium mt-0.5 truncate">{c.pillar_keyword}</p>
              </div>

              {/* Metrics */}
              <div className="grid grid-cols-3 gap-2 text-center">
                <div className="bg-white/5 rounded-lg p-2">
                  <p className="text-lg font-bold text-white">{c.keyword_count}</p>
                  <p className="text-[10px] text-slate-500">Keywords</p>
                </div>
                <div className="bg-white/5 rounded-lg p-2">
                  <p className="text-lg font-bold text-purple-400">{c.avg_difficulty}</p>
                  <p className="text-[10px] text-slate-500">Avg KD</p>
                </div>
                <div className="bg-white/5 rounded-lg p-2">
                  <p className="text-lg font-bold text-amber-400">{c.opportunity_score}</p>
                  <p className="text-[10px] text-slate-500">Opp Score</p>
                </div>
              </div>

              {/* Volume bar */}
              <div>
                <div className="flex justify-between text-xs text-slate-500 mb-1">
                  <span>Volume</span>
                  <span>{c.total_volume.toLocaleString()}</span>
                </div>
                <div className="h-1.5 rounded-full bg-white/10">
                  <div className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-purple-500"
                       style={{ width: `${Math.min((c.total_volume / 10000) * 100, 100)}%` }} />
                </div>
              </div>

              <a href="/briefs" className="btn-ghost text-center text-xs mt-1">📝 Generate Brief</a>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
