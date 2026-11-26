"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";

interface Metrics {
  schools_listed: number;
  reports_received: number;
  reports_independently_verified: number;
  official_representations_submitted: number;
  authority_responses_received: number;
  issues_independently_resolved: number;
  active_volunteers: number;
  total_public_donations_received: number;
}

interface RecentActivity {
  id: string;
  event_type: string;
  title: string;
  summary: string;
  occurred_at: string;
  tracking_number: string | null;
}

interface CategoryBreakdown {
  category_id: string;
  code: string;
  title_en: string;
  title_hi: string;
  total_reports: number;
}

export default function AccountabilityPage() {
  const [metrics, setMetrics] = useState<Metrics | null>(null);
  const [activities, setActivities] = useState<RecentActivity[]>([]);
  const [categories, setCategories] = useState<CategoryBreakdown[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [m, a, c] = await Promise.all([
        apiFetch<Metrics>("/analytics/metrics"),
        apiFetch<RecentActivity[]>("/analytics/recent-activity"),
        apiFetch<CategoryBreakdown[]>("/analytics/categories-breakdown"),
      ]);
      setMetrics(m);
      setActivities(a);
      setCategories(c);
    } catch (err) {
      console.error("Failed to load accountability metrics:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8 text-center max-w-2xl mx-auto">
        <div className="inline-block px-3 py-1 bg-navy-50 text-navy-800 rounded-full text-xs font-semibold mb-2">
          Public Intelligence & Accountability Dashboard
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Real-Time Accountability Statistics</h1>
        <p className="text-slate-600 text-sm mt-1">
          Every number shown is computed directly from live relational database records. We never invent or inflate civic statistics.
        </p>
      </div>

      {loading && (
        <div className="py-16 text-center text-slate-500 text-sm">
          Compiling live database records...
        </div>
      )}

      {metrics && (
        <div className="space-y-8">
          {/* Metrics Grid */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">Schools Listed</span>
              <span className="text-2xl font-extrabold text-navy-900">{metrics.schools_listed}</span>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">Reports Received</span>
              <span className="text-2xl font-extrabold text-navy-900">{metrics.reports_received}</span>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">Verified Reports</span>
              <span className="text-2xl font-extrabold text-blue-700">{metrics.reports_independently_verified}</span>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">Representations</span>
              <span className="text-2xl font-extrabold text-indigo-700">{metrics.official_representations_submitted}</span>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center">
              <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block mb-1">Dept Responses</span>
              <span className="text-2xl font-extrabold text-amber-700">{metrics.authority_responses_received}</span>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm text-center bg-emerald-50/40 border-emerald-200">
              <span className="text-[11px] font-semibold text-emerald-800 uppercase tracking-wider block mb-1">Verified Resolved</span>
              <span className="text-2xl font-extrabold text-emerald-700">{metrics.issues_independently_resolved}</span>
            </div>
          </div>

          {/* Two-Column: Category Breakdown & Recent Verified Events */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Category Distribution */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-4">Issues by Facility Domain</h3>
              <div className="space-y-3">
                {categories.map((c) => (
                  <div key={c.category_id} className="flex items-center justify-between text-xs">
                    <div>
                      <span className="font-semibold text-slate-800">{c.title_en}</span>
                      <span className="text-slate-400 text-[10px] ml-2">({c.title_hi})</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <div className="w-24 bg-slate-100 rounded-full h-2 overflow-hidden">
                        <div
                          className="bg-navy-800 h-2 rounded-full"
                          style={{
                            width: `${metrics.reports_received > 0 ? (c.total_reports / metrics.reports_received) * 100 : 0}%`,
                          }}
                        />
                      </div>
                      <span className="font-bold text-slate-700 w-6 text-right">{c.total_reports}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Recent Public Activity */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-4">Recent Verified Activity</h3>
              {activities.length === 0 ? (
                <p className="text-xs text-slate-500 py-8 text-center">No public activities recorded yet.</p>
              ) : (
                <div className="space-y-3">
                  {activities.map((a) => (
                    <div key={a.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs">
                      <div className="flex items-center justify-between mb-1">
                        <span className="font-bold text-slate-800">{a.title}</span>
                        <span className="text-slate-400 font-mono text-[10px]">
                          {new Date(a.occurred_at).toLocaleDateString("en-IN", { month: "short", day: "numeric" })}
                        </span>
                      </div>
                      <p className="text-slate-600 leading-normal">{a.summary}</p>
                      {a.tracking_number && (
                        <div className="mt-2 pt-2 border-t border-slate-200/60 flex justify-between items-center">
                          <span className="font-mono text-[10px] text-slate-500">Ref: {a.tracking_number}</span>
                          <Link
                            href={`/track-issue?tracking_number=${a.tracking_number}`}
                            className="text-[11px] font-semibold text-navy-800 hover:underline"
                          >
                            Inspect Timeline &rarr;
                          </Link>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
