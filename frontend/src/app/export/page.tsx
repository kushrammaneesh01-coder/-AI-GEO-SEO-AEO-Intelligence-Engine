"use client";
import { api } from "@/lib/api";

export default function ExportPage() {
  const download = (url: string, name: string) => {
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    a.click();
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Export Data</h1>
        <p className="text-slate-500 text-sm mt-1">Download your SEO data in JSON or CSV format</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* JSON Export */}
        <div className="glass p-6 space-y-4">
          <div className="w-12 h-12 rounded-2xl flex items-center justify-center text-2xl"
               style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
            📦
          </div>
          <div>
            <h2 className="font-bold text-white text-lg">Full JSON Export</h2>
            <p className="text-slate-500 text-sm mt-1">
              Exports all keywords, clusters, and content briefs in a single structured JSON file.
              Ideal for importing into other tools or pipelines.
            </p>
          </div>
          <div className="bg-white/5 rounded-lg p-3 text-xs text-slate-400 font-mono">
            {`{ "keywords": [...], "clusters": [...], "briefs": [...] }`}
          </div>
          <button
            onClick={() => download(api.export.json(), "seo_export.json")}
            className="btn-primary w-full text-center">
            ⬇ Download JSON
          </button>
        </div>

        {/* CSV Export */}
        <div className="glass p-6 space-y-4">
          <div className="w-12 h-12 rounded-2xl flex items-center justify-center text-2xl"
               style={{ background: "linear-gradient(135deg,#10b981,#059669)" }}>
            📊
          </div>
          <div>
            <h2 className="font-bold text-white text-lg">Keywords CSV</h2>
            <p className="text-slate-500 text-sm mt-1">
              Exports the full keyword list with cluster assignments, volume, difficulty,
              intent, and opportunity scores as a spreadsheet-ready CSV.
            </p>
          </div>
          <div className="bg-white/5 rounded-lg p-3 text-xs text-slate-400 font-mono">
            keyword_text, country, volume, KD, intent, cluster_name, opp_score
          </div>
          <button
            onClick={() => download(api.export.csv(), "seo_keywords.csv")}
            className="btn-primary w-full text-center"
            style={{ background: "linear-gradient(135deg,#10b981,#059669)" }}>
            ⬇ Download CSV
          </button>
        </div>
      </div>

      {/* Info Banner */}
      <div className="glass p-5 flex items-start gap-4">
        <span className="text-2xl">💡</span>
        <div>
          <p className="font-semibold text-white text-sm">Export Tips</p>
          <ul className="text-slate-500 text-xs mt-1 space-y-1 list-disc list-inside">
            <li>Run <strong className="text-slate-300">clustering</strong> before exporting to include cluster assignments.</li>
            <li>Run <strong className="text-slate-300">Generate All Briefs</strong> to include briefs in the JSON export.</li>
            <li>CSV is optimized for Google Sheets / Excel import.</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
