import Link from "next/link";

export default function HomePage() {
  return (
    <div>
      <section className="bg-navy-900 text-white py-16 px-4 text-center">
        <div className="max-w-4xl mx-auto space-y-4">
          <div className="inline-block px-3 py-1 bg-white/10 rounded-full text-xs font-semibold text-emerald-400">
            Patna Government Schools Pilot Phase
          </div>
          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight">
            Public Services Deserve <span className="text-emerald-400">Public Accountability.</span>
          </h1>
          <p className="text-base sm:text-lg text-slate-300 max-w-2xl mx-auto">
            Discover public school information, report verified problems, track statutory representations, and see whether real improvements happen.
          </p>
          <div className="flex flex-wrap justify-center gap-3 pt-4">
            <Link href="/schools" className="px-6 py-3 rounded-lg bg-emerald-600 hover:bg-emerald-500 font-semibold text-sm transition">
              Explore Schools
            </Link>
            <Link href="/report-issue" className="px-6 py-3 rounded-lg bg-white text-navy-900 hover:bg-slate-100 font-semibold text-sm transition">
              Report an Issue
            </Link>
            <Link href="/accountability" className="px-6 py-3 rounded-lg bg-navy-800 hover:bg-navy-700 text-slate-200 border border-slate-700 font-semibold text-sm transition">
              Accountability Dashboard
            </Link>
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <h3 className="font-bold text-slate-900 text-lg mb-2">School Intelligence</h3>
            <p className="text-xs text-slate-600">Official UDISE+ infrastructure baseline data for government schools across Patna.</p>
          </div>
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <h3 className="font-bold text-slate-900 text-lg mb-2">Evidence Verification</h3>
            <p className="text-xs text-slate-600">Strict multi-tier review with conflict of interest controls and child safeguarding.</p>
          </div>
          <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
            <h3 className="font-bold text-slate-900 text-lg mb-2">Advance Funding Formula</h3>
            <p className="text-xs text-slate-600">100% transparent operating ledger. We raise only what is needed and automatically close campaigns.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
