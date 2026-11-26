"use client";

import { useState, useEffect } from "react";
import { apiFetch } from "@/lib/api";

interface VerificationQueueItem {
  id: string;
  tracking_number: string;
  title: string;
  school_name: string;
  category_title_en: string;
  created_at: string;
  public_description: string;
  status: string;
  reporter_id?: string;
}

export default function VerificationDeskPage() {
  const [queue, setQueue] = useState<VerificationQueueItem[]>([]);
  const [selectedIssue, setSelectedIssue] = useState<VerificationQueueItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error"; text: string } | null>(null);

  // Review Form State
  const [outcome, setOutcome] = useState("CONFIRMED");
  const [notes, setNotes] = useState("");
  const [conflictDeclared, setConflictDeclared] = useState(false);
  const [checklist, setChecklist] = useState({
    school_correctly_identified: true,
    evidence_is_relevant: true,
    incident_date_known: true,
    claimed_condition_visible: true,
    corroborating_info_available: true,
    misleading_context_checked: true,
    no_child_identifying_details: true,
    field_verification_required: false,
  });

  useEffect(() => {
    loadPendingIssues();
  }, []);

  const loadPendingIssues = async () => {
    try {
      setLoading(true);
      const data = await apiFetch<VerificationQueueItem[]>("/reports/public?limit=20");
      const pending = data.filter((i) => i.status === "RECEIVED");
      setQueue(pending);
      if (pending.length > 0) setSelectedIssue(pending[0]);
    } catch (err: any) {
      console.error("Failed to load verification queue:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleReviewSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setMessage(null);

    if (!selectedIssue) return;
    if (!conflictDeclared) {
      setMessage({ type: "error", text: "You must solemnly declare absence of conflict of interest." });
      return;
    }
    if (notes.trim().length < 10) {
      setMessage({ type: "error", text: "Review notes must contain at least 10 characters." });
      return;
    }

    try {
      setSubmitting(true);
      const res = await apiFetch<any>(`/verification/${selectedIssue.id}/review`, {
        method: "POST",
        body: JSON.stringify({
          outcome,
          notes: notes.trim(),
          conflict_of_interest_declared: conflictDeclared,
          checklist,
        }),
      });

      setMessage({ type: "success", text: `Issue ${selectedIssue.tracking_number} verified with outcome: ${outcome}` });
      setSelectedIssue(null);
      setNotes("");
      setConflictDeclared(false);
      loadPendingIssues();
    } catch (err: any) {
      setMessage({ type: "error", text: err.message || "Review submission failed." });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <div className="inline-block px-3 py-1 bg-amber-50 text-amber-800 rounded-full text-xs font-semibold mb-2">
          Evidence Reviewer Desk &bull; Nonpartisan Independence Gate
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Evidence Verification Desk</h1>
        <p className="text-slate-600 text-sm mt-1">
          Review raw photographic evidence, enforce child privacy protections, and verify factual veracity before official representations are prepared.
        </p>
      </div>

      {message && (
        <div
          className={`p-4 rounded-lg text-sm mb-6 ${
            message.type === "success" ? "bg-emerald-50 text-emerald-800 border border-emerald-200" : "bg-red-50 text-red-700 border border-red-200"
          }`}
        >
          {message.text}
        </div>
      )}

      {loading && (
        <div className="py-16 text-center text-slate-500 text-sm">
          Loading pending reports queue...
        </div>
      )}

      {!loading && queue.length === 0 && (
        <div className="p-8 text-center bg-slate-50 rounded-xl border border-dashed border-slate-300 text-slate-600 text-sm">
          No reports currently pending initial verification. The queue is up to date!
        </div>
      )}

      {!loading && queue.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Queue List */}
          <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm space-y-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3 px-2">
              Pending Reports ({queue.length})
            </h3>
            {queue.map((item) => (
              <button
                type="button"
                key={item.id}
                onClick={() => {
                  setSelectedIssue(item);
                  setMessage(null);
                }}
                className={`w-full text-left p-3 rounded-lg text-xs transition ${
                  selectedIssue?.id === item.id
                    ? "bg-navy-900 text-white font-medium"
                    : "hover:bg-slate-50 text-slate-700 border border-slate-100"
                }`}
              >
                <div className="font-mono text-[10px] opacity-75">{item.tracking_number}</div>
                <div className="font-semibold line-clamp-1 mt-0.5">{item.title}</div>
                <div className="text-[11px] opacity-80 mt-1">{item.school_name}</div>
              </button>
            ))}
          </div>

          {/* Review Panel */}
          {selectedIssue && (
            <div className="lg:col-span-2 bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-6">
              <div>
                <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                  <span className="font-mono font-semibold text-navy-900">{selectedIssue.tracking_number}</span>
                  <span>{new Date(selectedIssue.created_at).toLocaleDateString()}</span>
                </div>
                <h2 className="text-xl font-bold text-slate-900">{selectedIssue.title}</h2>
                <p className="text-xs text-slate-600 mt-1">{selectedIssue.school_name} &bull; Category: {selectedIssue.category_title_en}</p>
              </div>

              <div className="p-4 bg-slate-50 rounded-lg text-xs text-slate-700 leading-relaxed border border-slate-100">
                <span className="font-semibold text-slate-800 block mb-1">Citizen Statement:</span>
                {selectedIssue.public_description}
              </div>

              {/* Reviewer Independence Rule Warning */}
              <div className="p-3 bg-amber-50 rounded-lg border border-amber-200 text-[11px] text-amber-900 leading-relaxed">
                ⚖️ <strong>Reviewer Independence Gate:</strong> Under the platform charter, no volunteer or reviewer may verify a report they submitted themselves. Violations result in automatic revocation of verification privileges.
              </div>

              {/* Form */}
              <form onSubmit={handleReviewSubmit} className="space-y-4 text-xs">
                {/* 8-Point Verification Checklist */}
                <div>
                  <h4 className="font-bold text-slate-900 mb-2 uppercase tracking-wider text-[11px]">8-Point Quality Checklist</h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 bg-slate-50 p-4 rounded-xl border border-slate-200">
                    {Object.entries({
                      school_correctly_identified: "School verified via UDISE code",
                      evidence_is_relevant: "Evidence directly matches claimed defect",
                      incident_date_known: "Approximate defect duration documented",
                      claimed_condition_visible: "Physical condition clearly visible in photos",
                      corroborating_info_available: "Location within campus is specific",
                      misleading_context_checked: "Checked for old or recycled internet images",
                      no_child_identifying_details: "Zero identifiable children faces/PII present",
                      field_verification_required: "Requires on-site visit by Jan Sahayak volunteer",
                    }).map(([key, label]) => (
                      <label key={key} className="flex items-center gap-2 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={(checklist as any)[key]}
                          onChange={(e) =>
                            setChecklist({ ...checklist, [key]: e.target.checked })
                          }
                          className="w-4 h-4 rounded text-navy-900"
                        />
                        <span className="text-slate-700 font-medium text-[11px]">{label}</span>
                      </label>
                    ))}
                  </div>
                </div>

                {/* Outcome */}
                <div>
                  <label className="block font-semibold text-slate-700 uppercase tracking-wider text-[11px] mb-1">
                    Verification Outcome
                  </label>
                  <select
                    value={outcome}
                    onChange={(e) => setOutcome(e.target.value)}
                    className="w-full px-3 py-2 text-xs rounded-lg border border-slate-300 bg-white focus:outline-none focus:ring-2 focus:ring-navy-600"
                  >
                    <option value="CONFIRMED">CONFIRMED (Ground evidence verified and substantiated)</option>
                    <option value="PARTIALLY_CONFIRMED">PARTIALLY CONFIRMED (Defect verified with qualifications)</option>
                    <option value="REQUIRES_FURTHER_EVIDENCE">REQUIRES FURTHER EVIDENCE (Insuffient visual clarity)</option>
                    <option value="NOT_SUBSTANTIATED">NOT SUBSTANTIATED (Evidence does not match claim)</option>
                  </select>
                </div>

                {/* Notes */}
                <div>
                  <label className="block font-semibold text-slate-700 uppercase tracking-wider text-[11px] mb-1">
                    Reviewer Field & Verification Notes <span className="text-red-500">*</span>
                  </label>
                  <textarea
                    rows={3}
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    placeholder="Document specific rationale, comparisons against campus baseline, or ground observations..."
                    className="w-full px-3 py-2 text-xs rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600"
                  />
                </div>

                {/* Conflict of Interest Declaration */}
                <div className="p-3 bg-slate-50 rounded-lg border border-slate-200">
                  <label className="flex items-start gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={conflictDeclared}
                      onChange={(e) => setConflictDeclared(e.target.checked)}
                      className="w-4 h-4 mt-0.5 rounded text-navy-900"
                    />
                    <span className="text-slate-700 font-medium leading-relaxed">
                      I declare that I have no personal, partisan, or financial conflict of interest regarding this government school, contractor, or reported condition.
                    </span>
                  </label>
                </div>

                {/* Submit */}
                <button
                  type="submit"
                  disabled={submitting}
                  className="w-full py-2.5 bg-navy-900 hover:bg-navy-800 disabled:opacity-50 text-white rounded-lg text-xs font-semibold transition"
                >
                  {submitting ? "Recording Review..." : "Commit Verification Decision"}
                </button>
              </form>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
