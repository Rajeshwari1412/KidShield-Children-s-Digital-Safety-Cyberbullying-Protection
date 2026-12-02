import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  MessageSquareWarning,
  Link2,
  Flag,
  BookOpen,
  LifeBuoy,
  ShieldCheck,
  Sparkles,
  UserCheck,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { RiskBadge } from "../components/RiskBadge";

interface HistoryData {
  text_checks: Array<{
    id: string;
    predicted_category: string;
    risk_level: string;
    confidence_score: number;
    is_uncertain: boolean;
    created_at: string;
  }>;
  url_checks: Array<{
    id: string;
    normalized_host: string;
    risk_classification: string;
    indicators: string[];
    created_at: string;
  }>;
}

interface PendingLink {
  id: string;
  parent_name: string;
  parent_email: string;
  status: string;
}

const DAILY_TIPS = [
  "Pause before clicking unfamiliar links—even a padlock icon (HTTPS) does not prove a site is honest.",
  "Never share your password, school address, or 6-digit OTP code in a game or chat.",
  "If someone says 'keep this secret from your parents', show a trusted adult right away.",
  "Hurtful messages are never your fault. Saving a screenshot safely and telling an adult helps stop it.",
];

export const ChildDashboard: React.FC = () => {
  const { user } = useAuth();
  const [history, setHistory] = useState<HistoryData | null>(null);
  const [pendingLinks, setPendingLinks] = useState<PendingLink[]>([]);
  const [completedLessons, setCompletedLessons] = useState<number>(0);
  const [totalLessons, setTotalLessons] = useState<number>(0);
  const [linkBanner, setLinkBanner] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([
      api.get<HistoryData>("/analyze/history").catch(() => ({ data: null })),
      api.get<PendingLink[]>("/privacy/pending-links").catch(() => ({ data: [] })),
      api.get<Array<{ completed?: boolean }>>("/learning/modules").catch(() => ({ data: [] })),
    ]).then(([hRes, lRes, mRes]) => {
      if (!active) return;
      setHistory(hRes.data);
      setPendingLinks(lRes.data || []);
      const mods = mRes.data || [];
      setTotalLessons(mods.length);
      setCompletedLessons(mods.filter((m) => m.completed).length);
    });
    return () => {
      active = false;
    };
  }, []);

  const handleLinkResponse = async (relId: string, approve: boolean) => {
    try {
      await api.post(`/privacy/pending-links/${relId}/respond?approve=${approve}`);
      setPendingLinks((prev) => prev.filter((item) => item.id !== relId));
      setLinkBanner(
        approve
          ? "Guardian link approved. You can change sharing permissions anytime in Privacy Settings."
          : "Guardian link request declined."
      );
    } catch {
      setLinkBanner("Could not update guardian link request.");
    }
  };

  const tip = DAILY_TIPS[new Date().getDate() % DAILY_TIPS.length];

  return (
    <div className="space-y-6">
      <section className="rounded-3xl bg-gradient-to-r from-shield-600 to-calm-600 p-6 text-white shadow-sm sm:p-8">
        <div className="flex flex-col justify-between gap-4 md:flex-row md:items-center">
          <div className="space-y-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">
              <ShieldCheck className="h-4 w-4" />
              Your Safe Space
            </span>
            <h1 className="text-2xl font-bold sm:text-3xl">
              Hi {user?.display_alias || user?.full_name.split(" ")[0]}! How can we help today?
            </h1>
            <p className="max-w-2xl text-sm text-shield-50">
              Got a confusing message or weird link? Check it calmly here. Nothing you test is
              shared automatically unless a safety concern needs a trusted adult&apos;s support.
            </p>
          </div>
          <div className="rounded-2xl bg-white/15 px-5 py-4 text-sm backdrop-blur">
            <p className="font-semibold">Safety Learning Progress</p>
            <p className="mt-1 text-2xl font-extrabold">
              {completedLessons} / {totalLessons || 8}
            </p>
            <Link to="/learn" className="mt-1 inline-block text-xs underline hover:text-white">
              Continue safety lessons →
            </Link>
          </div>
        </div>
      </section>

      {linkBanner && (
        <div className="rounded-xl border border-calm-200 bg-calm-50 px-4 py-3 text-sm text-calm-800">
          {linkBanner}
        </div>
      )}

      {pendingLinks.length > 0 && (
        <section className="rounded-2xl border border-amber-200 bg-amber-50 p-5">
          <div className="flex items-start gap-3">
            <UserCheck className="mt-0.5 h-5 w-5 text-amber-700" />
            <div className="flex-1 space-y-3">
              <div>
                <h2 className="font-bold text-slate-900">Guardian Link Confirmation</h2>
                <p className="text-sm text-slate-700">
                  A parent or guardian asked to connect with your safety dashboard. Only approve if
                  this is your parent or legal guardian.
                </p>
              </div>
              {pendingLinks.map((req) => (
                <div
                  key={req.id}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-xl bg-white p-3 shadow-sm"
                >
                  <div>
                    <p className="text-sm font-semibold text-slate-900">{req.parent_name}</p>
                    <p className="text-xs text-slate-500">{req.parent_email}</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => handleLinkResponse(req.id, true)}
                      className="rounded-lg bg-calm-600 px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-calm-500"
                    >
                      Approve Link
                    </button>
                    <button
                      type="button"
                      onClick={() => handleLinkResponse(req.id, false)}
                      className="rounded-lg border border-slate-300 px-3.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                    >
                      Decline
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <Link
          to="/analyze/text"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-shield-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <MessageSquareWarning className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900 group-hover:text-shield-700">Check a Message</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Paste a chat or comment to understand if it sounds mean, tricky, or unsafe.
          </p>
        </Link>

        <Link
          to="/analyze/url"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-calm-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-calm-50 text-calm-600">
            <Link2 className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900 group-hover:text-calm-600">Check a Link</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Inspect a website link safely without opening it in your browser.
          </p>
        </Link>

        <Link
          to="/report"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-warm-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-warm-50 text-warm-600">
            <Flag className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900 group-hover:text-warm-600">Report Safely</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Tell a trusted adult if an online interaction felt uncomfortable or scary.
          </p>
        </Link>

        <Link
          to="/learn"
          className="group rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-shield-300 hover:shadow-md"
        >
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <BookOpen className="h-6 w-6" />
          </div>
          <h2 className="font-bold text-slate-900 group-hover:text-indigo-700">Safety Lessons</h2>
          <p className="mt-1 text-xs leading-relaxed text-slate-600">
            Short quizzes and stories on scams, passwords, and dealing with bullies.
          </p>
        </Link>
      </section>

      <section className="grid gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-calm-200 bg-calm-50 p-5">
          <div className="flex items-center gap-2 text-sm font-bold text-calm-600">
            <Sparkles className="h-4 w-4" />
            Today&apos;s Calm Safety Tip
          </div>
          <p className="mt-2 text-sm leading-relaxed text-slate-700">{tip}</p>
          <Link
            to="/help"
            className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-shield-700 hover:underline"
          >
            <LifeBuoy className="h-4 w-4" />
            Need someone to talk to? Open Trusted Adult Guide →
          </Link>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm lg:col-span-2">
          <h2 className="font-bold text-slate-900">Your Recent Safety Checks</h2>
          <p className="mt-0.5 text-xs text-slate-500">
            Only safety categories are shown—your checked message text is not stored here.
          </p>
          <div className="mt-4 grid gap-4 sm:grid-cols-2">
            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Message Checks
              </h3>
              {history?.text_checks?.length ? (
                <ul className="mt-2 space-y-2">
                  {history.text_checks.slice(0, 4).map((item) => (
                    <li
                      key={item.id}
                      className="flex items-center justify-between rounded-xl bg-slate-50 px-3 py-2 text-xs"
                    >
                      <span className="font-medium capitalize text-slate-700">
                        {item.predicted_category.replace(/_/g, " ")}
                      </span>
                      <RiskBadge level={item.risk_level} />
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-2 text-xs text-slate-500">No message checks yet.</p>
              )}
            </div>

            <div>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                Link Checks
              </h3>
              {history?.url_checks?.length ? (
                <ul className="mt-2 space-y-2">
                  {history.url_checks.slice(0, 4).map((item) => (
                    <li
                      key={item.id}
                      className="flex items-center justify-between gap-2 rounded-xl bg-slate-50 px-3 py-2 text-xs"
                    >
                      <span className="truncate font-mono text-slate-700">{item.normalized_host}</span>
                      <RiskBadge level={item.risk_classification} />
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="mt-2 text-xs text-slate-500">No link checks yet.</p>
              )}
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};
