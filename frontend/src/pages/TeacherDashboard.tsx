import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { GraduationCap, ClipboardList, BookOpen, ShieldCheck } from "lucide-react";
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

interface TeacherDashboardData {
  assigned_groups: string[];
  assigned_student_count: number;
  students: Array<{
    student_id: string;
    display_alias: string;
    group_name: string;
    report_count: number;
  }>;
  total_reports: number;
  open_reports: number;
  status_breakdown: Array<{ status: string; count: number }>;
  category_breakdown: Array<{ category: string; count: number }>;
  weekly_trend?: Array<{ day: string; reports: number }>;
  educational_resources: Array<{ title: string; summary: string }>;
}

export const TeacherDashboard: React.FC = () => {
  const [data, setData] = useState<TeacherDashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .get<TeacherDashboardData>("/teacher/dashboard")
      .then((res) => setData(res.data))
      .catch(() => setError("Could not load teacher dashboard."));
  }, []);

  if (error) {
    return <div className="rounded-xl bg-rose-50 p-4 text-sm text-rose-700">{error}</div>;
  }
  if (!data) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading teacher overview...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Teacher Safeguarding Dashboard</h1>
          <p className="mt-1 text-sm text-slate-600">
            Strictly scoped to students and groups explicitly assigned to you by school administration.
          </p>
        </div>
        <Link
          to="/incidents"
          className="inline-flex items-center gap-2 rounded-xl bg-shield-600 px-4 py-2 text-sm font-semibold text-white hover:bg-shield-700"
        >
          <ClipboardList className="h-4 w-4" />
          Manage Assigned Incidents
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase text-slate-500">Assigned Students</p>
          <p className="mt-1 text-3xl font-extrabold text-slate-900">{data.assigned_student_count}</p>
          <p className="mt-1 text-xs text-slate-500">
            Groups: {data.assigned_groups.length ? data.assigned_groups.join(", ") : "None assigned"}
          </p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase text-slate-500">Open Reports</p>
          <p className="mt-1 text-3xl font-extrabold text-amber-600">{data.open_reports}</p>
          <p className="mt-1 text-xs text-slate-500">Submitted or under review</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <p className="text-xs font-semibold uppercase text-slate-500">Total Group Reports</p>
          <p className="mt-1 text-3xl font-extrabold text-shield-700">{data.total_reports}</p>
          <p className="mt-1 text-xs text-slate-500">Aggregated across assigned groups</p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="flex items-center gap-2 font-bold text-slate-900">
            <GraduationCap className="h-5 w-5 text-shield-600" />
            Assigned Students
          </h2>
          {data.students.length === 0 ? (
            <p className="mt-3 text-sm text-slate-500">
              No students are currently assigned to your account. Ask a school administrator to add an assignment.
            </p>
          ) : (
            <ul className="mt-3 divide-y divide-slate-100 text-sm">
              {data.students.map((st) => (
                <li key={st.student_id} className="flex items-center justify-between py-2.5">
                  <div>
                    <p className="font-semibold text-slate-900">{st.display_alias}</p>
                    <p className="text-xs text-slate-500">{st.group_name}</p>
                  </div>
                  <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-700">
                    {st.report_count} reports
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="font-bold text-slate-900">Safety Concern Categories</h2>
          {data.category_breakdown.length === 0 ? (
            <p className="mt-3 text-sm text-slate-500">No incident categories recorded yet.</p>
          ) : (
            <div className="mt-3 h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.category_breakdown}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="category" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#2b7de9" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>
      </div>

      {data.weekly_trend && data.weekly_trend.length > 0 && (
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="font-bold text-slate-900">7-Day Group Report Trend</h2>
          <div className="mt-3 h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.weekly_trend}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="day" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="reports" fill="#1c9c6c" name="Reports" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>
      )}

      <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="flex items-center gap-2 text-lg font-bold text-slate-900">
          <BookOpen className="h-5 w-5 text-calm-600" />
          Educator Digital Safety Resources
        </h2>
        <div className="mt-4 grid gap-4 md:grid-cols-2">
          {data.educational_resources.map((res) => (
            <div key={res.title} className="rounded-xl bg-slate-50 p-4">
              <p className="font-semibold text-slate-900">{res.title}</p>
              <p className="mt-1 text-xs leading-relaxed text-slate-600">{res.summary}</p>
            </div>
          ))}
        </div>
        <p className="mt-4 flex items-center gap-2 text-xs text-slate-500">
          <ShieldCheck className="h-4 w-4 text-calm-600" />
          Private child chats outside submitted reports are never visible to teachers.
        </p>
      </section>
    </div>
  );
};
