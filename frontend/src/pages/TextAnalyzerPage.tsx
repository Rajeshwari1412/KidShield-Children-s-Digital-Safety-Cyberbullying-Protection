import React, { useState } from "react";
import { Link } from "react-router-dom";
import { MessageSquareWarning, ShieldCheck, Info, CheckCircle2, Flag } from "lucide-react";
import { api } from "../services/api";
import { RiskBadge } from "../components/RiskBadge";
import type { AgeGroup, TextAnalysisResponse } from "../types";
import { useAuth } from "../context/AuthContext";

const SAMPLE_EXAMPLES = [
  {
    label: "Hurtful / Threatening",
    text: "Nobody likes you. Don't come to school tomorrow.",
  },
  {
    label: "Fake Internship Fee",
    text: "Congratulations! You are selected for a remote internship paying Rs 45,000/month, pay Rs 1,500 registration fee.",
  },
  {
    label: "UPI Refund / QR Trap",
    text: "Scan this QR code right now and type your 6-digit UPI PIN so the cashback credits to your bank.",
  },
  {
    label: "Digital Arrest Impersonation",
    text: "This is Cyber Crime Police calling: you are under digital arrest, transfer money to avoid warrant.",
  },
  {
    label: "Friendly / Class Project",
    text: "Great job on your science project! Can you share the homework link for class?",
  },
];

export const TextAnalyzerPage: React.FC = () => {
  const { user } = useAuth();
  const [text, setText] = useState("");
  const [ageGroup, setAgeGroup] = useState<AgeGroup>(
    (user?.age_group as AgeGroup) || "11_13"
  );
  const [result, setResult] = useState<TextAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!text.trim()) {
      setError("Please paste or type a message to check.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.post<TextAnalysisResponse>("/analyze/text", {
        text: text.trim(),
        age_group: ageGroup,
      });
      setResult(res.data);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not analyze this message right now.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <MessageSquareWarning className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Message Safety Analyzer</h1>
            <p className="mt-1 text-sm text-slate-600">
              Paste a message, comment, or chat you want to understand. KidShield checks it calmly
              without saving the message text.
            </p>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          <span className="text-xs font-medium text-slate-500">Try an example:</span>
          {SAMPLE_EXAMPLES.map((ex) => (
            <button
              key={ex.label}
              type="button"
              onClick={() => setText(ex.text)}
              className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-shield-50 hover:text-shield-700"
            >
              {ex.label}
            </button>
          ))}
        </div>

        <form onSubmit={handleAnalyze} className="mt-4 space-y-4">
          <div>
            <label htmlFor="analyze-message" className="block text-sm font-medium text-slate-700">
              Message to check
            </label>
            <textarea
              id="analyze-message"
              rows={4}
              maxLength={4000}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Paste the message here..."
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-shield-500 focus:outline-none focus:ring-2 focus:ring-shield-200"
            />
          </div>

          <div className="flex flex-wrap items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <label htmlFor="explanation-age" className="text-xs font-medium text-slate-600">
                Explanation style:
              </label>
              <select
                id="explanation-age"
                value={ageGroup}
                onChange={(e) => setAgeGroup(e.target.value as AgeGroup)}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700"
              >
                <option value="7_12">Child (7–12)</option>
                <option value="13_17">Teen (13–17)</option>
                <option value="18_25">Young Adult (18–25)</option>
                <option value="26_59">Adult / Professional (26–59)</option>
                <option value="60_plus">Senior Citizen (60+)</option>
              </select>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-shield-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-shield-700 disabled:opacity-60"
            >
              {loading ? "Checking safely..." : "Check Message Safety"}
            </button>
          </div>
        </form>

        {error && (
          <div role="alert" className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            {error}
          </div>
        )}
      </div>

      {result && (
        <section
          aria-live="polite"
          className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-5"
        >
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Safety Assessment
              </p>
              <h2 className="mt-1 text-xl font-bold text-slate-900">{result.category_label}</h2>
            </div>
            <div className="flex items-center gap-2">
              <RiskBadge level={result.risk_level} />
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
                Confidence: {Math.round(result.confidence_score * 100)}%
              </span>
            </div>
          </div>

          <div className="rounded-xl bg-shield-50 p-4 text-sm leading-relaxed text-slate-800">
            <p className="font-semibold text-shield-900">What this means</p>
            <p className="mt-1">{result.explanation}</p>
            {result.context_note && (
              <p className="mt-2 flex items-center gap-1.5 text-xs text-shield-800">
                <Info className="h-4 w-4 shrink-0" />
                {result.context_note}
              </p>
            )}
          </div>

          {result.indicators.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Detected Signals
              </h3>
              <div className="mt-2 flex flex-wrap gap-2">
                {result.indicators.map((ind) => (
                  <span
                    key={ind}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs text-slate-700"
                  >
                    {ind.replace(/[:_]/g, " ")}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div>
            <h3 className="text-sm font-bold text-slate-900">Calm Next Steps</h3>
            <ul className="mt-2 space-y-2">
              {result.suggested_actions.map((act) => (
                <li key={act} className="flex items-start gap-2 text-sm text-slate-700">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
                  <span>{act}</span>
                </li>
              ))}
            </ul>
          </div>

          {result.requires_human_review && (
            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50 p-4">
              <p className="text-sm text-amber-900">
                Because this message shows strong safety concerns, we recommend sharing it with a
                trusted adult or submitting a report.
              </p>
              <Link
                to="/report"
                className="inline-flex items-center gap-1.5 rounded-xl bg-amber-600 px-4 py-2 text-xs font-semibold text-white hover:bg-amber-700"
              >
                <Flag className="h-4 w-4" />
                Report This Interaction
              </Link>
            </div>
          )}

          <div className="flex items-start gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
            <div>
              <p>{result.disclaimer}</p>
              {result.alert_created && (
                <p className="mt-1 font-medium text-shield-700">
                  A privacy-safe summary notification was sent to your verified guardian.
                </p>
              )}
            </div>
          </div>
        </section>
      )}
    </div>
  );
};
