"use client";

import { useState, useEffect } from "react";
import { apiFetch } from "@/lib/api";

interface FinancialSummary {
  current_approved_monthly_budget: number;
  target_advance_funding_amount: number;
  total_advance_funds_raised: number;
  remaining_funding_needed: number;
  funding_percentage: number;
  is_campaign_active: boolean;
  campaign_status: string;
}

interface BudgetLine {
  id: string;
  category: string;
  description: string;
  allocated_amount: number;
}

interface BudgetDetail {
  id: string;
  month_year: string;
  total_amount: number;
  approval_status: string;
  lines: BudgetLine[];
}

interface Donation {
  id: string;
  donor_display_name: string;
  amount: number;
  paid_at: string;
}

interface Expense {
  id: string;
  category: string;
  recipient_or_vendor: string;
  description: string;
  amount: number;
  incurred_date: string;
}

export default function FinancePage() {
  const [summary, setSummary] = useState<FinancialSummary | null>(null);
  const [budget, setBudget] = useState<BudgetDetail | null>(null);
  const [donations, setDonations] = useState<Donation[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFinanceData();
  }, []);

  const loadFinanceData = async () => {
    try {
      setLoading(true);
      const [sum, bud, don, exp] = await Promise.all([
        apiFetch<FinancialSummary>("/finance/summary"),
        apiFetch<BudgetDetail>("/finance/budgets/current").catch(() => null),
        apiFetch<Donation[]>("/finance/donations/recent").catch(() => []),
        apiFetch<Expense[]>("/finance/expenses/recent").catch(() => []),
      ]);
      setSummary(sum);
      setBudget(bud);
      setDonations(don);
      setExpenses(exp);
    } catch (err) {
      console.error("Failed to load financial records:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8 text-center max-w-2xl mx-auto">
        <div className="inline-block px-3 py-1 bg-navy-50 text-navy-800 rounded-full text-xs font-semibold mb-2">
          Public Ledger & Formula-Enforced Funding
        </div>
        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight">100% Financial Transparency</h1>
        <p className="text-slate-600 text-sm mt-1">
          Shiksha Nigrani operates on a strict advance operating budget. We raise only what is needed for the next 1–2 months, and fundraising terminates automatically once targets are met.
        </p>
      </div>

      {loading && (
        <div className="py-16 text-center text-slate-500 text-sm">
          Loading live financial ledgers...
        </div>
      )}

      {summary && (
        <div className="space-y-8">
          {/* Active Campaign Progress Card */}
          <div className="bg-white p-6 sm:p-8 rounded-xl border border-slate-200 shadow-sm">
            <div className="flex flex-wrap items-center justify-between gap-4 mb-4">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500 block mb-1">
                  Active Advance Campaign
                </span>
                <h2 className="text-xl font-bold text-slate-900">
                  Patna Pilot Operating Fund (Next 1–2 Months)
                </h2>
              </div>
              <div>
                {summary.is_campaign_active ? (
                  <span className="px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 text-xs font-semibold">
                    ● Campaign Active (Contributions Open)
                  </span>
                ) : (
                  <span className="px-3 py-1 rounded-full bg-slate-100 text-slate-700 text-xs font-semibold">
                    ✓ Target Met — Donations Auto-Closed
                  </span>
                )}
              </div>
            </div>

            {/* Progress Bar */}
            <div className="space-y-2 mb-6">
              <div className="flex justify-between text-xs text-slate-600 font-semibold">
                <span>Raised: ₹{summary.total_advance_funds_raised.toLocaleString("en-IN")}</span>
                <span>Target: ₹{summary.target_advance_funding_amount.toLocaleString("en-IN")}</span>
              </div>
              <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
                <div
                  className="bg-emerald-600 h-3 rounded-full transition-all duration-500"
                  style={{
                    width: `${Math.min(
                      100,
                      summary.target_advance_funding_amount > 0
                        ? (summary.total_advance_funds_raised / summary.target_advance_funding_amount) * 100
                        : 0
                    )}%`,
                  }}
                />
              </div>
              <div className="flex justify-between text-[11px] text-slate-400">
                <span>
                  {summary.target_advance_funding_amount > 0
                    ? ((summary.total_advance_funds_raised / summary.target_advance_funding_amount) * 100).toFixed(1)
                    : 0}
                  % Funded
                </span>
                <span>
                  ₹{Math.max(0, summary.remaining_funding_needed).toLocaleString("en-IN")} Remaining Needed
                </span>
              </div>
            </div>

            {/* Financial Safeguards Banner */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs bg-slate-50 p-4 rounded-xl border border-slate-100">
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-semibold">Approved Monthly Budget</span>
                <span className="font-bold text-slate-800 text-sm">₹{summary.current_approved_monthly_budget.toLocaleString("en-IN")}</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-semibold">Max Advance Runway</span>
                <span className="font-bold text-slate-800 text-sm">60 Days (Strict Formula Cap)</span>
              </div>
              <div>
                <span className="text-slate-400 block text-[10px] uppercase font-semibold">Excess Donations</span>
                <span className="font-bold text-slate-800 text-sm">Automatically Rejected</span>
              </div>
            </div>
          </div>

          {/* Budget Breakdown & Public Ledger */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Approved Monthly Operating Budget */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
              <h3 className="text-base font-bold text-slate-900 mb-4">Approved Operating Budget Breakdown</h3>
              {budget && budget.lines ? (
                <div className="space-y-3">
                  {budget.lines.map((l) => (
                    <div key={l.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between text-xs">
                      <div>
                        <span className="font-semibold text-slate-800 block">{l.category}</span>
                        <span className="text-slate-500 text-[11px]">{l.description}</span>
                      </div>
                      <span className="font-bold text-slate-900 text-sm">
                        ₹{l.allocated_amount.toLocaleString("en-IN")}
                      </span>
                    </div>
                  ))}
                  <div className="pt-3 border-t border-slate-200 flex justify-between items-center text-xs font-bold text-slate-900">
                    <span>Total Monthly Budget</span>
                    <span>₹{budget.total_amount.toLocaleString("en-IN")}</span>
                  </div>
                </div>
              ) : (
                <p className="text-xs text-slate-500 py-6 text-center">Budget lines being populated.</p>
              )}
            </div>

            {/* Public Contributions & Expenses Ledger */}
            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-6">
              <div>
                <h3 className="text-base font-bold text-slate-900 mb-3">Recent Public Contributions</h3>
                {donations.length === 0 ? (
                  <p className="text-xs text-slate-500 py-4 text-center bg-slate-50 rounded-lg">No public contributions recorded in this period.</p>
                ) : (
                  <div className="space-y-2">
                    {donations.map((d) => (
                      <div key={d.id} className="flex justify-between items-center p-2.5 bg-slate-50 rounded-lg text-xs">
                        <div>
                          <span className="font-semibold text-slate-800">{d.donor_display_name}</span>
                          <span className="text-slate-400 text-[10px] block">
                            {new Date(d.paid_at).toLocaleDateString("en-IN")}
                          </span>
                        </div>
                        <span className="font-bold text-emerald-700 font-mono">
                          +₹{d.amount.toLocaleString("en-IN")}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <h3 className="text-base font-bold text-slate-900 mb-3">Documented Expenses</h3>
                {expenses.length === 0 ? (
                  <p className="text-xs text-slate-500 py-4 text-center bg-slate-50 rounded-lg">No disbursements recorded this month.</p>
                ) : (
                  <div className="space-y-2">
                    {expenses.map((e) => (
                      <div key={e.id} className="flex justify-between items-center p-2.5 bg-slate-50 rounded-lg text-xs">
                        <div>
                          <span className="font-semibold text-slate-800">{e.recipient_or_vendor}</span>
                          <span className="text-slate-500 text-[11px] block">{e.description}</span>
                        </div>
                        <span className="font-bold text-slate-700 font-mono">
                          -₹{e.amount.toLocaleString("en-IN")}
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
