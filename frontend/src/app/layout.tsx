import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Shiksha Nigrani (शिक्षा निगरानी) | Public School Accountability Platform",
  description: "Independent, nonpartisan, citizen-led public accountability platform initially focused on government schools in Patna, Bihar.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="bg-slate-50 text-slate-800 flex flex-col min-h-screen">
        {/* Banner */}
        <div className="bg-navy-950 text-slate-300 text-xs py-1.5 px-4 text-center border-b border-navy-800 flex items-center justify-center gap-2">
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
          <span><strong>Shiksha Nigrani (शिक्षा निगरानी)</strong> — Independent Citizen Accountability Pilot, Patna, Bihar.</span>
        </div>

        {/* Navigation */}
        <header className="bg-navy-900 text-white sticky top-0 z-50 shadow-md">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
            <Link href="/" className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-lg bg-white/10 border border-white/20 flex items-center justify-center font-bold text-xl text-white">
                SN
              </div>
              <div>
                <div className="font-extrabold text-lg leading-none">Shiksha Nigrani</div>
                <div className="text-[10px] text-slate-300 uppercase tracking-wider font-medium mt-0.5">शिक्षा निगरानी • Bihar</div>
              </div>
            </Link>

            <nav className="hidden xl:flex items-center space-x-1 text-sm font-medium">
              <Link href="/" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-100">Home</Link>
              <Link href="/schools" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-300 hover:text-white">Schools</Link>
              <Link href="/report-issue" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-300 hover:text-white">Report</Link>
              <Link href="/track-issue" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-300 hover:text-white">Track</Link>
              <Link href="/accountability" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-300 hover:text-white">Accountability</Link>
              <Link href="/verification-desk" className="px-3 py-2 rounded-md hover:bg-navy-800 text-amber-300 hover:text-white">Verify</Link>
              <Link href="/finance" className="px-3 py-2 rounded-md hover:bg-navy-800 text-slate-300 hover:text-white">Funding</Link>
            </nav>
          </div>
        </header>

        <main className="flex-grow">{children}</main>

        {/* Footer */}
        <footer className="bg-navy-950 text-slate-400 text-xs py-8 border-t border-navy-800 text-center">
          &copy; 2026 Shiksha Nigrani. Every Issue. Every Authority. Every Action. Accountable.
        </footer>
      </body>
    </html>
  );
}
