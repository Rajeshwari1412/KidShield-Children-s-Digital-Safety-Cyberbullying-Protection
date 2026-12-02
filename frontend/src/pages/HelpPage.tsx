import React from "react";
import { LifeBuoy, PhoneCall, MessageCircleHeart, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";

export const HelpPage: React.FC = () => {
  return (
    <div className="mx-auto max-w-4xl space-y-6 py-4">
      <div className="rounded-2xl border border-calm-200 bg-calm-50 p-6 sm:p-8">
        <div className="flex items-center gap-3">
          <LifeBuoy className="h-7 w-7 text-calm-600" />
          <h1 className="text-2xl font-bold text-slate-900">Help & Trusted Adult Support</h1>
        </div>
        <p className="mt-2 text-sm leading-relaxed text-slate-700">
          If someone online makes you feel uncomfortable, scared, or pressured, remember:
          <strong> it is never your fault</strong>. You do not have to handle it alone.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <MessageCircleHeart className="h-6 w-6 text-shield-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Who You Can Talk To</h2>
          <ul className="mt-3 space-y-2 text-sm text-slate-600">
            <li>• A parent, guardian, or older family member you trust.</li>
            <li>• A teacher, school counselor, or school principal.</li>
            <li>• Submit a calm report right here in KidShield so an authorized adult can assist.</li>
          </ul>
          <Link
            to="/report"
            className="mt-4 inline-block rounded-xl bg-shield-600 px-4 py-2 text-sm font-semibold text-white hover:bg-shield-700"
          >
            Open Safety Report Form
          </Link>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <PhoneCall className="h-6 w-6 text-warm-600" />
          <h2 className="mt-3 text-lg font-bold text-slate-900">Safety Steps Right Now</h2>
          <ol className="mt-3 list-decimal space-y-2 pl-4 text-sm text-slate-600">
            <li>Do not reply with insults or threats.</li>
            <li>Take a screenshot or save the message safely if you can.</li>
            <li>Block or mute the person on the original app or game.</li>
            <li>Tell a trusted adult immediately if you feel unsafe in person.</li>
          </ol>
        </div>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-600">
        <div className="flex items-center gap-2 font-semibold text-slate-900">
          <ShieldCheck className="h-4 w-4 text-calm-600" />
          Support Helplines (Reference)
        </div>
        <p className="mt-2">
          In India, children and families can also reach Childline at <strong>1098</strong> or Cyber
          Crime Helpline at <strong>1930</strong> (or local emergency services in your region).
        </p>
      </div>
    </div>
  );
};
