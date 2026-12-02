import React, { useEffect, useState } from "react";
import { ClipboardCheck, Paperclip } from "lucide-react";
import { api, getStoredTokens } from "../services/api";
import type { SafetyReport } from "../types";

const STATUS_OPTIONS: SafetyReport["status"][] = [
  "submitted",
  "under_review",
  "action_taken",
  "resolved",
  "archived",
];

export const IncidentManagementPage: React.FC = () => {
  const [reports, setReports] = useState<SafetyReport[]>([]);
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [statuses, setStatuses] = useState<Record<string, SafetyReport["status"]>>({});
  const [feedback, setFeedback] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    try {
      const res = await api.get<SafetyReport[]>("/reports");
      setReports(res.data);
      const initNotes: Record<string, string> = {};
      const initStatus: Record<string, SafetyReport["status"]> = {};
      res.data.forEach((r) => {
        initNotes[r.id] = r.review_notes || "";
        initStatus[r.id] = r.status;
      });
      setNotes(initNotes);
      setStatuses(initStatus);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void load();
  }, []);

  const handleSave = async (reportId: string) => {
    setFeedback(null);
    try {
      const res = await api.patch<SafetyReport>(`/reports/${reportId}/status`, {
        status: statuses[reportId],
        review_notes: notes[reportId],
      });
      setReports((prev) => prev.map((r) => (r.id === reportId ? res.data : r)));
      setFeedback(`Updated report ${res.data.reference_number} (${res.data.status.replace(/_/g, " ")}).`);
    } catch {
      setFeedback("Could not update report status.");
    }
  };

  const handleDownloadAttachment = async (reportId: string, attachmentId: string, filename: string) => {
    const { accessToken } = getStoredTokens();
    const res = await api.get(`/reports/${reportId}/attachments/${attachmentId}`, {
      responseType: "blob",
      headers: accessToken ? { Authorization: `Bearer ${accessToken}` } : undefined,
    });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <ClipboardCheck className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Incident Review & Follow-Up</h1>
            <p className="text-sm text-slate-600">
              Review authorized student safety reports and record human-reviewed status updates.
            </p>
          </div>
        </div>
      </div>

      {feedback && (
        <div className="rounded-xl border border-calm-200 bg-calm-50 px-4 py-3 text-sm text-calm-800">
          {feedback}
        </div>
      )}

      {loading ? (
        <p className="py-8 text-center text-sm text-slate-500">Loading incidents...</p>
      ) : reports.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          No authorized reports available for review.
        </div>
      ) : (
        <div className="space-y-4">
          {reports.map((rep) => (
            <div key={rep.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="font-mono text-xs font-bold text-shield-700">
                    {rep.reference_number}
                  </span>
                  <h2 className="text-lg font-bold capitalize text-slate-900">
                    {rep.category.replace(/_/g, " ")} — {rep.reporter_alias || "Student"}
                  </h2>
                </div>
                <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-700">
                  Severity: {rep.severity_level.replace(/_/g, " ")}
                </span>
              </div>

              {rep.description && (
                <p className="rounded-xl bg-slate-50 p-3 text-sm text-slate-700">{rep.description}</p>
              )}

              {rep.attachments.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {rep.attachments.map((att) => (
                    <button
                      key={att.id}
                      type="button"
                      onClick={() => handleDownloadAttachment(rep.id, att.id, att.original_filename)}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-shield-700 hover:bg-shield-50"
                    >
                      <Paperclip className="h-3.5 w-3.5" />
                      {att.original_filename} ({Math.ceil(att.byte_size / 1024)} KB)
                    </button>
                  ))}
                </div>
              )}

              <div className="grid gap-3 border-t border-slate-100 pt-4 sm:grid-cols-3">
                <div>
                  <label className="block text-xs font-medium text-slate-600">Status</label>
                  <select
                    value={statuses[rep.id] || rep.status}
                    onChange={(e) =>
                      setStatuses((prev) => ({
                        ...prev,
                        [rep.id]: e.target.value as SafetyReport["status"],
                      }))
                    }
                    className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    {STATUS_OPTIONS.map((st) => (
                      <option key={st} value={st}>
                        {st.replace(/_/g, " ")}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="sm:col-span-2">
                  <label className="block text-xs font-medium text-slate-600">
                    Review & Follow-Up Notes
                  </label>
                  <div className="mt-1 flex gap-2">
                    <input
                      type="text"
                      value={notes[rep.id] ?? ""}
                      onChange={(e) =>
                        setNotes((prev) => ({ ...prev, [rep.id]: e.target.value }))
                      }
                      placeholder="Document safeguarding follow-up..."
                      className="flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm"
                    />
                    <button
                      type="button"
                      onClick={() => handleSave(rep.id)}
                      className="rounded-xl bg-shield-600 px-4 py-2 text-xs font-semibold text-white hover:bg-shield-700"
                    >
                      Save Update
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
