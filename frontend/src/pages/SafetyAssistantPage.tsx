import React, { useState } from "react";
import { Bot, Send, CheckCircle2, ShieldAlert, Lock } from "lucide-react";
import { api } from "../services/api";
import { RiskBadge } from "../components/RiskBadge";
import { useAuth } from "../context/AuthContext";
import type { AgeGroup, AssistantAskResponse } from "../types";

const QUICK_PROMPTS = [
  {
    label: "UPI Refund / QR Trap",
    context: "upi_payment",
    text: "An OLX buyer sent a QR code and asked me to enter my UPI PIN to receive Rs 4,500. Is this safe?",
  },
  {
    label: "Fake Internship / Job Fee",
    context: "job_offer",
    text: "I got a WhatsApp internship offer saying pay Rs 1,500 registration fee for the laptop kit. Should I pay?",
  },
  {
    label: "Digital Arrest / Police Call",
    context: "impersonation",
    text: "Someone on video call claiming to be Cyber Crime Police says I am under digital arrest unless I pay a fine.",
  },
  {
    label: "AnyDesk / OTP Request",
    context: "otp_security",
    text: "Bank support asked me to install AnyDesk and share the 6-digit OTP to stop a charge.",
  },
] as const;

export const SafetyAssistantPage: React.FC = () => {
  const { user } = useAuth();
  const [question, setQuestion] = useState("");
  const [contextType, setContextType] = useState<string>("general");
  const [ageGroup, setAgeGroup] = useState<AgeGroup>(
    (user?.age_group as AgeGroup) || "26_59"
  );
  const [response, setResponse] = useState<AssistantAskResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleAsk = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!question.trim()) {
      setError("Please type a question or paste a suspicious message.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.post<AssistantAskResponse>("/assistant/ask", {
        question: question.trim(),
        age_group: ageGroup,
        context_type: contextType,
      });
      setResponse(res.data);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not get guidance from the AI Safety Assistant.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-start gap-3">
          <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-shield-600 text-white">
            <Bot className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">AI Digital Safety Assistant</h1>
            <p className="mt-1 text-sm text-slate-600">
              Ask about a suspicious call, UPI request, job offer, OTP message, or link. Guidance is
              adapted to your age group, and sensitive codes are automatically masked.
            </p>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap gap-2">
          <span className="text-xs font-medium text-slate-500">Quick scenarios:</span>
          {QUICK_PROMPTS.map((qp) => (
            <button
              key={qp.label}
              type="button"
              onClick={() => {
                setQuestion(qp.text);
                setContextType(qp.context);
              }}
              className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-shield-50 hover:text-shield-700"
            >
              {qp.label}
            </button>
          ))}
        </div>

        <form onSubmit={handleAsk} className="mt-4 space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <div>
              <label htmlFor="assistant-topic" className="block text-xs font-medium text-slate-600">
                Situation Topic
              </label>
              <select
                id="assistant-topic"
                value={contextType}
                onChange={(e) => setContextType(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="general">General Cyber Safety</option>
                <option value="upi_payment">UPI / QR / Payment</option>
                <option value="job_offer">Job / Internship Offer</option>
                <option value="otp_security">OTP / Account Security</option>
                <option value="impersonation">Caller / Authority Impersonation</option>
                <option value="cyberbullying">Cyberbullying / Harassment</option>
                <option value="phishing_link">Suspicious Link / Website</option>
              </select>
            </div>
            <div>
              <label htmlFor="assistant-age" className="block text-xs font-medium text-slate-600">
                Explanation Style
              </label>
              <select
                id="assistant-age"
                value={ageGroup}
                onChange={(e) => setAgeGroup(e.target.value as AgeGroup)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="7_12">Child (7–12)</option>
                <option value="13_17">Teen (13–17)</option>
                <option value="18_25">Young Adult (18–25)</option>
                <option value="26_59">Adult / Professional (26–59)</option>
                <option value="60_plus">Senior Citizen (60+)</option>
              </select>
            </div>
          </div>

          <div>
            <label htmlFor="assistant-question" className="block text-sm font-medium text-slate-700">
              Your question or pasted message
            </label>
            <textarea
              id="assistant-question"
              rows={4}
              maxLength={4000}
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Describe what happened or paste a message/link..."
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-shield-500 focus:outline-none focus:ring-2 focus:ring-shield-200"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl bg-shield-600 px-6 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-shield-700 disabled:opacity-60"
          >
            <Send className="h-4 w-4" />
            {loading ? "Analyzing safely..." : "Ask AI Safety Assistant"}
          </button>
        </form>

        {error && (
          <div role="alert" className="mt-4 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            {error}
          </div>
        )}
      </div>

      {response && (
        <section aria-live="polite" className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Assistant Assessment
              </p>
              <h2 className="mt-1 text-xl font-bold text-slate-900">{response.topic_label}</h2>
            </div>
            <div className="flex items-center gap-2">
              <RiskBadge level={response.risk_level} />
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
                Confidence: {Math.round(response.confidence_score * 100)}%
              </span>
            </div>
          </div>

          <div className="rounded-xl bg-shield-50 p-4 text-sm leading-relaxed text-slate-800">
            {response.answer}
          </div>

          {response.url_findings.length > 0 && (
            <div className="space-y-2">
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Embedded Links Checked Safely
              </h3>
              {response.url_findings.map((uf) => (
                <div
                  key={uf.normalized_host}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-xs"
                >
                  <div className="flex items-center gap-2">
                    <ShieldAlert className="h-4 w-4 text-amber-600" />
                    <span className="font-mono font-semibold">{uf.normalized_host}</span>
                  </div>
                  <RiskBadge level={uf.risk_classification} />
                </div>
              ))}
            </div>
          )}

          <div>
            <h3 className="text-sm font-bold text-slate-900">Practical Safety Steps</h3>
            <ul className="mt-2 space-y-2">
              {response.checklist.map((item) => (
                <li key={item} className="flex items-start gap-2 text-sm text-slate-700">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          <div className="flex items-start gap-2 border-t border-slate-100 pt-3 text-xs text-slate-500">
            <Lock className="mt-0.5 h-4 w-4 shrink-0 text-calm-600" />
            <span>{response.disclaimer}</span>
          </div>
        </section>
      )}
    </div>
  );
};
