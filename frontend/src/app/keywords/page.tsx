"use client";
import { useEffect, useRef, useState } from "react";
import { api, Keyword } from "@/lib/api";

const INTENT_BADGE: Record<string, string> = {
  Informational:  "badge-info",
  Commercial:     "badge-commercial",
  Transactional:  "badge-transactional",
  Navigational:   "badge-navigational",
};

export default function KeywordsPage() {
  const [keywords, setKeywords] = useState<Keyword[]>([]);
  const [loading, setLoading]   = useState(true);
  const [busy, setBusy]         = useState(false);
  const [msg, setMsg]           = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  // Form state
  const [form, setForm] = useState({
    keyword_text: "", country: "USA",
    monthly_volume: "", keyword_difficulty: "", cpc: "",
  });

  const load = () => api.keywords.list().then(setKeywords).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const flash = (m: string) => { setMsg(m); setTimeout(() => setMsg(""), 3000); };

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!form.keyword_text.trim()) return;
    setBusy(true);
    try {
      await api.keywords.add({
        keyword_text: form.keyword_text,
        country: form.country,
        monthly_volume: Number(form.monthly_volume) || 0,
        keyword_difficulty: Number(form.keyword_difficulty) || 0,
        cpc: Number(form.cpc) || 0,
      });
      setForm({ keyword_text: "", country: "USA", monthly_volume: "", keyword_difficulty: "", cpc: "" });
      flash("✅ Keyword added");
      load();
    } catch (e) {
      const error = e as Error;
      flash(`❌ ${error.message}`);
    }
    finally { setBusy(false); }
  };

  const handleCsv = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    const fd = new FormData();
    fd.append("file", file);
    try {
      const res = await api.keywords.uploadCsv(fd);
      flash(`✅ Imported ${res.length ?? 0} keywords`);
      load();
    } catch { flash("❌ CSV upload failed"); }
    finally { setBusy(false); e.target.value = ""; }
  };

  const handleDelete = async (id: number) => {
    await api.keywords.del(id);
    setKeywords(k => k.filter(x => x.id !== id));
  };

  const handleClear = async () => {
    if (!confirm("Delete ALL keywords, clusters, and briefs?")) return;
    await api.keywords.clear();
    setKeywords([]);
    flash("🗑️ All data cleared");
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Keywords</h1>
          <p className="text-slate-500 text-sm mt-1">{keywords.length} keywords loaded</p>
        </div>
        <div className="flex gap-2">
          <button onClick={() => fileRef.current?.click()} className="btn-ghost" disabled={busy}>📎 Upload CSV</button>
          <input ref={fileRef} type="file" accept=".csv" className="hidden" onChange={handleCsv} />
          {keywords.length > 0 && (
            <button onClick={handleClear} className="btn-ghost text-red-400 border-red-500/20">🗑️ Clear All</button>
          )}
        </div>
      </div>

      {msg && <div className="glass px-4 py-3 text-sm text-slate-200">{msg}</div>}

      {/* Add Form */}
      <div className="glass p-6">
        <h2 className="font-semibold text-white mb-4">Add Keyword Manually</h2>
        <form onSubmit={handleAdd} className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          <input
            className="col-span-2 bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500"
            placeholder="keyword text *" value={form.keyword_text}
            onChange={e => setForm(f => ({ ...f, keyword_text: e.target.value }))} />
          <select
            className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
            value={form.country} onChange={e => setForm(f => ({ ...f, country: e.target.value }))}>
            <option value="USA">🇺🇸 USA</option>
            <option value="UK">🇬🇧 UK</option>
            <option value="Global">🌐 Global</option>
          </select>
          <input type="number" placeholder="Volume"
            className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500"
            value={form.monthly_volume} onChange={e => setForm(f => ({ ...f, monthly_volume: e.target.value }))} />
          <input type="number" placeholder="KD (0-100)"
            className="bg-white/5 border border-white/10 rounded-lg px-3 py-2 text-sm text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500"
            value={form.keyword_difficulty} onChange={e => setForm(f => ({ ...f, keyword_difficulty: e.target.value }))} />
          <button type="submit" className="btn-primary" disabled={busy}>
            {busy ? "Adding…" : "+ Add"}
          </button>
        </form>
        <p className="text-xs text-slate-600 mt-3">CSV format: keyword_text, country, monthly_volume, keyword_difficulty, cpc</p>
      </div>

      {/* Table */}
      <div className="glass p-6">
        {loading ? (
          <div className="flex justify-center py-8">
            <div className="w-6 h-6 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
          </div>
        ) : keywords.length === 0 ? (
          <p className="text-slate-500 text-sm text-center py-8">No keywords yet. Add some above or upload a CSV.</p>
        ) : (
          <div className="overflow-x-auto">
            <table>
              <thead>
                <tr>
                  <th>Keyword</th><th>Country</th><th>Volume</th><th>KD</th>
                  <th>CPC</th><th>Intent</th><th>Opp Score</th><th></th>
                </tr>
              </thead>
              <tbody>
                {keywords.map(kw => (
                  <tr key={kw.id}>
                    <td className="font-medium text-white max-w-xs truncate">{kw.keyword_text}</td>
                    <td><span className="badge badge-info">{kw.country}</span></td>
                    <td>{kw.monthly_volume.toLocaleString()}</td>
                    <td>
                      <div className="flex items-center gap-1.5">
                        <div className="w-16 h-1 rounded-full bg-white/10">
                          <div className="h-full rounded-full bg-purple-500"
                               style={{ width: `${kw.keyword_difficulty}%` }} />
                        </div>
                        <span className="text-xs text-slate-400">{kw.keyword_difficulty}</span>
                      </div>
                    </td>
                    <td>${kw.cpc.toFixed(2)}</td>
                    <td><span className={`badge ${INTENT_BADGE[kw.search_intent] ?? "badge-info"}`}>{kw.search_intent}</span></td>
                    <td className="text-amber-400 font-medium">{kw.opportunity_score}</td>
                    <td>
                      <button onClick={() => handleDelete(kw.id)}
                        className="text-slate-600 hover:text-red-400 text-xs transition-colors">✕</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
