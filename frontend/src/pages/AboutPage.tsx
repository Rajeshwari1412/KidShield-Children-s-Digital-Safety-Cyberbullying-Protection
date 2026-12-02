import React from "react";
import { Shield, EyeOff, Scale, Users } from "lucide-react";

export const AboutPage: React.FC = () => {
  return (
    <div className="mx-auto max-w-4xl space-y-8 py-4">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <h1 className="text-3xl font-bold text-slate-900">About KidShield</h1>
        <p className="mt-3 text-base leading-relaxed text-slate-600">
          KidShield is an educational and safeguarding platform built to help children recognize
          cyberbullying, online scams, manipulation, and unsafe personal-information requests—and to
          connect them calmly with verified parents and teachers when help is needed.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <EyeOff className="h-6 w-6 text-calm-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Data Minimization by Default</h2>
          <p className="mt-2 text-sm text-slate-600">
            When a user checks a message, KidShield processes the text transiently to produce an
            explanation and risk category without saving the raw message text in analytics tables.
            Only deliberate safety reports store user-submitted details under configurable retention.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <Scale className="h-6 w-6 text-shield-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Honest AI Limitations</h2>
          <p className="mt-2 text-sm text-slate-600">
            Automated NLP models cannot understand human intent with 100% certainty. KidShield treats
            model predictions as assistive guidance, routes high-concern alerts for human review, and
            never automatically punishes anyone based on an algorithm score.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <Users className="h-6 w-6 text-warm-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Verified Adult Boundaries</h2>
          <p className="mt-2 text-sm text-slate-600">
            Parent-child linking requires explicit guardian verification. Teacher access is strictly
            scoped to authorized student groups and school-related reports.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6">
          <Shield className="h-6 w-6 text-shield-700" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Child-Centered Language</h2>
          <p className="mt-2 text-sm text-slate-600">
            Explanations adapt to age group without blaming the child, using fear-based warnings, or
            suggesting angry or retaliatory replies.
          </p>
        </div>
      </div>
    </div>
  );
};
