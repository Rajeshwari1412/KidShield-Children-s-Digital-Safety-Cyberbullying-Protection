export type UserRole =
  | "child"
  | "teen"
  | "young_adult"
  | "adult"
  | "senior"
  | "parent"
  | "teacher"
  | "professional"
  | "admin";

export type AgeGroup =
  | "7_10"
  | "7_12"
  | "11_13"
  | "13_17"
  | "14_17"
  | "18_25"
  | "26_59"
  | "60_plus"
  | "adult";

export interface User {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  user_segment?: string;
  accessibility_mode?: boolean;
  is_active: boolean;
  is_verified: boolean;
  age_group?: AgeGroup | null;
  display_alias?: string | null;
  school_id?: string | null;
  guardian_verified?: boolean;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface TextAnalysisResponse {
  analysis_id: string;
  predicted_category: string;
  category_label: string;
  risk_level: "safe" | "low" | "medium" | "high" | "urgent_human_review";
  confidence_score: number;
  is_uncertain: boolean;
  requires_human_review: boolean;
  context_note: string | null;
  indicators: string[];
  explanation: string;
  suggested_actions: string[];
  disclaimer: string;
  alert_created: boolean;
}

export interface UrlAnalysisResponse {
  analysis_id: string;
  normalized_host: string;
  scheme: string;
  risk_classification: "low_risk" | "suspicious" | "high_risk" | "unknown";
  indicators: string[];
  tls_checked: boolean;
  explanation: string;
  recommended_actions: string[];
  disclaimer: string;
  alert_created: boolean;
}

export interface AssistantAskResponse {
  log_id: string;
  topic_category: string;
  topic_label: string;
  risk_level: string;
  confidence_score: number;
  is_uncertain: boolean;
  answer: string;
  checklist: string[];
  extracted_urls: string[];
  url_findings: Array<{
    normalized_host: string;
    risk_classification: string;
    indicators: string[];
  }>;
  sensitive_redacted: boolean;
  disclaimer: string;
}

export interface PersonalizedDashboardData {
  user_segment: string;
  age_group: string;
  accessibility_mode: boolean;
  headline: string;
  subtitle: string;
  safety_tips: string[];
  stats: {
    text_checks_total: number;
    text_checks_7d: number;
    url_checks_total: number;
    assistant_queries_total: number;
    reports_total: number;
    completed_lessons: number;
    total_lessons: number;
  };
  category_distribution: Array<{ category: string; count: number }>;
}

export interface SafetyReport {
  id: string;
  reference_number: string;
  reporter_id: string;
  reporter_alias?: string | null;
  school_id?: string | null;
  category: string;
  severity_level: string;
  description?: string | null;
  status: "submitted" | "under_review" | "action_taken" | "resolved" | "archived";
  review_notes?: string | null;
  attachment_count: number;
  attachments: Array<{
    id: string;
    original_filename: string;
    content_type: string;
    byte_size: number;
  }>;
  created_at: string;
  updated_at: string;
}

export interface SafetyAlert {
  id: string;
  child_id: string;
  child_alias?: string | null;
  recipient_id: string;
  source_type: "text_analysis" | "url_analysis" | "safety_report";
  source_id: string;
  alert_level: "informational" | "low" | "medium" | "high" | "urgent_human_review";
  origin_type: "ai_generated" | "human_reviewed";
  summary_message: string;
  status: "unread" | "acknowledged" | "escalated" | "resolved";
  acknowledged_at?: string | null;
  created_at: string;
}

export interface LearningModule {
  id: string;
  slug: string;
  title: string;
  topic: string;
  age_group: string;
  summary: string;
  content_markdown: string;
  order_index: number;
  completed?: boolean;
  best_score?: number | null;
  questions: Array<{
    id: string;
    question_text: string;
    options: string[];
    order_index: number;
  }>;
}

export interface QuizSubmissionResponse {
  module_id: string;
  score_percent: number;
  passed: boolean;
  correct_count: number;
  total_questions: number;
  feedback: Array<{
    question_id: string;
    is_correct: boolean;
    explanation: string;
  }>;
}

export interface LinkedChildSummary {
  relationship_id: string;
  child_id: string;
  display_alias: string;
  age_group: AgeGroup;
  status: "pending" | "verified" | "revoked";
  total_analyses_7d: number;
  total_alerts_unread: number;
  repeated_concern_flag: boolean;
  risk_distribution: Array<{ category: string; count: number }>;
  weekly_trend: Array<{ day: string; concerns: number; checks: number }>;
}

export interface ConsentRecord {
  id: string;
  child_id: string;
  consent_type: string;
  granted: boolean;
  policy_version: string;
  granted_at?: string | null;
  revoked_at?: string | null;
}

export interface NotificationPreference {
  in_app_enabled: boolean;
  email_digest_enabled: boolean;
  min_alert_level: string;
  data_retention_days: number;
}
