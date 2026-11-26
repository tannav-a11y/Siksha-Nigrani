"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";

interface School {
  id: string;
  udise_code: string;
  name: string;
  category: string;
  management: string;
  district_name: string;
  block_name: string;
  panchayat_or_ward: string | null;
  total_students_enrolled: number;
  total_teachers: number;
}

export default function SchoolsPage() {
  const [schools, setSchools] = useState<School[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchSchools();
  }, []);

  const fetchSchools = async (query = "") => {
    try {
      setLoading(true);
      setError(null);
      const url = query ? `/schools?query=${encodeURIComponent(query)}` : "/schools";
      const data = await apiFetch<School[]>(url);
      setSchools(data);
    } catch (err: any) {
      setError(err.message || "Failed to load schools directory.");
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    fetchSchools(searchQuery);
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <div className="inline-block px-3 py-1 bg-navy-50 text-navy-800 rounded-full text-xs font-semibold mb-2">
          Bihar Government Schools Directory
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">Explore Government Schools</h1>
        <p className="text-slate-600 text-sm mt-1">
          Search official infrastructure and baseline records verified against UDISE+ records in Patna district.
        </p>
      </div>

      {/* Search Input */}
      <form onSubmit={handleSearch} className="flex gap-2 max-w-xl mb-8">
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search by school name, UDISE code (e.g. 10280100101) or block..."
          className="flex-1 px-4 py-2.5 text-sm rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-navy-600 bg-white"
        />
        <button
          type="submit"
          className="px-5 py-2.5 bg-navy-900 hover:bg-navy-800 text-white rounded-lg text-sm font-semibold transition"
        >
          Search
        </button>
      </form>

      {/* Error state */}
      {error && (
        <div className="p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 text-sm mb-6">
          {error}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="py-16 text-center text-slate-500 text-sm">
          Loading government schools...
        </div>
      )}

      {/* School Cards Grid */}
      {!loading && schools.length === 0 && (
        <div className="py-16 text-center text-slate-500 bg-slate-50 rounded-xl border border-dashed border-slate-300">
          <p className="font-medium text-slate-700">No schools found</p>
          <p className="text-xs text-slate-500 mt-1">Try another search term or clear the filter.</p>
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {schools.map((school) => (
          <div
            key={school.id}
            className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 hover:border-slate-300 transition flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between text-xs text-slate-500 mb-2">
                <span className="font-mono bg-slate-100 px-2 py-0.5 rounded text-slate-700 font-semibold">
                  UDISE: {school.udise_code}
                </span>
                <span className="text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded font-medium">
                  {school.category}
                </span>
              </div>
              <h3 className="font-bold text-slate-900 text-base mb-1 line-clamp-2">
                {school.name}
              </h3>
              <p className="text-xs text-slate-500 mb-4">
                {school.block_name ? `${school.block_name}, ` : ""}{school.district_name}, Bihar
              </p>

              <div className="grid grid-cols-2 gap-2 text-xs bg-slate-50 p-2.5 rounded-lg border border-slate-100 mb-4">
                <div>
                  <span className="text-slate-400 block text-[10px]">Students</span>
                  <span className="font-semibold text-slate-700">{school.total_students_enrolled || "N/A"}</span>
                </div>
                <div>
                  <span className="text-slate-400 block text-[10px]">Teachers</span>
                  <span className="font-semibold text-slate-700">{school.total_teachers || "N/A"}</span>
                </div>
              </div>
            </div>

            <div className="pt-2 border-t border-slate-100 flex gap-2">
              <Link
                href={`/report-issue?school_id=${school.id}&school_name=${encodeURIComponent(school.name)}`}
                className="flex-1 py-2 text-center text-xs font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white transition"
              >
                Report Issue
              </Link>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
