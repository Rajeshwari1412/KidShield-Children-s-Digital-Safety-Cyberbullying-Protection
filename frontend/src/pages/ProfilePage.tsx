import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { User as UserIcon, KeyRound, AlertTriangle } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import type { AgeGroup } from "../types";

export const ProfilePage: React.FC = () => {
  const { user, refreshProfile, logout, accessibleMode, toggleAccessibleMode } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState(user?.full_name || "");
  const [displayAlias, setDisplayAlias] = useState(user?.display_alias || "");
  const [ageGroup, setAgeGroup] = useState<AgeGroup>(
    (user?.age_group as AgeGroup) || "26_59"
  );
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const isMinor = user?.role === "child" || user?.role === "teen";

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setErrorMsg(null);
    try {
      await api.patch("/auth/me", {
        full_name: fullName.trim(),
        age_group: ageGroup,
        accessibility_mode: accessibleMode,
        ...(isMinor && displayAlias.trim() ? { display_alias: displayAlias.trim() } : {}),
      });
      await refreshProfile();
      setStatusMsg("Profile updated successfully.");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not update profile.";
      setErrorMsg(msg);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatusMsg(null);
    setErrorMsg(null);
    try {
      await api.post("/auth/change-password", {
        current_password: currentPassword,
        new_password: newPassword,
      });
      setCurrentPassword("");
      setNewPassword("");
      setStatusMsg("Password changed successfully.");
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
        "Could not change password.";
      setErrorMsg(msg);
    }
  };

  const handleDeactivate = async () => {
    await api.post("/auth/me/deactivate");
    await logout();
    navigate("/login");
  };

  const handleDeleteAccount = async () => {
    await api.delete("/auth/me");
    await logout();
    navigate("/");
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <UserIcon className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Account Profile</h1>
            <p className="text-sm text-slate-500">
              {user?.email} · Segment: <span className="uppercase">{user?.role.replace("_", " ")}</span>
            </p>
          </div>
        </div>
      </div>

      {statusMsg && (
        <div className="rounded-xl border border-calm-200 bg-calm-50 p-3 text-sm text-calm-800">
          {statusMsg}
        </div>
      )}
      {errorMsg && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-sm text-rose-700">
          {errorMsg}
        </div>
      )}

      <form onSubmit={handleSaveProfile} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Personal &amp; Accessibility Details</h2>
        <div>
          <label htmlFor="profile-name" className="block text-sm font-medium text-slate-700">
            Full Name
          </label>
          <input
            id="profile-name"
            type="text"
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="profile-age" className="block text-sm font-medium text-slate-700">
              Age Group
            </label>
            <select
              id="profile-age"
              value={ageGroup}
              onChange={(e) => setAgeGroup(e.target.value as AgeGroup)}
              className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm"
            >
              <option value="7_12">7–12 years</option>
              <option value="13_17">13–17 years</option>
              {!isMinor && (
                <>
                  <option value="18_25">18–25 years</option>
                  <option value="26_59">26–59 years</option>
                  <option value="60_plus">60+ years</option>
                </>
              )}
            </select>
          </div>

          {isMinor && (
            <div>
              <label htmlFor="profile-alias" className="block text-sm font-medium text-slate-700">
                Friendly Display Nickname
              </label>
              <input
                id="profile-alias"
                type="text"
                value={displayAlias}
                onChange={(e) => setDisplayAlias(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
              />
            </div>
          )}
        </div>

        <label className="flex items-center gap-2.5 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={accessibleMode}
            onChange={() => void toggleAccessibleMode()}
          />
          <span>Enable Large Text &amp; High-Readability Mode</span>
        </label>

        <button
          type="submit"
          className="rounded-xl bg-shield-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
        >
          Save Profile
        </button>
      </form>

      <form onSubmit={handleChangePassword} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex items-center gap-2 font-bold text-slate-900">
          <KeyRound className="h-5 w-5 text-shield-600" />
          <h2>Change Password</h2>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="cur-pass" className="block text-sm font-medium text-slate-700">
              Current Password
            </label>
            <input
              id="cur-pass"
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
            />
          </div>
          <div>
            <label htmlFor="new-pass" className="block text-sm font-medium text-slate-700">
              New Password
            </label>
            <input
              id="new-pass"
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
            />
          </div>
        </div>
        <button
          type="submit"
          className="rounded-xl border border-shield-600 px-5 py-2 text-sm font-semibold text-shield-700 hover:bg-shield-50"
        >
          Update Password
        </button>
      </form>

      <section className="rounded-2xl border border-rose-200 bg-rose-50/60 p-6 space-y-3">
        <div className="flex items-center gap-2 font-bold text-rose-800">
          <AlertTriangle className="h-5 w-5" />
          <h2>Account Lifecycle</h2>
        </div>
        <p className="text-xs text-slate-700">
          You can deactivate your account temporarily or delete &amp; anonymize your personal
          identifiers permanently.
        </p>
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={handleDeactivate}
            className="rounded-xl border border-amber-300 bg-white px-4 py-2 text-xs font-semibold text-amber-800 hover:bg-amber-50"
          >
            Deactivate Account
          </button>
          <button
            type="button"
            onClick={handleDeleteAccount}
            className="rounded-xl bg-rose-600 px-4 py-2 text-xs font-semibold text-white hover:bg-rose-700"
          >
            Delete &amp; Anonymize Account
          </button>
        </div>
      </section>
    </div>
  );
};
