import React from "react";
import { Link } from "react-router-dom";
import { ShieldCheck, MessageSquareWarning, Link2, Lock, Bot, BookOpen } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { getDashboardHome } from "../components/ProtectedRoute";

export const LandingPage: React.FC = () => {
  const { user } = useAuth();

  return (
    <div className="space-y-12 py-4">
      <section className="rounded-3xl bg-gradient-to-br from-shield-600 via-shield-700 to-shield-900 px-6 py-12 text-white shadow-lg sm:px-12 sm:py-16">
        <div className="max-w-3xl space-y-5">
          <span className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3.5 py-1 text-xs font-semibold tracking-wide">
            <ShieldCheck className="h-4 w-4" />
            Universal Digital Safety for Children, Teens, Adults, Seniors &amp; Schools
          </span>
          <h1 className="text-3xl font-extrabold tracking-tight sm:text-5xl">
            Stay safe online, understand risks calmly, and get trusted help.
          </h1>
          <p className="text-base leading-relaxed text-shield-100 sm:text-lg">
            KidShield helps children, teenagers, young adults, professionals, senior citizens,
            parents, and teachers check suspicious messages, UPI payment traps, fake job offers,
            phishing links, and online bullying—with clear age-adapted explanations and zero secret
            surveillance.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            {user ? (
              <Link
                to={getDashboardHome(user.role)}
                className="rounded-xl bg-white px-6 py-3 text-sm font-bold text-shield-700 shadow hover:bg-shield-50"
              >
                Open My Dashboard
              </Link>
            ) : (
              <>
                <Link
                  to="/register"
                  className="rounded-xl bg-white px-6 py-3 text-sm font-bold text-shield-700 shadow hover:bg-shield-50"
                >
                  Create Free Account
                </Link>
                <Link
                  to="/login"
                  className="rounded-xl border border-white/30 bg-white/10 px-6 py-3 text-sm font-semibold text-white hover:bg-white/20"
                >
                  Sign In
                </Link>
              </>
            )}
            <Link
              to="/about"
              className="rounded-xl border border-white/20 px-6 py-3 text-sm font-medium text-shield-100 hover:bg-white/10"
            >
              How KidShield Protects Privacy
            </Link>
          </div>
        </div>
      </section>

      <section className="grid gap-6 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <MessageSquareWarning className="h-6 w-6" />
          </div>
          <h2 className="text-lg font-bold text-slate-900">15-Threat Message &amp; Scam Analyzer</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Detect cyberbullying, fake internship fees, UPI collect/QR traps, OTP scams, authority
            impersonation, and social engineering with calm action steps.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-calm-50 text-calm-600">
            <Link2 className="h-6 w-6" />
          </div>
          <h2 className="text-lg font-bold text-slate-900">SSRF-Hardened Link Inspector</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Inspect banking, job, e-commerce, and shortened links for lookalike domains and phishing
            indicators without opening unsafe websites.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-warm-50 text-warm-600">
            <Bot className="h-6 w-6" />
          </div>
          <h2 className="text-lg font-bold text-slate-900">AI Safety Assistant &amp; Guides</h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-600">
            Ask real-life safety questions, automatically redact sensitive OTPs/card numbers, and
            learn with quizzes built for kids, young adults, professionals, and seniors.
          </p>
        </div>
      </section>

      <section className="grid gap-6 rounded-2xl border border-slate-200 bg-white p-8 md:grid-cols-2">
        <div className="space-y-3">
          <div className="inline-flex items-center gap-2 text-sm font-semibold text-calm-600">
            <Lock className="h-4 w-4" />
            Privacy &amp; Safeguarding Built In
          </div>
          <h2 className="text-2xl font-bold text-slate-900">
            Supportive protection without covert monitoring
          </h2>
          <p className="text-sm leading-relaxed text-slate-600">
            KidShield never reads private chats in the background, logs keystrokes, or scrapes social
            media. Analysis happens only on text or links a user explicitly submits, and raw checked
            messages or OTPs are never stored by default.
          </p>
        </div>
        <div className="space-y-3 rounded-xl bg-slate-50 p-6">
          <div className="inline-flex items-center gap-2 text-sm font-semibold text-shield-700">
            <BookOpen className="h-4 w-4" />
            Tailored for Every Stage of Life
          </div>
          <ul className="space-y-2 text-sm text-slate-700">
            <li>• <strong>Children &amp; Teens (7–17):</strong> Friendly space, anti-bullying checks, trusted adult reporting.</li>
            <li>• <strong>Young Adults &amp; Professionals (18–59):</strong> Fake job/internship, UPI, and workplace phishing defense.</li>
            <li>• <strong>Senior Citizens (60+):</strong> Readable mode, digital-arrest/KYC scam shield, and calm steps.</li>
            <li>• <strong>Parents, Teachers &amp; Admins:</strong> Verified linking, scoped review, and aggregated analytics.</li>
          </ul>
        </div>
      </section>
    </div>
  );
};
