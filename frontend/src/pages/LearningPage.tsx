import React, { useEffect, useState } from "react";
import { BookOpen, CheckCircle2, Award, HelpCircle } from "lucide-react";
import { api } from "../services/api";
import type { LearningModule, QuizSubmissionResponse } from "../types";

export const LearningPage: React.FC = () => {
  const [modules, setModules] = useState<LearningModule[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [topicFilter, setTopicFilter] = useState<string>("all");
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [quizResult, setQuizResult] = useState<QuizSubmissionResponse | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchModules = async () => {
    try {
      const res = await api.get<LearningModule[]>("/learning/modules");
      setModules(res.data);
      if (res.data.length > 0 && !selectedId) {
        setSelectedId(res.data[0].id);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void fetchModules();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const filteredModules = modules.filter((m) => {
    if (topicFilter === "all") return true;
    if (topicFilter === "scams_upi") {
      return ["scams", "phishing_links", "upi_payment", "otp_security"].includes(m.topic);
    }
    if (topicFilter === "jobs_work") {
      return ["fake_jobs", "social_engineering"].includes(m.topic);
    }
    if (topicFilter === "senior_impersonation") {
      return ["impersonation", "senior_safety"].includes(m.topic);
    }
    return ["cyberbullying", "passwords", "privacy", "communication", "reporting", "trusted_adults"].includes(m.topic);
  });

  const currentModule =
    filteredModules.find((m) => m.id === selectedId) || filteredModules[0] || null;
  const completedCount = modules.filter((m) => m.completed).length;

  const handleSubmitQuiz = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!currentModule) return;
    const res = await api.post<QuizSubmissionResponse>(
      `/learning/modules/${currentModule.id}/quiz`,
      { answers }
    );
    setQuizResult(res.data);
    await fetchModules();
  };

  if (loading) {
    return <div className="py-12 text-center text-sm text-slate-500">Loading safety lessons...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-shield-50 text-shield-600">
            <BookOpen className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-slate-900">Digital Safety Learning</h1>
            <p className="text-sm text-slate-600">
              Short lessons and friendly quizzes to build safe online habits.
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 rounded-xl bg-calm-50 px-4 py-2 text-sm font-semibold text-calm-800">
          <Award className="h-5 w-5 text-calm-600" />
          <span>
            Completed: {completedCount} / {modules.length}
          </span>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          ["all", "All Lessons"],
          ["youth", "Bullying, Privacy & Passwords"],
          ["scams_upi", "UPI, OTP & Phishing"],
          ["jobs_work", "Fake Jobs & Workplace"],
          ["senior_impersonation", "Senior & Impersonation"],
        ].map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => {
              setTopicFilter(key);
              setAnswers({});
              setQuizResult(null);
            }}
            className={`rounded-full border px-3.5 py-1.5 text-xs font-semibold transition ${
              topicFilter === key
                ? "border-shield-600 bg-shield-600 text-white"
                : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <aside className="space-y-2">
          {filteredModules.map((mod) => {
            const isSelected = mod.id === currentModule?.id;
            return (
              <button
                key={mod.id}
                type="button"
                onClick={() => {
                  setSelectedId(mod.id);
                  setAnswers({});
                  setQuizResult(null);
                }}
                className={`w-full rounded-xl border p-3.5 text-left transition ${
                  isSelected
                    ? "border-shield-500 bg-shield-50"
                    : "border-slate-200 bg-white hover:bg-slate-50"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-slate-900">{mod.title}</span>
                  {mod.completed && <CheckCircle2 className="h-4 w-4 shrink-0 text-calm-600" />}
                </div>
                <p className="mt-1 text-xs text-slate-500">{mod.summary}</p>
                {mod.best_score !== null && mod.best_score !== undefined && (
                  <p className="mt-1 text-[11px] font-semibold text-calm-700">
                    Best score: {mod.best_score}%
                  </p>
                )}
              </button>
            );
          })}
        </aside>

        {currentModule && (
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-2 space-y-6">
            <div>
              <span className="rounded-full bg-shield-50 px-3 py-1 text-xs font-semibold capitalize text-shield-700">
                {currentModule.topic.replace(/_/g, " ")}
              </span>
              <h2 className="mt-3 text-2xl font-bold text-slate-900">{currentModule.title}</h2>
              <div className="mt-3 space-y-2 whitespace-pre-line text-sm leading-relaxed text-slate-700">
                {currentModule.content_markdown}
              </div>
            </div>

            <form onSubmit={handleSubmitQuiz} className="border-t border-slate-100 pt-5 space-y-5">
              <div className="flex items-center gap-2 text-sm font-bold text-slate-900">
                <HelpCircle className="h-4 w-4 text-shield-600" />
                Quick Check Quiz
              </div>

              {currentModule.questions.map((q, qIdx) => (
                <div key={q.id} className="rounded-xl bg-slate-50 p-4 space-y-2.5">
                  <p className="text-sm font-semibold text-slate-900">
                    {qIdx + 1}. {q.question_text}
                  </p>
                  <div className="space-y-2">
                    {q.options.map((opt, optIdx) => (
                      <label
                        key={opt}
                        className="flex cursor-pointer items-center gap-2.5 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm hover:border-shield-300"
                      >
                        <input
                          type="radio"
                          name={`question-${q.id}`}
                          checked={answers[q.id] === optIdx}
                          onChange={() => setAnswers((prev) => ({ ...prev, [q.id]: optIdx }))}
                        />
                        <span>{opt}</span>
                      </label>
                    ))}
                  </div>
                </div>
              ))}

              <button
                type="submit"
                className="rounded-xl bg-shield-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
              >
                Check My Answers
              </button>
            </form>

            {quizResult && (
              <div className="rounded-xl border border-calm-200 bg-calm-50 p-4 space-y-3">
                <p className="font-bold text-slate-900">
                  Score: {quizResult.score_percent}% ({quizResult.correct_count} /{" "}
                  {quizResult.total_questions} correct) —{" "}
                  {quizResult.passed ? "Lesson Completed!" : "Try again anytime!"}
                </p>
                <ul className="space-y-2 text-xs text-slate-700">
                  {quizResult.feedback.map((f) => (
                    <li key={f.question_id}>
                      <strong>{f.is_correct ? "✓ Correct: " : "• Tip: "}</strong>
                      {f.explanation}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
