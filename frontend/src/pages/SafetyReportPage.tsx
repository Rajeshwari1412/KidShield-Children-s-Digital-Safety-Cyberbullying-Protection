import React, { useEffect, useState } from "react";
import { Flag, CheckCircle2, Paperclip, ShieldCheck } from "lucide-react";
import { api } from "../services/api";
import type { SafetyReport } from "../types";

const REPORT_CATEGORIES = [
  { value: "cyberbullying", label: "Cyberbullying" },
  { value: "threatening_messages", label: "Threatening messages" },
  { value: "suspicious_links", label: "Suspicious links / phishing" },
  { value: "online_harassment", label: "Online harassment" },
  { value: "personal_info_request", label: "Requests for personal information" },
  { value: "online_scam", label: "Online scam / advance-fee fraud" },
  { value: "fake_job_offer", label: "Fake job or internship offer" },
  { value: "upi_payment_fraud", label: "UPI / QR / payment fraud" },
  { value: "otp_account_security", label: "OTP / remote-access / account takeover" },
  { value: "identity_theft", label: "Identity theft / impersonation" },
  { value: "social_engineering", label: "Social engineering / pretexting" },
  { value: "other", label: "Other uncomfortable interaction" },
];

export const SafetyReportPage: React.FC = () => {
  const [category, setCategory] = useState("cyberbullying");
  const [severity, setSeverity] = useState("medium");
  const [description, setDescription] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [reports, setReports] = useState<SafetyReport[]>([]);
  const [submittedRef, setSubmittedRef] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const loadReports = async () => {
    try {
      const res = await api.get<SafetyReport[]>("/reports");
      setReports(res.data);
    } catch {
      // Ignore initial load error
    }
  };

  useEffect(() => {
    void loadReports();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmittedRef(null);
    setSubmitting(true);

    const form = new FormData();
    form.append("category", category);
    form.append("severity_level", severity);
    if (description.trim()) {
      form.append("description", description.trim());
    }
    if (file) {
      form.append("attachment", file);
    }

    try {
      const res = await api.post<SafetyReport>("/reports", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setSubmittedRef(res.data.reference_number);
      setDescription("");
      setFile(null);
      await loadReports();
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not submit safety report.";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-warm-50 text-warm-600">
            <Flag className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Report an Uncomfortable Interaction</h1>
            <p className="mt-1 text-sm text-slate-600">
              You never have to share personal details you are uncomfortable sharing. Verified
              guardians and your assigned school safeguarding staff can review reports you submit.
            </p>
          </div>
        </div>

        {submittedRef && (
          <div role="status" className="mt-4 flex items-start gap-3 rounded-xl border border-calm-200 bg-calm-50 p-4 text-sm text-slate-800">
            <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-calm-600" />
            <div>
              <p className="font-bold text-calm-800">Report submitted safely</p>
              <p className="mt-1">
                Reference Number: <strong className="font-mono">{submittedRef}</strong>
              </p>
              <p className="mt-1 text-xs text-slate-600">
                If you feel in immediate danger, tell a parent, guardian, or teacher right away.
              </p>
            </div>
          </div>
        )}

        {error && (
          <div role="alert" className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="report-category" className="block text-sm font-medium text-slate-700">
                What happened?
              </label>
              <select
                id="report-category"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
              >
                {REPORT_CATEGORIES.map((c) => (
                  <option key={c.value} value={c.value}>
                    {c.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="report-severity" className="block text-sm font-medium text-slate-700">
                How urgent does it feel?
              </label>
              <select
                id="report-severity"
                value={severity}
                onChange={(e) => setSeverity(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
              >
                <option value="low">Low — Just want someone to know</option>
                <option value="medium">Medium — Uncomfortable or repeated</option>
                <option value="high">High — Threatening or scary</option>
                <option value="urgent_human_review">Urgent — Need trusted adult help soon</option>
              </select>
            </div>
          </div>

          <div>
            <label htmlFor="report-description" className="block text-sm font-medium text-slate-700">
              Optional details (no pressure to include private info)
            </label>
            <textarea
              id="report-description"
              rows={4}
              maxLength={3000}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe what happened or which app/game it occurred in..."
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
            />
          </div>

          <div>
            <label htmlFor="report-file" className="block text-sm font-medium text-slate-700">
              Optional screenshot or evidence (PNG, JPG, WEBP, PDF, TXT up to 5 MB)
            </label>
            <div className="mt-1 flex items-center gap-3">
              <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-slate-300 bg-slate-50 px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-100">
                <Paperclip className="h-4 w-4" />
                <span>{file ? file.name : "Choose file"}</span>
                <input
                  id="report-file"
                  type="file"
                  accept=".png,.jpg,.jpeg,.webp,.pdf,.txt"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="hidden"
                />
              </label>
              {file && (
                <button
                  type="button"
                  onClick={() => setFile(null)}
                  className="text-xs text-rose-600 hover:underline"
                >
                  Remove
                </button>
              )}
            </div>
          </div>

          <div className="flex items-start gap-2 rounded-xl bg-slate-50 p-3 text-xs text-slate-600">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-shield-600" />
            <span>
              Privacy note: KidShield connects reports to your account so trusted adults can
              respond and show status updates—reports are confidential to authorized reviewers, not
              untraceable anonymous broadcasts.
            </span>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="rounded-xl bg-shield-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-shield-700 disabled:opacity-60"
          >
            {submitting ? "Submitting..." : "Submit Safety Report"}
          </button>
        </form>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-bold text-slate-900">Your Submitted Reports</h2>
        {reports.length === 0 ? (
          <p className="mt-2 text-sm text-slate-500">No reports submitted yet.</p>
        ) : (
          <div className="mt-4 space-y-3">
            {reports.map((rep) => (
              <div
                key={rep.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-4"
              >
                <div>
                  <p className="font-mono text-xs font-bold text-shield-700">{rep.reference_number}</p>
                  <p className="mt-0.5 text-sm font-semibold capitalize text-slate-900">
                    {rep.category.replace(/_/g, " ")}
                  </p>
                  {rep.description && (
                    <p className="mt-1 line-clamp-2 text-xs text-slate-600">{rep.description}</p>
                  )}
                </div>
                <div className="flex items-center gap-2">
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold capitalize text-slate-700">
                    {rep.status.replace(/_/g, " ")}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
