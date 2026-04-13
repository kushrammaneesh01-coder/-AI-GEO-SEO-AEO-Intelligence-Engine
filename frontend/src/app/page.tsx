"use client";
import { useEffect, useState } from "react";
import { api, Stats, Cluster } from "@/lib/api";

function StatCard({ label, value, sub, color }: { label: string; value: string | number; sub?: string; color: string }) {
  return (
    <div className="glass p-5 flex flex-col gap-2">
      <p className="text-xs font-semibold text-slate-500 uppercase tracking-widest">{label}</p>
      <p className={`text-3xl font-bold ${color}`}>{value}</p>
      {sub && <p className="text-xs text-slate-500">{sub}</p>}
    </div>
  );
}

export default function Dashboard() {
  const [stats, setStats]     = useState<Stats | null>(null);
  const [clusters, setClusters] = useState<Cluster[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState("");

  useEffect(() => {
    Promise.all([api.stats(), api.clusters.list()])
      .then(([s, c]) => { setStats(s); setClusters(c.slice(0, 5)); })
      .catch(() => setError("Backend offline — start the FastAPI server."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
    </div>
  );

  if (error) return (
    <div className="glass p-6 text-center">
      <p className="text-2xl mb-2">⚠️</p>
      <p className="text-red-400 font-medium">{error}</p>
      <p className="text-slate-500 text-sm mt-1">Run: <code className="text-indigo-400">uvicorn app.main:app --reload</code></p>
    </div>
  );

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-slate-500 text-sm mt-1">AI-powered SEO intelligence — GEO · SEO · AEO</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 xl:grid-cols-4 gap-4">
        <StatCard label="Total Keywords"    value={stats?.total_keywords ?? 0}   color="text-indigo-400" />
        <StatCard label="Clusters"          value={stats?.total_clusters ?? 0}   color="text-purple-400" />
        <StatCard label="Content Briefs"    value={stats?.total_briefs ?? 0}     color="text-emerald-400" />
        <StatCard
          label="Avg Opportunity"
          value={`${stats?.avg_opportunity_score ?? 0}`}
          sub={`Top intent: ${stats?.top_intent ?? "—"}`}
          color="text-amber-400"
        />
      </div>

      {/* Top Clusters */}
      <div className="glass p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-white">Top Priority Clusters</h2>
          <a href="/clusters" className="text-xs text-indigo-400 hover:underline">View all →</a>
        </div>
        {clusters.length === 0 ? (
          <p className="text-slate-500 text-sm">No clusters yet — <a href="/keywords" className="text-indigo-400 hover:underline">add keywords</a> and run clustering.</p>
        ) : (
          <div className="overflow-x-auto">
            <table>
              <thead>
                <tr>
                  <th>Rank</th><th>Cluster Name</th><th>Pillar Keyword</th>
                  <th>Keywords</th><th>Volume</th><th>Opp Score</th>
                </tr>
              </thead>
              <tbody>
                {clusters.map((c) => (
                  <tr key={c.id}>
                    <td><span className="badge badge-info">#{c.priority_rank}</span></td>
                    <td className="font-medium text-white">{c.name}</td>
                    <td className="text-indigo-300">{c.pillar_keyword}</td>
                    <td>{c.keyword_count}</td>
                    <td>{c.total_volume.toLocaleString()}</td>
                    <td>
                      <div className="flex items-center gap-2">
                        <div className="flex-1 h-1.5 rounded-full bg-white/10 max-w-20">
                          <div className="h-full rounded-full bg-indigo-500"
                               style={{ width: `${Math.min(c.opportunity_score, 100)}%` }} />
                        </div>
                        <span className="text-xs text-slate-400">{c.opportunity_score}</span>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="glass p-6">
        <h2 className="font-semibold text-white mb-4">Quick Actions</h2>
        <div className="flex flex-wrap gap-3">
          <a href="/keywords" className="btn-primary">+ Add Keywords</a>
          <a href="/clusters" className="btn-ghost">🗂️ Run Clustering</a>
          <a href="/briefs"   className="btn-ghost">📝 Generate Briefs</a>
          <a href="/export"   className="btn-ghost">📤 Export Data</a>
        </div>
      </div>
    </div>
  );
}
