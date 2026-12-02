import React, { useState } from "react";
import { Link } from "react-router-dom";
import { KeyRound, CheckCircle2, AlertCircle } from "lucide-react";
import { api } from "../services/api";

export const ForgotResetPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [resetToken, setResetToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [step, setStep] = useState<"request" | "confirm" | "done">("request");
  const [info, setInfo] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [devTokenPreview, setDevTokenPreview] = useState<string | null>(null);

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setInfo(null);
    try {
      const res = await api.post<{ message: string; reset_token_preview?: string }>(
        "/auth/password-reset/request",
        { email: email.trim() }
      );
      setInfo(res.data.message);
      if (res.data.reset_token_preview) {
        setDevTokenPreview(res.data.reset_token_preview);
        setResetToken(res.data.reset_token_preview);
      }
      setStep("confirm");
    } catch {
      setError("Could not process password reset request.");
    }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (newPassword.length < 8) {
      setError("New password must be at least 8 characters.");
      return;
    }
    try {
      await api.post("/auth/password-reset/confirm", {
        token: resetToken.trim(),
        new_password: newPassword,
      });
      setStep("done");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Invalid or expired reset token.";
      setError(msg);
    }
  };

  return (
    <div className="mx-auto max-w-md py-8">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-5 text-center">
          <KeyRound className="mx-auto h-10 w-10 text-shield-600" />
          <h1 className="mt-2 text-2xl font-bold text-slate-900">Reset Password</h1>
        </div>

        {error && (
          <div className="mb-4 flex items-center gap-2 rounded-xl bg-rose-50 p-3 text-sm text-rose-700">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
        {info && (
          <div className="mb-4 rounded-xl bg-shield-50 p-3 text-xs text-shield-800">
            <p>{info}</p>
            {devTokenPreview && (
              <p className="mt-1 font-mono text-[11px]">
                Dev reset token: <strong>{devTokenPreview}</strong>
              </p>
            )}
          </div>
        )}

        {step === "request" && (
          <form onSubmit={requestReset} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700">Account Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                placeholder="you@example.com"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl bg-shield-600 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
            >
              Request Reset Token
            </button>
          </form>
        )}

        {step === "confirm" && (
          <form onSubmit={confirmReset} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-slate-700">Reset Token</label>
              <input
                type="text"
                required
                value={resetToken}
                onChange={(e) => setResetToken(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 font-mono text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700">New Password</label>
              <input
                type="password"
                required
                minLength={8}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl bg-shield-600 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
            >
              Update Password
            </button>
          </form>
        )}

        {step === "done" && (
          <div className="space-y-4 text-center">
            <CheckCircle2 className="mx-auto h-10 w-10 text-calm-600" />
            <p className="text-sm text-slate-700">Your password has been updated safely.</p>
            <Link
              to="/login"
              className="inline-block rounded-xl bg-shield-600 px-6 py-2.5 text-sm font-semibold text-white"
            >
              Return to Login
            </Link>
          </div>
        )}
      </div>
    </div>
  );
};
