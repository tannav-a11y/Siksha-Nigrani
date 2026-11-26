"use client";

import { useState, useEffect } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
import { apiFetch } from "@/lib/api";

interface Category {
  id: string;
  code: string;
  title_en: string;
  title_hi: string;
}

interface School {
  id: string;
  name: string;
  udise_code: string;
}

export default function ReportIssuePage() {
  const searchParams = useSearchParams();
  const router = useRouter();

  const [categories, setCategories] = useState<Category[]>([]);
  const [schools, setSchools] = useState<School[]>([]);
  const [selectedSchoolId, setSelectedSchoolId] = useState<string>(searchParams.get("school_id") || "");
  const [selectedSchoolName, setSelectedSchoolName] = useState<string>(searchParams.get("school_name") || "");
  const [categoryId, setCategoryId] = useState<string>("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [locationWithinSchool, setLocationWithinSchool] = useState("");
  const [isOngoing, setIsOngoing] = useState(true);
  const [reporterDeclaration, setReporterDeclaration] = useState(false);
  const [evidenceFile, setEvidenceFile] = useState<File | null>(null);

  const [submitting, setSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [submittedIssue, setSubmittedIssue] = useState<{ tracking_number: string; id: string } | null>(null);

  // Authentication check
  const [isLoggedIn, setIsLoggedIn] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("sn_auth_token");
    if (!token) {
      setIsLoggedIn(false);
    }
    loadCategories();
    loadSchools();
  }, []);

  const loadCategories = async () => {
    try {
      const data = await apiFetch<Category[]>("/reports/categories");
      setCategories(data);
      if (data.length > 0) setCategoryId(data[0].id);
    } catch (e) {
      console.error("Failed to load categories:", e);
    }
  };

  const loadSchools = async () => {
    try {
      const data = await apiFetch<School[]>("/schools");
      setSchools(data);
      if (!selectedSchoolId && data.length > 0) {
        setSelectedSchoolId(data[0].id);
        setSelectedSchoolName(data[0].name);
      }
    } catch (e) {
      console.error("Failed to load schools:", e);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMessage(null);

    if (!selectedSchoolId) {
      setErrorMessage("Please select a government school.");
      return;
    }
    if (!categoryId) {
      setErrorMessage("Please select an issue category.");
      return;
    }
    if (!title.trim() || title.length < 5) {
      setErrorMessage("Please enter a specific title of at least 5 characters.");
      return;
    }
    if (!description.trim() || description.length < 20) {
      setErrorMessage("Please provide a factual description of at least 20 characters.");
      return;
    }
    if (!reporterDeclaration) {
      setErrorMessage("You must accept the truthfulness declaration and DPDP Act terms.");
      return;
    }

    try {
      setSubmitting(true);

      // Phase 1: Submit Issue Report
      const issueResult = await apiFetch<{ id: string; tracking_number: string }>("/reports", {
        method: "POST",
        body: JSON.stringify({
          school_id: selectedSchoolId,
          category_id: categoryId,
          title: title.trim(),
          description: description.trim(),
          location_within_school: locationWithinSchool.trim(),
          is_ongoing: isOngoing,
          reporter_declaration: reporterDeclaration,
        }),
      });

      // Phase 2: If evidence file is attached, upload to private evidence vault
      if (evidenceFile && issueResult.id) {
        const formData = new FormData();
        formData.append("file", evidenceFile);

        const token = localStorage.getItem("sn_auth_token");
        const uploadUrl = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/reports/${issueResult.id}/upload-evidence`;
        const uploadRes = await fetch(uploadUrl, {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
          body: formData,
        });

        if (!uploadRes.ok) {
          console.warn("Evidence upload failed, but issue was recorded.");
        }
      }

      setSubmittedIssue(issueResult);
    } catch (err: any) {
      setErrorMessage(err.message || "Failed to submit issue report.");
    } finally {
      setSubmitting(false);
    }
  };

  // If citizen is not logged in
  if (!isLoggedIn) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center">
        <div className="w-16 h-16 rounded-full bg-navy-50 text-navy-800 flex items-center justify-center mx-auto mb-4 font-bold text-xl">
          🔒
        </div>
        <h2 className="text-2xl font-bold text-slate-900 mb-2">Citizen Authentication Required</h2>
        <p className="text-slate-600 text-sm mb-6 max-w-md mx-auto">
          Under the Digital Personal Data Protection (DPDP) Act 2023, issue reporting requires verified consent and an authenticated citizen account. Your private identity will never be disclosed to authorities or the public.
        </p>
        <div className="flex justify-center gap-3">
          <button
            onClick={() => {
              // Quick demo login for testing or real login
              const phone = prompt("Enter registered mobile number:", "9876500001");
              if (phone) {
                apiFetch<any>("/auth/login", {
                  method: "POST",
                  body: JSON.stringify({ phone_or_email: phone, password: "CitizenPass2026!" }),
                })
                  .then((res) => {
                    localStorage.setItem("sn_auth_token", res.access_token);
                    setIsLoggedIn(true);
                  })
                  .catch((e) => alert("Login failed: " + e.message));
              }
            }}
            className="px-6 py-2.5 rounded-lg bg-navy-900 hover:bg-navy-800 text-white text-sm font-semibold transition"
          >
            Log In to Continue
          </button>
        </div>
      </div>
    );
  }

  // Success view
  if (submittedIssue) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center">
        <div className="w-16 h-16 rounded-full bg-emerald-100 text-emerald-800 flex items-center justify-center mx-auto mb-4 font-bold text-2xl">
          ✓
        </div>
        <h2 className="text-2xl font-bold text-slate-900 mb-2">Report Successfully Submitted!</h2>
        <p className="text-slate-600 text-sm mb-6">
          Your report has entered the independent verification queue. Your personal identity is securely shielded.
        </p>

        <div className="bg-slate-50 border border-slate-200 rounded-xl p-5 mb-6 text-left">
          <div className="text-xs text-slate-500 uppercase tracking-wider mb-1 font-semibold">Your Tracking Number</div>
          <div className="text-2xl font-mono font-bold text-navy-900">{submittedIssue.tracking_number}</div>
          <p className="text-xs text-slate-500 mt-2">
            Save this tracking number. You can monitor verification milestones, official representations, and independent ground inspections at any time.
          </p>
        </div>

        <div className="flex justify-center gap-3">
          <Link
            href={`/track-issue?tracking_number=${submittedIssue.tracking_number}`}
            className="px-6 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-sm font-semibold transition"
          >
            Track This Issue Live
          </Link>
          <button
            onClick={() => {
              setSubmittedIssue(null);
              setTitle("");
              setDescription("");
              setLocationWithinSchool("");
              setEvidenceFile(null);
              setReporterDeclaration(false);
            }}
            className="px-6 py-2.5 rounded-lg border border-slate-300 text-slate-700 hover:bg-slate-50 text-sm font-semibold transition"
          >
            Submit Another Report
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      {/* Breadcrumb / Title */}
      <div className="mb-6">
        <div className="inline-block px-3 py-1 bg-navy-50 text-navy-800 rounded-full text-xs font-semibold mb-2">
          Step 1: Factual Reporting
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Report a School Problem</h1>
        <p className="text-slate-600 text-sm mt-1">
          Submit verified factual evidence regarding infrastructure, facilities, or conditions in government schools.
        </p>
      </div>

      {errorMessage && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm mb-6">
          {errorMessage}
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm space-y-6">
        {/* School Selection */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Target School <span className="text-red-500">*</span>
          </label>
          {selectedSchoolName ? (
            <div className="flex items-center justify-between p-3 bg-slate-50 border border-slate-200 rounded-lg text-sm">
              <span className="font-semibold text-slate-800">{selectedSchoolName}</span>
              <button
                type="button"
                onClick={() => {
                  setSelectedSchoolId("");
                  setSelectedSchoolName("");
                }}
                className="text-xs text-navy-700 hover:underline"
              >
                Change School
              </button>
            </div>
          ) : (
            <select
              value={selectedSchoolId}
              onChange={(e) => {
                const s = schools.find((sc) => sc.id === e.target.value);
                setSelectedSchoolId(e.target.value);
                setSelectedSchoolName(s ? s.name : "");
              }}
              className="w-full px-3 py-2 text-sm rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600 bg-white"
            >
              <option value="">-- Select a government school in Patna --</option>
              {schools.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name} (UDISE: {s.udise_code})
                </option>
              ))}
            </select>
          )}
        </div>

        {/* Issue Category */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Problem Category <span className="text-red-500">*</span>
          </label>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {categories.map((c) => (
              <button
                type="button"
                key={c.id}
                onClick={() => setCategoryId(c.id)}
                className={`p-3 text-left rounded-lg border text-xs font-medium transition ${
                  categoryId === c.id
                    ? "border-navy-900 bg-navy-50 text-navy-900 ring-2 ring-navy-800"
                    : "border-slate-200 hover:border-slate-300 text-slate-700 bg-white"
                }`}
              >
                <div className="font-semibold">{c.title_en}</div>
                <div className="text-[10px] text-slate-500">{c.title_hi}</div>
              </button>
            ))}
          </div>
        </div>

        {/* Issue Title */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Issue Title <span className="text-red-500">*</span>
          </label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="e.g. Submersible tap water pump motor non-functional for 2 weeks"
            className="w-full px-3 py-2 text-sm rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600"
          />
        </div>

        {/* Description */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Factual Description <span className="text-red-500">*</span>
          </label>
          <textarea
            rows={4}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe the problem accurately with dates, affected student counts, or specific symptoms. Avoid abusive language or political accusations."
            className="w-full px-3 py-2 text-sm rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600"
          />
          <p className="text-[11px] text-slate-500 mt-1">Minimum 20 characters. Factual and objective evidence only.</p>
        </div>

        {/* Location Within School */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
            Specific Location Within Campus
          </label>
          <input
            type="text"
            value={locationWithinSchool}
            onChange={(e) => setLocationWithinSchool(e.target.value)}
            placeholder="e.g. Main entrance drinking booth / North wing boys toilet"
            className="w-full px-3 py-2 text-sm rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600"
          />
        </div>

        {/* Ongoing Status */}
        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="isOngoing"
            checked={isOngoing}
            onChange={(e) => setIsOngoing(e.target.checked)}
            className="w-4 h-4 rounded text-navy-900 border-slate-300 focus:ring-navy-600"
          />
          <label htmlFor="isOngoing" className="text-xs text-slate-700 font-medium">
            This issue is actively ongoing today
          </label>
        </div>

        {/* Secure Evidence Upload */}
        <div className="p-4 bg-slate-50 rounded-xl border border-dashed border-slate-300">
          <label className="block text-xs font-semibold text-slate-700 uppercase tracking-wider mb-1">
            Supporting Photographic Evidence
          </label>
          <p className="text-[11px] text-slate-500 mb-3">
            Original images are stored strictly in an encrypted private vault. EXIF metadata is scrubbed automatically. No images of identifiable children will ever be published.
          </p>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp,application/pdf"
            onChange={(e) => {
              if (e.target.files && e.target.files[0]) {
                const file = e.target.files[0];
                if (file.size > 25 * 1024 * 1024) {
                  alert("File size exceeds maximum allowed 25MB limit.");
                  return;
                }
                setEvidenceFile(file);
              }
            }}
            className="text-xs text-slate-600 file:mr-3 file:py-1.5 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-navy-900 file:text-white hover:file:bg-navy-800"
          />
          {evidenceFile && (
            <p className="text-xs text-emerald-700 font-medium mt-2">
              Attached: {evidenceFile.name} ({(evidenceFile.size / 1024).toFixed(1)} KB)
            </p>
          )}
        </div>

        {/* Reporter Declaration */}
        <div className="p-4 bg-amber-50 rounded-xl border border-amber-200">
          <div className="flex items-start gap-2">
            <input
              type="checkbox"
              id="declaration"
              checked={reporterDeclaration}
              onChange={(e) => setReporterDeclaration(e.target.checked)}
              className="w-4 h-4 mt-0.5 rounded text-navy-900 border-amber-300 focus:ring-navy-600"
            />
            <label htmlFor="declaration" className="text-xs text-amber-900 leading-relaxed font-medium">
              I solemnly affirm that this report is submitted in good faith, based on personal knowledge or observed evidence, and does not contain deliberately falsified claims. I consent to Shiksha Nigrani processing this evidence under the Digital Personal Data Protection Act 2023.
            </label>
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={submitting}
          className="w-full py-3 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white rounded-lg text-sm font-semibold transition"
        >
          {submitting ? "Submitting to Verification Desk..." : "Submit Report for Independent Verification"}
        </button>
      </form>
    </div>
  );
}
