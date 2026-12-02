import React, { useState } from "react";
import { Link2, ShieldAlert, CheckCircle2, Lock } from "lucide-react";
import { api } from "../services/api";
import { RiskBadge } from "../components/RiskBadge";
import type { UrlAnalysisResponse } from "../types";

const SAMPLE_URLS = [
  { label: "Lookalike Phishing", url: "https://r0blox-login.xyz/claim-prize?token=abc" },
  { label: "Fake Bank KYC Link", url: "https://sbi-kyc-verify.xyz/login" },
  { label: "Shortened Link", url: "https://bit.ly/3xFakeOffer" },
  { label: "Unverified Public Link", url: "https://example.org/math-notes" },
  { label: "Suspicious IP Link", url: "http://198.51.100.25/verify-password" },
];

export const UrlCheckerPage: React.FC = () => {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<UrlAnalysisResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleCheck = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!url.trim()) {
      setError("Please enter or paste a link to inspect.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.post<UrlAnalysisResponse>("/analyze/url", {
        url: url.trim(),
      });
      setResult(res.data);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not inspect that URL.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-calm-50 text-calm-600">
            <Link2 className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Suspicious Link Checker</h1>
            <p className="mt-1 text-sm text-slate-600">
              Inspect a web link for lookalike domains, phishing tricks, or unsafe addresses
              without ever opening it in your browser.
            </p>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          <span className="text-xs font-medium text-slate-500">Examples:</span>
          {SAMPLE_URLS.map((ex) => (
            <button
              key={ex.label}
              type="button"
              onClick={() => setUrl(ex.url)}
              className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-calm-50 hover:text-calm-600"
            >
              {ex.label}
            </button>
          ))}
        </div>

        <form onSubmit={handleCheck} className="mt-4 flex flex-col gap-3 sm:flex-row">
          <label htmlFor="url-input" className="sr-only">
            Website link to check
          </label>
          <input
            id="url-input"
            type="text"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="Paste a link like https://example.com"
            className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 font-mono text-sm focus:border-calm-500 focus:outline-none focus:ring-2 focus:ring-calm-100"
          />
          <button
            type="submit"
            disabled={loading}
            className="rounded-xl bg-calm-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-calm-500 disabled:opacity-60"
          >
            {loading ? "Inspecting..." : "Inspect Link"}
          </button>
        </form>

        {error && (
          <div role="alert" className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            {error}
          </div>
        )}
      </div>

      {result && (
        <section aria-live="polite" className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Checked Domain
              </p>
              <h2 className="mt-1 font-mono text-lg font-bold text-slate-900">
                {result.scheme}://{result.normalized_host}
              </h2>
            </div>
            <RiskBadge level={result.risk_classification} />
          </div>

          <div className="rounded-xl bg-slate-50 p-4 text-sm text-slate-800">
            <p className="font-semibold text-slate-900">Safety Explanation</p>
            <p className="mt-1 leading-relaxed">{result.explanation}</p>
          </div>

          {result.indicators.length > 0 && (
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Warning & Inspection Indicators
              </h3>
              <div className="mt-2 flex flex-wrap gap-2">
                {result.indicators.map((ind) => (
                  <span
                    key={ind}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs text-slate-700"
                  >
                    <ShieldAlert className="h-3.5 w-3.5 text-amber-600" />
                    {ind.replace(/[:_]/g, " ")}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div>
            <h3 className="text-sm font-bold text-slate-900">Recommended Actions</h3>
            <ul className="mt-2 space-y-2">
              {result.recommended_actions.map((act) => (
                <li key={act} className="flex items-start gap-2 text-sm text-slate-700">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
                  <span>{act}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="flex items-start gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
            <Lock className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
            <div>
              <p>{result.disclaimer}</p>
              <p className="mt-1">
                Live HTTPS certificate check run: {result.tls_checked ? "Yes" : "No (structural & SSRF inspection only)"}.
              </p>
            </div>
          </div>
        </section>
      )}
    </div>
  );
};
