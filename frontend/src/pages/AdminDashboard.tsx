import React, { useEffect, useState } from "react";
import { Shield, Activity, Building2, FileText, Users, Cpu } from "lucide-react";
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

interface AdminOverview {
  system_health: string;
  user_counts: Record<string, number>;
  total_text_analyses: number;
  total_url_analyses: number;
  total_reports: number;
  report_status_breakdown: Array<{ status: string; count: number }>;
  detection_category_breakdown: Array<{ category: string; count: number }>;
  weekly_trend?: Array<{ day: string; analyses: number; concerns: number; reports: number }>;
  monthly_trend?: Array<{ week: string; analyses: number; reports: number }>;
  active_model: {
    version_tag?: string;
    model_type?: string;
    metrics?: Record<string, number>;
    dataset_disclaimer?: string;
  };
  privacy_note: string;
}

interface AdminUser {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
}

interface SchoolItem {
  id: string;
  name: string;
  code: string;
  district?: string;
  is_active: boolean;
}

interface AuditLogItem {
  id: string;
  action: string;
  resource_type: string;
  ip_address_masked?: string;
  created_at: string;
}

export const AdminDashboard: React.FC = () => {
  const [overview, setOverview] = useState<AdminOverview | null>(null);
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [schools, setSchools] = useState<SchoolItem[]>([]);
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [schoolName, setSchoolName] = useState("");
  const [schoolCode, setSchoolCode] = useState("");
  const [schoolDistrict, setSchoolDistrict] = useState("");
  const [teacherId, setTeacherId] = useState("");
  const [studentId, setStudentId] = useState("");
  const [assignSchoolId, setAssignSchoolId] = useState("");
  const [groupName, setGroupName] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  const loadAll = async () => {
    const [ov, us, sc, lg] = await Promise.all([
      api.get<AdminOverview>("/admin/overview"),
      api.get<AdminUser[]>("/admin/users"),
      api.get<SchoolItem[]>("/admin/schools"),
      api.get<AuditLogItem[]>("/admin/audit-logs"),
    ]);
    setOverview(ov.data);
    setUsers(us.data);
    setSchools(sc.data);
    setLogs(lg.data);
    if (sc.data.length && !assignSchoolId) {
      setAssignSchoolId(sc.data[0].id);
    }
  };

  useEffect(() => {
    void loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const toggleUserActive = async (u: AdminUser) => {
    await api.patch(`/admin/users/${u.id}`, { is_active: !u.is_active });
    setUsers((prev) =>
      prev.map((item) => (item.id === u.id ? { ...item, is_active: !u.is_active } : item))
    );
    setMessage(`Updated active status for ${u.email}.`);
  };

  const createSchool = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post("/admin/schools", {
      name: schoolName,
      code: schoolCode,
      district: schoolDistrict || null,
    });
    setSchoolName("");
    setSchoolCode("");
    setSchoolDistrict("");
    setMessage("School added.");
    await loadAll();
  };

  const createAssignment = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post("/admin/assignments", {
      teacher_id: teacherId,
      student_id: studentId,
      school_id: assignSchoolId,
      group_name: groupName,
    });
    setGroupName("");
    setMessage("Teacher-student assignment authorized.");
  };

  const runRetentionPurge = async () => {
    const res = await api.post<{ archived_reports: number; purged_attachments: number }>(
      "/admin/retention/purge"
    );
    setMessage(
      `Retention check complete: archived ${res.data.archived_reports} expired reports and removed ${res.data.purged_attachments} expired attachments.`
    );
    await loadAll();
  };

  const teachers = users.filter((u) => u.role === "teacher");
  const students = users.filter((u) => u.role === "child");

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <Shield className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Administrator Governance</h1>
            <p className="text-sm text-slate-600">
              Aggregated safety metrics, ML model performance, schools, role governance, and audit logs.
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-3.5 py-1 text-xs font-semibold text-emerald-700">
            <Activity className="h-3.5 w-3.5" />
            System Health: {overview?.system_health || "loading"}
          </span>
          <button
            type="button"
            onClick={runRetentionPurge}
            className="rounded-xl border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            Run Retention Purge
          </button>
        </div>
      </div>

      {message && (
        <div className="rounded-xl border border-calm-200 bg-calm-50 px-4 py-2.5 text-sm text-calm-800">
          {message}
        </div>
      )}

      {overview && (
        <>
          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Text Checks</p>
              <p className="mt-1 text-2xl font-extrabold text-slate-900">{overview.total_text_analyses}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">URL Checks</p>
              <p className="mt-1 text-2xl font-extrabold text-slate-900">{overview.total_url_analyses}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Safety Reports</p>
              <p className="mt-1 text-2xl font-extrabold text-slate-900">{overview.total_reports}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <p className="text-xs font-semibold uppercase text-slate-500">Active Accounts</p>
              <p className="mt-1 text-2xl font-extrabold text-slate-900">
                {Object.values(overview.user_counts).reduce((a, b) => a + b, 0)}
              </p>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <h2 className="font-bold text-slate-900">Detection Category Statistics</h2>
              <div className="mt-3 h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={overview.detection_category_breakdown}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="category" tick={{ fontSize: 10 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#2b7de9" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
              <div className="flex items-center gap-2 font-bold text-slate-900">
                <Cpu className="h-5 w-5 text-shield-600" />
                <h2>Active NLP Model Evaluation</h2>
              </div>
              <p className="text-xs text-slate-600">
                Version: <strong>{overview.active_model.version_tag}</strong> ({overview.active_model.model_type})
              </p>
              <div className="grid grid-cols-2 gap-2 text-xs sm:grid-cols-3">
                {[
                  ["Macro F1", overview.active_model.metrics?.f1_macro],
                  ["Macro Precision", overview.active_model.metrics?.precision_macro],
                  ["Macro Recall", overview.active_model.metrics?.recall_macro],
                  ["False Positive Rate", overview.active_model.metrics?.false_positive_rate],
                  ["False Negative Rate", overview.active_model.metrics?.false_negative_rate],
                  ["Benign Context FPR", overview.active_model.metrics?.benign_context_fpr],
                ].map(([label, val]) => (
                  <div key={String(label)} className="rounded-xl bg-slate-50 p-2.5">
                    <p className="text-slate-500">{label}</p>
                    <p className="mt-0.5 text-sm font-bold text-slate-900">
                      {typeof val === "number" ? `${(val * 100).toFixed(1)}%` : "—"}
                    </p>
                  </div>
                ))}
              </div>
              {overview.active_model.dataset_disclaimer && (
                <p className="text-[11px] text-slate-500">{overview.active_model.dataset_disclaimer}</p>
              )}
            </section>
          </div>

          {(overview.weekly_trend?.length || overview.monthly_trend?.length) && (
            <div className="grid gap-6 lg:grid-cols-2">
              {overview.weekly_trend && (
                <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                  <h2 className="font-bold text-slate-900">Weekly Safety Activity Trend (7 Days)</h2>
                  <div className="mt-3 h-52">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={overview.weekly_trend}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="analyses" fill="#2b7de9" name="Checks" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="concerns" fill="#d97706" name="Concerns" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="reports" fill="#1c9c6c" name="Reports" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </section>
              )}

              {overview.monthly_trend && (
                <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
                  <h2 className="font-bold text-slate-900">Monthly Safety Trend (4 Weeks)</h2>
                  <div className="mt-3 h-52">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={overview.monthly_trend}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                        <XAxis dataKey="week" tick={{ fontSize: 11 }} />
                        <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="analyses" fill="#2b7de9" name="Checks" radius={[4, 4, 0, 0]} />
                        <Bar dataKey="reports" fill="#1c9c6c" name="Reports" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </section>
              )}
            </div>
          )}
        </>
      )}

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
          <h2 className="flex items-center gap-2 font-bold text-slate-900">
            <Building2 className="h-5 w-5 text-shield-600" />
            Schools Management
          </h2>
          <form onSubmit={createSchool} className="grid gap-2 sm:grid-cols-3">
            <input
              required
              placeholder="School name"
              value={schoolName}
              onChange={(e) => setSchoolName(e.target.value)}
              className="rounded-xl border border-slate-300 px-3 py-2 text-xs"
            />
            <input
              required
              placeholder="Code (e.g. OAK01)"
              value={schoolCode}
              onChange={(e) => setSchoolCode(e.target.value)}
              className="rounded-xl border border-slate-300 px-3 py-2 text-xs uppercase"
            />
            <div className="flex gap-2">
              <input
                placeholder="District"
                value={schoolDistrict}
                onChange={(e) => setSchoolDistrict(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs"
              />
              <button
                type="submit"
                className="rounded-xl bg-shield-600 px-3 py-2 text-xs font-semibold text-white"
              >
                Add
              </button>
            </div>
          </form>
          <ul className="divide-y divide-slate-100 text-xs">
            {schools.map((s) => (
              <li key={s.id} className="flex items-center justify-between py-2">
                <span>
                  <strong>{s.name}</strong> ({s.code})
                </span>
                <span className="text-slate-500">{s.is_active ? "Active" : "Inactive"}</span>
              </li>
            ))}
          </ul>
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
          <h2 className="flex items-center gap-2 font-bold text-slate-900">
            <Users className="h-5 w-5 text-calm-600" />
            Authorize Teacher-Student Scope
          </h2>
          <form onSubmit={createAssignment} className="grid gap-2 sm:grid-cols-2">
            <select
              required
              value={teacherId}
              onChange={(e) => setTeacherId(e.target.value)}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs"
            >
              <option value="">Select Teacher</option>
              {teachers.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.full_name}
                </option>
              ))}
            </select>
            <select
              required
              value={studentId}
              onChange={(e) => setStudentId(e.target.value)}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs"
            >
              <option value="">Select Student</option>
              {students.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.full_name}
                </option>
              ))}
            </select>
            <select
              required
              value={assignSchoolId}
              onChange={(e) => setAssignSchoolId(e.target.value)}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs"
            >
              {schools.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
            <div className="flex gap-2">
              <input
                required
                placeholder="Group (e.g. Grade 7A)"
                value={groupName}
                onChange={(e) => setGroupName(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs"
              />
              <button
                type="submit"
                className="rounded-xl bg-calm-600 px-3 py-2 text-xs font-semibold text-white"
              >
                Assign
              </button>
            </div>
          </form>
        </section>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="font-bold text-slate-900">User Accounts</h2>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 uppercase text-slate-500">
              <tr>
                <th className="py-2 pr-3">Name</th>
                <th className="py-2 pr-3">Email</th>
                <th className="py-2 pr-3">Role</th>
                <th className="py-2 pr-3">Status</th>
                <th className="py-2">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {users.map((u) => (
                <tr key={u.id}>
                  <td className="py-2 pr-3 font-medium">{u.full_name}</td>
                  <td className="py-2 pr-3">{u.email}</td>
                  <td className="py-2 pr-3 uppercase">{u.role}</td>
                  <td className="py-2 pr-3">{u.is_active ? "Active" : "Deactivated"}</td>
                  <td className="py-2">
                    <button
                      type="button"
                      onClick={() => toggleUserActive(u)}
                      className="rounded-lg border border-slate-300 px-2.5 py-1 font-semibold hover:bg-slate-50"
                    >
                      {u.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="flex items-center gap-2 font-bold text-slate-900">
          <FileText className="h-5 w-5 text-shield-600" />
          Recent Security Audit Logs
        </h2>
        <div className="mt-3 max-h-64 overflow-y-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-200 uppercase text-slate-500">
              <tr>
                <th className="py-2 pr-3">Action</th>
                <th className="py-2 pr-3">Resource</th>
                <th className="py-2 pr-3">Masked IP</th>
                <th className="py-2">Timestamp</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {logs.map((l) => (
                <tr key={l.id}>
                  <td className="py-2 pr-3 font-mono">{l.action}</td>
                  <td className="py-2 pr-3">{l.resource_type}</td>
                  <td className="py-2 pr-3 font-mono">{l.ip_address_masked || "—"}</td>
                  <td className="py-2">{new Date(l.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
};
