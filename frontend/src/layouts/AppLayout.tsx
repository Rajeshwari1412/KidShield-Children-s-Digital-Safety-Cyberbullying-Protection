import React, { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { Shield, Menu, X, LogOut, User as UserIcon, Lock, Eye } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { getDashboardHome } from "../components/ProtectedRoute";

export const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout, accessibleMode, toggleAccessibleMode } = useAuth();
  const navigate = useNavigate();
  const [menuOpen, setMenuOpen] = useState(false);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const navItems = user
    ? [
        { to: getDashboardHome(user.role), label: "Dashboard" },
        ...(user.role !== "admin"
          ? [
              { to: "/assistant", label: "AI Assistant" },
              { to: "/analyze/text", label: "Check Message" },
              { to: "/analyze/url", label: "Check Link" },
              { to: "/report", label: "Report" },
              { to: "/learn", label: "Learn" },
            ]
          : []),
        ...(user.role === "parent" ? [{ to: "/parent/alerts", label: "Alerts" }] : []),
        ...(user.role === "teacher" || user.role === "admin"
          ? [{ to: "/incidents", label: "Incidents" }]
          : []),
        { to: "/privacy", label: "Privacy" },
        { to: "/help", label: "Help" },
      ]
    : [
        { to: "/about", label: "About" },
        { to: "/help", label: "Help & Support" },
      ];

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <header className="sticky top-0 z-30 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
          <Link to={user ? getDashboardHome(user.role) : "/"} className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-shield-600 text-white shadow-sm">
              <Shield className="h-5 w-5" />
            </div>
            <div>
              <span className="text-lg font-bold tracking-tight text-slate-900">KidShield</span>
              <span className="hidden text-xs text-slate-500 sm:block">Universal Digital Safety</span>
            </div>
          </Link>

          <nav className="hidden items-center gap-1 lg:flex" aria-label="Main navigation">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-lg px-2.5 py-2 text-sm font-medium transition ${
                    isActive
                      ? "bg-shield-50 text-shield-700"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="hidden items-center gap-2 md:flex">
            <button
              type="button"
              onClick={() => void toggleAccessibleMode()}
              aria-pressed={accessibleMode}
              title="Toggle Senior / High-Readability Mode"
              className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                accessibleMode
                  ? "border-shield-600 bg-shield-600 text-white"
                  : "border-slate-200 text-slate-700 hover:bg-slate-100"
              }`}
            >
              <Eye className="h-3.5 w-3.5" />
              <span>{accessibleMode ? "Large Text On" : "Readable Mode"}</span>
            </button>

            {user ? (
              <>
                <Link
                  to="/profile"
                  className="flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
                >
                  <UserIcon className="h-4 w-4 text-shield-600" />
                  <span>{user.display_alias || user.full_name}</span>
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[11px] uppercase text-slate-500">
                    {user.role.replace("_", " ")}
                  </span>
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-1.5 rounded-lg bg-slate-100 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-200"
                >
                  <LogOut className="h-4 w-4" />
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="rounded-lg px-3.5 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                >
                  Log in
                </Link>
                <Link
                  to="/register"
                  className="rounded-lg bg-shield-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-shield-700"
                >
                  Get Started
                </Link>
              </>
            )}
          </div>

          <button
            type="button"
            onClick={() => setMenuOpen((o) => !o)}
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
            aria-label="Toggle navigation menu"
          >
            {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>

        {menuOpen && (
          <div className="border-t border-slate-200 bg-white px-4 py-3 lg:hidden">
            <div className="flex flex-col gap-1">
              <button
                type="button"
                onClick={() => void toggleAccessibleMode()}
                className="mb-1 flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-left text-xs font-semibold text-slate-700"
              >
                <Eye className="h-4 w-4 text-shield-600" />
                {accessibleMode ? "Disable Large Readable Mode" : "Enable Large Readable Mode"}
              </button>
              {navItems.map((item) => (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setMenuOpen(false)}
                  className="rounded-lg px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                >
                  {item.label}
                </Link>
              ))}
              {user ? (
                <>
                  <Link
                    to="/profile"
                    onClick={() => setMenuOpen(false)}
                    className="rounded-lg px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100"
                  >
                    Profile ({user.role.replace("_", " ")})
                  </Link>
                  <button
                    type="button"
                    onClick={() => {
                      setMenuOpen(false);
                      void handleLogout();
                    }}
                    className="rounded-lg px-3 py-2 text-left text-sm font-medium text-rose-600 hover:bg-rose-50"
                  >
                    Logout
                  </button>
                </>
              ) : (
                <div className="mt-2 flex gap-2">
                  <Link
                    to="/login"
                    onClick={() => setMenuOpen(false)}
                    className="flex-1 rounded-lg border border-slate-200 py-2 text-center text-sm font-medium text-slate-700"
                  >
                    Log in
                  </Link>
                  <Link
                    to="/register"
                    onClick={() => setMenuOpen(false)}
                    className="flex-1 rounded-lg bg-shield-600 py-2 text-center text-sm font-semibold text-white"
                  >
                    Register
                  </Link>
                </div>
              )}
            </div>
          </div>
        )}
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">{children}</main>

      <footer className="border-t border-slate-200 bg-white py-6 text-xs text-slate-500">
        <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-3 px-4 sm:flex-row sm:items-center sm:px-6">
          <div className="flex items-center gap-2">
            <Lock className="h-3.5 w-3.5 text-calm-600" />
            <span>
              KidShield analyzes only content you deliberately submit. No hidden device tracking or message scraping.
            </span>
          </div>
          <div className="flex gap-4">
            <Link to="/about" className="hover:text-slate-800">About</Link>
            <Link to="/privacy" className="hover:text-slate-800">Privacy</Link>
            <Link to="/help" className="hover:text-slate-800">Help &amp; Support</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
