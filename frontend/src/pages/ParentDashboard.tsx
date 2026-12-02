import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Users,
  Bell,
  ShieldCheck,
  UserPlus,
  AlertTriangle,
  Lock,
} from "lucide-react";
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";
import { api } from "../services/api";
import type { LinkedChildSummary } from "../types";

interface ParentDashboardData {
  children: LinkedChildSummary[];
  recent_reports: Array<{
    id: string;
    reference_number: string;
    category: string;
    severity_level: string;
    status: string;
    created_at: string;
  }>;
  privacy_note: string;
}

export const ParentDashboard: React.FC = () => {
  const [data, setData] = useState<ParentDashboardData | null>(null);
  const [childEmail, setChildEmail] = useState("");
  const [verifyCode, setVerifyCode] = useState("");
  const [linkStatus, setLinkStatus] = useState<string | null>(null);
  const [previewCode, setPreviewCode] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = async () => {
    try {
      const res = await api.get<ParentDashboardData>("/parent/dashboard");
      setData(res.data);
    } catch {
      setError("Could not load parent dashboard.");
    }
  };

  useEffect(() => {
    void loadDashboard();
  }, []);

  const requestLink = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLinkStatus(null);
    try {
      const res = await api.post<{
        message: string;
        status: string;
        verification_code_preview?: string;
      }>("/parent/link/request", { child_email: childEmail.trim() });
      setLinkStatus(res.data.message);
      setPreviewCode(res.data.verification_code_preview || null);
      if (res.data.verification_code_preview) {
        setVerifyCode(res.data.verification_code_preview);
      }
      await loadDashboard();
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not request child link.";
      setError(msg);
    }
  };

  const verifyLink = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      const res = await api.post<{ message: string }>("/parent/link/verify", {
        child_email: childEmail.trim(),
        verification_code: verifyCode.trim(),
      });
      setLinkStatus(res.data.message);
      setPreviewCode(null);
      setVerifyCode("");
      await loadDashboard();
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Verification failed.";
      setError(msg);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Parent & Guardian Dashboard</h1>
          <p className="mt-1 text-sm text-slate-600">
            Privacy-preserving safety trends, alerts, and consent controls for verified children.
          </p>
        </div>
        <div className="flex gap-2">
          <Link
            to="/parent/alerts"
            className="inline-flex items-center gap-2 rounded-xl bg-shield-600 px-4 py-2 text-sm font-semibold text-white hover:bg-shield-700"
          >
            <Bell className="h-4 w-4" />
            Alert History
          </Link>
          <Link
            to="/privacy"
            className="inline-flex items-center gap-2 rounded-xl border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Lock className="h-4 w-4" />
            Consent & Retention
          </Link>
        </div>
      </div>

      {data?.privacy_note && (
        <div className="flex items-center gap-2 rounded-xl border border-calm-200 bg-calm-50 px-4 py-3 text-xs text-calm-800">
          <ShieldCheck className="h-4 w-4 shrink-0 text-calm-600" />
          <span>{data.privacy_note}</span>
        </div>
      )}

      {error && (
        <div role="alert" className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
          {error}
        </div>
      )}
      {linkStatus && (
        <div className="rounded-xl border border-shield-200 bg-shield-50 p-3 text-sm text-shield-900">
          <p>{linkStatus}</p>
          {previewCode && (
            <p className="mt-1 font-mono text-xs">
              Development verification code: <strong>{previewCode}</strong>
            </p>
          )}
        </div>
      )}

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center gap-2 font-bold text-slate-900">
            <UserPlus className="h-5 w-5 text-shield-600" />
            <h2>Link a Child Account</h2>
          </div>
          <p className="mt-1 text-xs text-slate-500">
            Requires guardian verification code or approval from the child account.
          </p>

          <form onSubmit={requestLink} className="mt-4 space-y-3">
            <div>
              <label htmlFor="link-child-email" className="block text-xs font-medium text-slate-700">
                Child&apos;s KidShield Email
              </label>
              <input
                id="link-child-email"
                type="email"
                required
                value={childEmail}
                onChange={(e) => setChildEmail(e.target.value)}
                placeholder="child@example.com"
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl bg-shield-600 py-2 text-xs font-semibold text-white hover:bg-shield-700"
            >
              Send Guardian Link Request
            </button>
          </form>

          <form onSubmit={verifyLink} className="mt-4 space-y-3 border-t border-slate-100 pt-4">
            <div>
              <label htmlFor="link-code" className="block text-xs font-medium text-slate-700">
                Verification Code
              </label>
              <input
                id="link-code"
                type="text"
                required
                value={verifyCode}
                onChange={(e) => setVerifyCode(e.target.value)}
                placeholder="Enter code"
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 font-mono text-sm"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl border border-shield-600 py-2 text-xs font-semibold text-shield-700 hover:bg-shield-50"
            >
              Verify & Activate Link
            </button>
          </form>
        </div>

        <div className="space-y-4 lg:col-span-2">
          <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900">
            <Users className="h-5 w-5 text-shield-600" />
            Linked Children Overview
          </h2>

          {!data?.children?.length ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-sm text-slate-500">
              No child profiles linked yet. Use the guardian verification form to connect safely.
            </div>
          ) : (
            data.children.map((child) => (
              <div
                key={child.relationship_id}
                className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900">{child.display_alias}</h3>
                    <p className="text-xs text-slate-500">
                      Age group: {child.age_group.replace("_", "–")} · Link status:{" "}
                      <span className="font-semibold capitalize">{child.status}</span>
                    </p>
                  </div>
                  <div className="flex items-center gap-2">
                    {child.repeated_concern_flag && (
                      <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800">
                        <AlertTriangle className="h-3.5 w-3.5" />
                        Repeated Concern Pattern
                      </span>
                    )}
                    <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-700">
                      Checks (7d): {child.total_analyses_7d}
                    </span>
                    <span className="rounded-full bg-shield-50 px-3 py-1 text-xs font-semibold text-shield-700">
                      Unread Alerts: {child.total_alerts_unread}
                    </span>
                  </div>
                </div>

                {child.status === "verified" && child.weekly_trend.length > 0 && (
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="h-44 rounded-xl bg-slate-50 p-3">
                      <p className="mb-1 text-xs font-semibold text-slate-600">
                        7-Day Check & Concern Trend
                      </p>
                      <ResponsiveContainer width="100%" height="85%">
                        <BarChart data={child.weekly_trend}>
                          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                          <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                          <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                          <Tooltip />
                          <Bar dataKey="checks" fill="#2b7de9" name="Total Checks" radius={[4, 4, 0, 0]} />
                          <Bar dataKey="concerns" fill="#d97706" name="Concerns" radius={[4, 4, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>

                    <div className="rounded-xl bg-slate-50 p-3">
                      <p className="mb-2 text-xs font-semibold text-slate-600">
                        Category Distribution (7d)
                      </p>
                      {child.risk_distribution.length ? (
                        <ul className="space-y-1.5 text-xs">
                          {child.risk_distribution.map((item) => (
                            <li
                              key={item.category}
                              className="flex items-center justify-between rounded-lg bg-white px-3 py-1.5"
                            >
                              <span className="capitalize text-slate-700">{item.category}</span>
                              <span className="font-bold text-slate-900">{item.count}</span>
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <p className="text-xs text-slate-500">No concerning categories flagged this week.</p>
                      )}
                    </div>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-900">Recent Child Safety Reports</h2>
        {!data?.recent_reports?.length ? (
          <p className="mt-2 text-sm text-slate-500">No reports submitted by linked children.</p>
        ) : (
          <div className="mt-3 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-xs uppercase text-slate-500">
                <tr>
                  <th className="py-2 pr-4">Reference</th>
                  <th className="py-2 pr-4">Category</th>
                  <th className="py-2 pr-4">Severity</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.recent_reports.map((r) => (
                  <tr key={r.id}>
                    <td className="py-2.5 pr-4 font-mono text-xs font-semibold text-shield-700">
                      {r.reference_number}
                    </td>
                    <td className="py-2.5 pr-4 capitalize">{r.category.replace(/_/g, " ")}</td>
                    <td className="py-2.5 pr-4 capitalize">{r.severity_level.replace(/_/g, " ")}</td>
                    <td className="py-2.5 capitalize">{r.status.replace(/_/g, " ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
};
