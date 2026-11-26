"use client";

import { useState, useEffect } from "react";
import { useSearchParams } from "next/navigation";
import { apiFetch } from "@/lib/api";

interface StatusHistoryItem {
  id: string;
  previous_status: string | null;
  new_status: string;
  changed_at: string;
  reason: string | null;
}

interface IssueDetail {
  id: string;
  tracking_number: string;
  school_id: string;
  school_name: string;
  district_name: string;
  block_name: string;
  category_title_en: string;
  category_title_hi: string;
  title: string;
  public_description: string;
  status: string;
  incident_date: string | null;
  published_at: string | null;
  created_at: string;
  location_within_school: string | null;
  is_ongoing: boolean;
  status_history: StatusHistoryItem[];
  evidence_items: any[];
}

export default function TrackIssuePage() {
  const searchParams = useSearchParams();
  const initialTrackingNo = searchParams.get("tracking_number") || "";

  const [trackingNumber, setTrackingNumber] = useState(initialTrackingNo);
  const [issue, setIssue] = useState<IssueDetail | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialTrackingNo) {
      handleLookup(initialTrackingNo);
    }
  }, [initialTrackingNo]);

  const handleLookup = async (code: string) => {
    const clean = code.trim();
    if (!clean) return;

    try {
      setLoading(true);
      setError(null);
      const data = await apiFetch<IssueDetail>(`/reports/${encodeURIComponent(clean)}`);
      setIssue(data);
    } catch (err: any) {
      setError(err.message || "No report found with this tracking ID.");
      setIssue(null);
    } finally {
      setLoading(false);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "RECEIVED":
        return <span className="px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 text-xs font-semibold">1. Received</span>;
      case "VERIFIED":
        return <span className="px-2.5 py-1 rounded-full bg-blue-100 text-blue-800 text-xs font-semibold">2. Independently Verified</span>;
      case "SENT_TO_AUTHORITY":
        return <span className="px-2.5 py-1 rounded-full bg-indigo-100 text-indigo-800 text-xs font-semibold">3. Dispatched to Authority</span>;
      case "ACKNOWLEDGED_BY_AUTHORITY":
      case "AWAITING_AUTHORITY_RESPONSE":
        return <span className="px-2.5 py-1 rounded-full bg-amber-100 text-amber-800 text-xs font-semibold">4. Awaiting Official Action</span>;
      case "RESOLUTION_UNDER_INDEPENDENT_VERIFICATION":
        return <span className="px-2.5 py-1 rounded-full bg-amber-100 text-amber-800 text-xs font-semibold">5. Ground Check in Progress</span>;
      case "RESOLVED_AND_INDEPENDENTLY_VERIFIED":
        return <span className="px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800 text-xs font-semibold">✓ Resolved & Ground Verified</span>;
      case "UNRESOLVED_ESCALATED":
        return <span className="px-2.5 py-1 rounded-full bg-red-100 text-red-800 text-xs font-semibold">⚠ Unresolved (Escalated)</span>;
      default:
        return <span className="px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 text-xs font-semibold">{status}</span>;
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6 text-center">
        <div className="inline-block px-3 py-1 bg-navy-50 text-navy-800 rounded-full text-xs font-semibold mb-2">
          Public Intelligence & Accountability Record
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Track a Reported Issue</h1>
        <p className="text-slate-600 text-sm mt-1 max-w-xl mx-auto">
          Enter your Shiksha Nigrani tracking number to inspect verification status, formal representations, grievance numbers, and independent ground inspection logs.
        </p>
      </div>

      {/* Search Input */}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleLookup(trackingNumber);
        }}
        className="flex gap-2 max-w-lg mx-auto mb-8"
      >
        <input
          type="text"
          value={trackingNumber}
          onChange={(e) => setTrackingNumber(e.target.value)}
          placeholder="e.g. SN-PAT-2026-0001"
          className="flex-1 px-4 py-2.5 text-sm font-mono rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600 bg-white"
        />
        <button
          type="submit"
          className="px-6 py-2.5 bg-navy-900 hover:bg-navy-800 text-white rounded-lg text-sm font-semibold transition"
        >
          Inspect
        </button>
      </form>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm max-w-lg mx-auto mb-6 text-center">
          {error}
        </div>
      )}

      {loading && (
        <div className="py-16 text-center text-slate-500 text-sm">
          Retrieving live accountability records...
        </div>
      )}

      {issue && (
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          {/* Card Top Banner */}
          <div className="bg-slate-50 p-6 border-b border-slate-200 flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs font-mono text-slate-500 uppercase tracking-wider mb-1 font-semibold">
                Tracking Number: {issue.tracking_number}
              </div>
              <h2 className="text-xl font-bold text-slate-900">{issue.title}</h2>
              <p className="text-xs text-slate-600 mt-1">
                {issue.school_name} &bull; {issue.block_name ? `${issue.block_name}, ` : ""}{issue.district_name}
              </p>
            </div>
            <div>{getStatusBadge(issue.status)}</div>
          </div>

          {/* Issue Details Grid */}
          <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-4 border-b border-slate-100 text-xs">
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="text-slate-400 block mb-1">Category</span>
              <span className="font-semibold text-slate-800">{issue.category_title_en}</span>
              <span className="text-slate-500 block text-[10px]">{issue.category_title_hi}</span>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="text-slate-400 block mb-1">Location on Campus</span>
              <span className="font-semibold text-slate-800">{issue.location_within_school || "Campus premises"}</span>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="text-slate-400 block mb-1">Reported On</span>
              <span className="font-semibold text-slate-800">
                {new Date(issue.created_at).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" })}
              </span>
            </div>
          </div>

          {/* Public Description */}
          <div className="p-6 border-b border-slate-100">
            <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Factual Condition Description</h4>
            <p className="text-sm text-slate-800 leading-relaxed bg-slate-50/50 p-4 rounded-lg border border-slate-100">
              {issue.public_description}
            </p>
          </div>

          {/* Timeline of Accountability Events */}
          <div className="p-6">
            <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4">Accountability Milestones</h4>
            <div className="space-y-4 relative before:absolute before:inset-0 before:left-3.5 before:w-0.5 before:bg-slate-200">
              {issue.status_history.map((h, i) => (
                <div key={h.id || i} className="relative flex items-start gap-4 pl-8">
                  <div className="absolute left-2 top-1.5 w-3 h-3 rounded-full bg-navy-900 ring-4 ring-white" />
                  <div className="flex-1 bg-slate-50 p-3.5 rounded-lg border border-slate-100 text-xs">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-bold text-slate-900">{h.new_status.replace(/_/g, " ")}</span>
                      <span className="text-slate-400 font-mono text-[11px]">
                        {new Date(h.changed_at).toLocaleString("en-IN", { dateStyle: "short", timeStyle: "short" })}
                      </span>
                    </div>
                    {h.reason && <p className="text-slate-600 mt-1 leading-normal">{h.reason}</p>}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Privacy Guarantee Footer */}
          <div className="bg-slate-50 p-4 border-t border-slate-200 text-center text-[11px] text-slate-500">
            🛡️ <strong>Citizen Privacy Assurance:</strong> Reporting citizen personal identity is strictly shielded under the Digital Personal Data Protection Act 2023. No citizen phone number or name is visible on public records.
          </div>
        </div>
      )}
    </div>
  );
}
