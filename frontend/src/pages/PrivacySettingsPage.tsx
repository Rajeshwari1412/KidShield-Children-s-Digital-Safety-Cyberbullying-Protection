import React, { useEffect, useState } from "react";
import { Lock, Download, ShieldCheck } from "lucide-react";
import { api } from "../services/api";
import type { ConsentRecord, NotificationPreference } from "../types";

export const PrivacySettingsPage: React.FC = () => {
  const [prefs, setPrefs] = useState<NotificationPreference>({
    in_app_enabled: true,
    email_digest_enabled: false,
    min_alert_level: "medium",
    data_retention_days: 90,
  });
  const [consents, setConsents] = useState<ConsentRecord[]>([]);
  const [exportJson, setExportJson] = useState<string | null>(null);
  const [banner, setBanner] = useState<string | null>(null);

  const loadData = async () => {
    const [pRes, cRes] = await Promise.all([
      api.get<NotificationPreference>("/privacy/preferences"),
      api.get<ConsentRecord[]>("/privacy/consents"),
    ]);
    setPrefs(pRes.data);
    setConsents(cRes.data);
  };

  useEffect(() => {
    void loadData();
  }, []);

  const savePrefs = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await api.put<NotificationPreference>("/privacy/preferences", prefs);
    setPrefs(res.data);
    setBanner("Privacy & retention preferences saved.");
  };

  const toggleConsent = async (c: ConsentRecord) => {
    await api.put("/privacy/consents", {
      child_id: c.child_id,
      consent_type: c.consent_type,
      granted: !c.granted,
    });
    setBanner(`Updated '${c.consent_type.replace(/_/g, " ")}' consent.`);
    await loadData();
  };

  const handleExport = async () => {
    const res = await api.get("/privacy/export");
    setExportJson(JSON.stringify(res.data, null, 2));
  };

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-calm-50 text-calm-600">
            <Lock className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Privacy, Consent &amp; Retention</h1>
            <p className="text-sm text-slate-600">
              Control alert thresholds, data retention days, guardian sharing consents, and data export.
            </p>
          </div>
        </div>
      </div>

      {banner && (
        <div className="rounded-xl border border-calm-200 bg-calm-50 px-4 py-3 text-sm text-calm-800">
          {banner}
        </div>
      )}

      <form onSubmit={savePrefs} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Notification &amp; Data Retention Rules</h2>

        <label className="flex items-center gap-2.5 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={prefs.in_app_enabled}
            onChange={(e) => setPrefs((p) => ({ ...p, in_app_enabled: e.target.checked }))}
          />
          Enable in-app safety notifications
        </label>

        <label className="flex items-center gap-2.5 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={prefs.email_digest_enabled}
            onChange={(e) => setPrefs((p) => ({ ...p, email_digest_enabled: e.target.checked }))}
          />
          Enable privacy-minimized email summary digests (no raw child messages included)
        </label>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="min-alert" className="block text-sm font-medium text-slate-700">
              Minimum Alert Concern Level
            </label>
            <select
              id="min-alert"
              value={prefs.min_alert_level}
              onChange={(e) => setPrefs((p) => ({ ...p, min_alert_level: e.target.value }))}
              className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
            >
              <option value="informational">Informational &amp; above</option>
              <option value="low">Low concern &amp; above</option>
              <option value="medium">Medium concern &amp; above</option>
              <option value="high">High concern &amp; above</option>
              <option value="urgent_human_review">Urgent human review only</option>
            </select>
          </div>

          <div>
            <label htmlFor="retention-days" className="block text-sm font-medium text-slate-700">
              Report Evidence Retention (7–365 days)
            </label>
            <input
              id="retention-days"
              type="number"
              min={7}
              max={365}
              value={prefs.data_retention_days}
              onChange={(e) =>
                setPrefs((p) => ({ ...p, data_retention_days: Number(e.target.value) || 90 }))
              }
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
            />
          </div>
        </div>

        <button
          type="submit"
          className="rounded-xl bg-shield-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
        >
          Save Preferences
        </button>
      </form>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Active Consent Records</h2>
        {consents.length === 0 ? (
          <p className="text-sm text-slate-500">No child-guardian consent records on file.</p>
        ) : (
          <div className="space-y-2">
            {consents.map((c) => (
              <div
                key={c.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 p-3.5"
              >
                <div>
                  <p className="text-sm font-semibold capitalize text-slate-900">
                    {c.consent_type.replace(/_/g, " ")}
                  </p>
                  <p className="text-xs text-slate-500">
                    Policy v{c.policy_version} · Status: {c.granted ? "Granted" : "Revoked"}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => toggleConsent(c)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                    c.granted
                      ? "border border-rose-300 text-rose-700 hover:bg-rose-50"
                      : "bg-calm-600 text-white hover:bg-calm-500"
                  }`}
                >
                  {c.granted ? "Revoke Consent" : "Grant Consent"}
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Your Data Access Export</h2>
            <p className="text-xs text-slate-500">
              View a summary of your profile, check counts, and submitted report references.
            </p>
          </div>
          <button
            type="button"
            onClick={handleExport}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-4 w-4" />
            Export My Summary
          </button>
        </div>

        {exportJson && (
          <pre className="max-h-64 overflow-auto rounded-xl bg-slate-900 p-4 text-xs text-slate-100">
            {exportJson}
          </pre>
        )}

        <p className="flex items-center gap-2 text-xs text-slate-500">
          <ShieldCheck className="h-4 w-4 text-calm-600" />
          KidShield minimizes data collection and never trains ML models on children&apos;s raw messages.
        </p>
      </section>
    </div>
  );
};
