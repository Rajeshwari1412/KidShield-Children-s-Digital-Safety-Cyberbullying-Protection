import React, { useEffect, useState } from "react";
import { Bell, Check, ArrowUpRight, CheckCircle2 } from "lucide-react";
import { api } from "../services/api";
import { RiskBadge } from "../components/RiskBadge";
import type { SafetyAlert } from "../types";

export const ParentAlertHistoryPage: React.FC = () => {
  const [alerts, setAlerts] = useState<SafetyAlert[]>([]);
  const [filter, setFilter] = useState<string>("all");
  const [loading, setLoading] = useState(true);

  const loadAlerts = async () => {
    try {
      const res = await api.get<SafetyAlert[]>("/parent/alerts");
      setAlerts(res.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadAlerts();
  }, []);

  const updateAlert = async (
    id: string,
    status: "acknowledged" | "escalated" | "resolved"
  ) => {
    const res = await api.patch<SafetyAlert>(`/parent/alerts/${id}`, { status });
    setAlerts((prev) => prev.map((a) => (a.id === id ? res.data : a)));
  };

  const visible =
    filter === "all" ? alerts : alerts.filter((a) => a.status === filter);

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <Bell className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Safety Alert History</h1>
            <p className="text-sm text-slate-600">
              Clearly separates automated AI warnings from human-reviewed school updates.
            </p>
          </div>
        </div>
        <select
          aria-label="Filter alerts by status"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
        >
          <option value="all">All alerts</option>
          <option value="unread">Unread</option>
          <option value="acknowledged">Acknowledged</option>
          <option value="escalated">Escalated</option>
          <option value="resolved">Resolved</option>
        </select>
      </div>

      {loading ? (
        <p className="py-8 text-center text-sm text-slate-500">Loading alerts...</p>
      ) : visible.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          No safety alerts match this filter.
        </div>
      ) : (
        <div className="space-y-3">
          {visible.map((alert) => (
            <div
              key={alert.id}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-bold text-slate-900">
                    {alert.child_alias || "Child"}
                  </span>
                  <RiskBadge level={alert.alert_level} />
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                      alert.origin_type === "human_reviewed"
                        ? "bg-calm-50 text-calm-800"
                        : "bg-indigo-50 text-indigo-700"
                    }`}
                  >
                    {alert.origin_type === "human_reviewed"
                      ? "Human Reviewed"
                      : "AI-Generated Warning"}
                  </span>
                </div>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold capitalize text-slate-700">
                  {alert.status}
                </span>
              </div>

              <p className="text-sm text-slate-700">{alert.summary_message}</p>

              <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-100 pt-3">
                <span className="text-xs text-slate-500">
                  Source: {alert.source_type.replace(/_/g, " ")} ·{" "}
                  {new Date(alert.created_at).toLocaleString()}
                </span>
                <div className="flex gap-2">
                  {alert.status === "unread" && (
                    <button
                      type="button"
                      onClick={() => updateAlert(alert.id, "acknowledged")}
                      className="inline-flex items-center gap-1 rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                    >
                      <Check className="h-3.5 w-3.5" />
                      Acknowledge
                    </button>
                  )}
                  {alert.status !== "escalated" && alert.status !== "resolved" && (
                    <button
                      type="button"
                      onClick={() => updateAlert(alert.id, "escalated")}
                      className="inline-flex items-center gap-1 rounded-lg border border-amber-300 bg-amber-50 px-3 py-1.5 text-xs font-semibold text-amber-800 hover:bg-amber-100"
                    >
                      <ArrowUpRight className="h-3.5 w-3.5" />
                      Escalate
                    </button>
                  )}
                  {alert.status !== "resolved" && (
                    <button
                      type="button"
                      onClick={() => updateAlert(alert.id, "resolved")}
                      className="inline-flex items-center gap-1 rounded-lg bg-calm-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-calm-500"
                    >
                      <CheckCircle2 className="h-3.5 w-3.5" />
                      Mark Resolved
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
