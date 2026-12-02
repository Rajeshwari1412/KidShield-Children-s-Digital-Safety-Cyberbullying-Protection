import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { UserPlus, AlertCircle } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { getDashboardHome } from "../components/ProtectedRoute";
import type { AgeGroup } from "../types";

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [role, setRole] = useState<"child" | "parent" | "teacher">("child");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [ageGroup, setAgeGroup] = useState<AgeGroup>("11_13");
  const [displayAlias, setDisplayAlias] = useState("");
  const [schoolCode, setSchoolCode] = useState("");
  const [privacyAccepted, setPrivacyAccepted] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (password.length < 8) {
      setError("Password must be at least 8 characters long.");
      return;
    }
    if (!privacyAccepted) {
      setError("Please review and accept the KidShield Privacy & Safeguarding Notice.");
      return;
    }
    setSubmitting(true);
    try {
      const user = await register({
        email: email.trim(),
        password,
        full_name: fullName.trim(),
        role,
        age_group: role === "child" ? ageGroup : "adult",
        display_alias: displayAlias.trim() || undefined,
        school_code: schoolCode.trim() || undefined,
        privacy_accepted: privacyAccepted,
      });
      navigate(getDashboardHome(user.role), { replace: true });
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Registration failed. Please check your details.";
      setError(msg);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg py-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <div className="mb-6 text-center">
          <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-calm-50 text-calm-600">
            <UserPlus className="h-6 w-6" />
          </div>
          <h1 className="text-2xl font-bold text-slate-900">Create a KidShield Account</h1>
          <p className="mt-1 text-sm text-slate-500">Choose your role to get the right safety experience</p>
        </div>

        {error && (
          <div role="alert" className="mb-4 flex items-start gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <span className="block text-sm font-medium text-slate-700">I am a:</span>
            <div className="mt-2 grid grid-cols-3 gap-2">
              {(["child", "parent", "teacher"] as const).map((r) => (
                <button
                  key={r}
                  type="button"
                  onClick={() => setRole(r)}
                  className={`rounded-xl border px-3 py-2.5 text-sm font-semibold capitalize transition ${
                    role === r
                      ? "border-shield-600 bg-shield-50 text-shield-700"
                      : "border-slate-200 text-slate-600 hover:bg-slate-50"
                  }`}
                >
                  {r}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label htmlFor="reg-name" className="block text-sm font-medium text-slate-700">
              Full Name
            </label>
            <input
              id="reg-name"
              type="text"
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-shield-500 focus:outline-none focus:ring-2 focus:ring-shield-200"
              placeholder="Aarav Sharma"
            />
          </div>

          {role === "child" && (
            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <label htmlFor="reg-alias" className="block text-sm font-medium text-slate-700">
                  Friendly Nickname (Optional)
                </label>
                <input
                  id="reg-alias"
                  type="text"
                  value={displayAlias}
                  onChange={(e) => setDisplayAlias(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                  placeholder="StarExplorer"
                />
              </div>
              <div>
                <label htmlFor="reg-age" className="block text-sm font-medium text-slate-700">
                  Age Group
                </label>
                <select
                  id="reg-age"
                  value={ageGroup}
                  onChange={(e) => setAgeGroup(e.target.value as AgeGroup)}
                  className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                >
                  <option value="7_10">7–10 years</option>
                  <option value="11_13">11–13 years</option>
                  <option value="14_17">14–17 years</option>
                </select>
              </div>
            </div>
          )}

          {(role === "child" || role === "teacher") && (
            <div>
              <label htmlFor="reg-school" className="block text-sm font-medium text-slate-700">
                School Code (Optional)
              </label>
              <input
                id="reg-school"
                type="text"
                value={schoolCode}
                onChange={(e) => setSchoolCode(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
                placeholder="e.g. GREENVALLEY01"
              />
            </div>
          )}

          <div>
            <label htmlFor="reg-email" className="block text-sm font-medium text-slate-700">
              Email Address
            </label>
            <input
              id="reg-email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-shield-500 focus:outline-none focus:ring-2 focus:ring-shield-200"
              placeholder="name@example.com"
            />
          </div>

          <div>
            <label htmlFor="reg-password" className="block text-sm font-medium text-slate-700">
              Password (minimum 8 characters, include letters & numbers)
            </label>
            <input
              id="reg-password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-shield-500 focus:outline-none focus:ring-2 focus:ring-shield-200"
              placeholder="At least 8 characters"
            />
          </div>

          <label className="flex items-start gap-2.5 rounded-xl bg-slate-50 p-3 text-xs text-slate-600">
            <input
              type="checkbox"
              checked={privacyAccepted}
              onChange={(e) => setPrivacyAccepted(e.target.checked)}
              className="mt-0.5 rounded border-slate-300 text-shield-600"
            />
            <span>
              I understand KidShield analyzes only content I deliberately submit, minimizes stored
              personal data, and requires verified guardian authorization for parent-child linking.
            </span>
          </label>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-shield-600 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-shield-700 disabled:opacity-60"
          >
            {submitting ? "Creating account..." : "Create Account"}
          </button>
        </form>

        <p className="mt-6 text-center text-sm text-slate-600">
          Already have an account?{" "}
          <Link to="/login" className="font-semibold text-shield-600 hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
};
