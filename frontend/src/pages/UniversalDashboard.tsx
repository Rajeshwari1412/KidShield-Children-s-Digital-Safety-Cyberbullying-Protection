import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Bot,
  MessageSquareWarning,
  Link2,
  Flag,
  BookOpen,
  ShieldCheck,
  Sparkles,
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
import { useAuth } from "../context/AuthContext";
import type { PersonalizedDashboardData } from "../types";

export const UniversalDashboard: React.FC = () => {
  const { user } = useAuth();
  const [data, setData] = useState<PersonalizedDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<PersonalizedDashboardData>("/dashboard/me")
      .then((res) => setData(res.data))
      .catch(() => setError("Could not load your personalized safety dashboard."));
  }, []);

  if (error) {
    return <div className="rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{error}</div>;
  }

  return (
    <div className="space-y-6">
      <section className="rounded-3xl bg-gradient-to-r from-shield-700 via-shield-600 to-calm-600 p-6 text-white shadow-sm sm:p-8">
        <div className="flex flex-col justify-between gap-4 md:flex-row md:items-center">
          <div className="space-y-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wide">
              <ShieldCheck className="h-4 w-4" />
              {user?.role.replace("_", " ")} · Age {user?.age_group?.replace("_", "–") || "All"}
            </span>
            <h1 className="text-2xl font-bold sm:text-3xl">
              {data?.headline || `Welcome, ${user?.full_name.split(" ")[0]}`}
            </h1>
            <p className="max-w-2xl text-sm text-shield-50">
              {data?.subtitle ||
                "Analyze suspicious messages, UPI requests, job offers, and links calmly without background tracking."}
            </p>
          </div>
          <div className="rounded-2xl bg-white/15 px-5 py-4 text-sm backdrop-blur">
            <p className="font-semibold">Safety Learning Progress</p>
            <p className="mt-1 text-2xl font-extrabold">
              {data?.stats.completed_lessons ?? 0} / {data?.stats.total_lessons ?? 14}
            </p>
            <Link to="/learn" className="mt-1 inline-block text-xs underline hover:text-white">
              Open safety curriculum →
            </Link>
          </div>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <Link
          to="/assistant"
          className="group rounded-2xl border border-shield-200 bg-shield-50/70 p-5 shadow-sm transition hover:border-shield-400 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-shield-600 text-white">
            <Bot className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900">AI Safety Assistant</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Ask about UPI requests, fake job offers, OTP calls, or cyber threats.
          </p>
        </Link>

        <Link
          to="/analyze/text"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-shield-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <MessageSquareWarning className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900">Analyze Message / Offer</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Check emails, job offers, WhatsApp texts, or harassment calmly.
          </p>
        </Link>

        <Link
          to="/analyze/url"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-calm-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-calm-50 text-calm-600">
            <Link2 className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900">Inspect Link</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Spot lookalike bank/job domains &amp; shortened phishing URLs safely.
          </p>
        </Link>

        <Link
          to="/report"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-warm-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-warm-50 text-warm-600">
            <Flag className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900">Log Incident</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Record scam, fraud, impersonation, or harassment incidents safely.
          </p>
        </Link>

        <Link
          to="/learn"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <BookOpen className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900">Safety Guides</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Interactive lessons on UPI, fake jobs, OTP security, and digital arrest scams.
          </p>
        </Link>
      </section>

      {data && (
        <div className="grid gap-6 lg:grid-cols-3">
          <section className="rounded-2xl border border-calm-200 bg-calm-50 p-5 space-y-3">
            <div className="flex items-center gap-2 text-sm font-bold text-calm-800">
              <Sparkles className="h-4 w-4 text-calm-600" />
              Tailored Protection Tips
            </div>
            <ul className="space-y-2 text-sm leading-relaxed text-slate-700">
              {data.safety_tips.map((tip) => (
                <li key={tip}>• {tip}</li>
              ))}
            </ul>
            <div className="grid grid-cols-2 gap-2 pt-2 text-xs">
              <div className="rounded-xl bg-white p-3">
                <p className="text-slate-500">Checks (7d)</p>
                <p className="text-lg font-bold text-slate-900">{data.stats.text_checks_7d}</p>
              </div>
              <div className="rounded-xl bg-white p-3">
                <p className="text-slate-500">Assistant Q&amp;A</p>
                <p className="text-lg font-bold text-slate-900">{data.stats.assistant_queries_total}</p>
              </div>
            </div>
          </section>

          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-2">
            <h2 className="font-bold text-slate-900">Your Flagged Threat Categories</h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Only minimized category counts are stored—message text and credentials are never saved.
            </p>
            {data.category_distribution.length === 0 ? (
              <p className="mt-6 text-sm text-slate-500">
                No concerning categories recorded yet. Use the Message Analyzer or AI Assistant anytime.
              </p>
            ) : (
              <div className="mt-4 h-52">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={data.category_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#2b7de9" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
};
