"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/",          icon: "⚡", label: "Dashboard"  },
  { href: "/research",  icon: "🔍", label: "Research"   },
  { href: "/keywords",  icon: "🔑", label: "Keywords"   },
  { href: "/clusters",  icon: "🗂️", label: "Clusters"   },
  { href: "/briefs",    icon: "📝", label: "Briefs"     },
  { href: "/export",    icon: "📤", label: "Export"     },
];

export default function Sidebar() {
  const path = usePathname();
  return (
    <aside className="fixed left-0 top-0 h-full w-64 glass border-r border-white/10 flex flex-col z-50"
           style={{ borderRadius: 0, background: "rgba(10,10,20,0.85)", backdropFilter: "blur(20px)" }}>
      {/* Logo */}
      <div className="px-6 py-6 border-b border-white/10">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl flex items-center justify-center text-xl"
               style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
            🚀
          </div>
          <div>
            <p className="font-bold text-white text-sm leading-tight">AI SEO Platform</p>
            <p className="text-[10px] text-indigo-400 font-medium tracking-widest uppercase">GEO · SEO · AEO</p>
          </div>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {NAV.map(({ href, icon, label }) => {
          const active = path === href;
          return (
            <Link key={href} href={href}
              className={`flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-all duration-150
                ${active
                  ? "bg-indigo-500/20 text-indigo-300 border border-indigo-500/30"
                  : "text-slate-400 hover:text-white hover:bg-white/5"}`}>
              <span className="text-base">{icon}</span>
              {label}
              {active && <span className="ml-auto w-1.5 h-1.5 rounded-full bg-indigo-400" />}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="px-6 py-4 border-t border-white/10">
        <p className="text-xs text-slate-600">v2.0 · Gemini AI + SERP</p>
      </div>
    </aside>
  );
}
