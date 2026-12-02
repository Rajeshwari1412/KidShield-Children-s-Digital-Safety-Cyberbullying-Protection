import React from "react";

const RISK_STYLES: Record<string, string> = {
  safe: "bg-emerald-50 text-emerald-700 border-emerald-200",
  low_risk: "bg-emerald-50 text-emerald-700 border-emerald-200",
  low: "bg-sky-50 text-sky-700 border-sky-200",
  informational: "bg-sky-50 text-sky-700 border-sky-200",
  medium: "bg-amber-50 text-amber-800 border-amber-200",
  suspicious: "bg-amber-50 text-amber-800 border-amber-200",
  high: "bg-orange-50 text-orange-800 border-orange-200",
  high_risk: "bg-rose-50 text-rose-800 border-rose-200",
  urgent_human_review: "bg-rose-50 text-rose-800 border-rose-300",
  unknown: "bg-slate-100 text-slate-700 border-slate-300",
};

const RISK_LABELS: Record<string, string> = {
  safe: "Looks Calm & Safe",
  low_risk: "Low Indicators",
  low: "Low Concern",
  informational: "Informational",
  medium: "Medium Concern",
  suspicious: "Suspicious Indicators",
  high: "High Concern",
  high_risk: "High Risk Indicators",
  urgent_human_review: "Needs Trusted Adult Review",
  unknown: "Safety Unknown",
};

export const RiskBadge: React.FC<{ level: string }> = ({ level }) => {
  const style = RISK_STYLES[level] || RISK_STYLES.unknown;
  const label = RISK_LABELS[level] || level.replace(/_/g, " ");
  return (
    <span className={`inline-flex items-center rounded-full border px-3 py-1 text-xs font-semibold ${style}`}>
      {label}
    </span>
  );
};
