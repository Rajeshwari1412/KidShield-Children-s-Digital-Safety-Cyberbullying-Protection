import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { AuthProvider } from "../context/AuthContext";
import { AppRoutes } from "../App";
import { api, clearStoredTokens, setStoredTokens } from "../services/api";

vi.mock("../services/api", async () => {
  const actual = await vi.importActual<typeof import("../services/api")>("../services/api");
  return {
    ...actual,
    api: {
      get: vi.fn(),
      post: vi.fn(),
      patch: vi.fn(),
      put: vi.fn(),
      delete: vi.fn(),
    },
  };
});

const mockedApi = api as unknown as {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
  patch: ReturnType<typeof vi.fn>;
  put: ReturnType<typeof vi.fn>;
  delete: ReturnType<typeof vi.fn>;
};

function renderWithRoute(route: string) {
  return render(
    <MemoryRouter initialEntries={[route]}>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </MemoryRouter>
  );
}

describe("KidShield Frontend Core Flows", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    clearStoredTokens();
  });

  it("renders landing page with calm safety messaging and links", () => {
    renderWithRoute("/");
    expect(
      screen.getByText(/Stay safe online, understand risks calmly, and get trusted help/i)
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Create Free Account/i })).toBeInTheDocument();
  });

  it("validates registration password strength and privacy notice", async () => {
    const user = userEvent.setup();
    renderWithRoute("/register");

    await user.type(screen.getByLabelText(/Full Name/i), "Asha Verma");
    await user.type(screen.getByLabelText(/Email Address/i), "asha@example.com");
    await user.type(screen.getByLabelText(/Password \(minimum/i), "Password123");
    await user.click(screen.getByRole("button", { name: /Create Account/i }));

    expect(
      screen.getByText(/Please review and accept the KidShield Privacy & Safeguarding Notice/i)
    ).toBeInTheDocument();
  });

  it("redirects unauthenticated user from protected dashboard to login", async () => {
    renderWithRoute("/child");
    await waitFor(() => {
      expect(screen.getByText(/Sign in to KidShield/i)).toBeInTheDocument();
    });
  });

  it("enforces role-based route separation for child vs parent dashboard", async () => {
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get.mockResolvedValueOnce({
      data: {
        id: "u1",
        email: "child@example.com",
        full_name: "Arjun",
        role: "child",
        is_active: true,
        is_verified: true,
        age_group: "7_10",
        display_alias: "Arjun",
        created_at: new Date().toISOString(),
      },
    });

    renderWithRoute("/parent");
    await waitFor(() => {
      expect(screen.getByText(/Access Restricted/i)).toBeInTheDocument();
    });
  });

  it("runs text safety analysis and displays calm explanation and actions", async () => {
    const user = userEvent.setup();
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get.mockResolvedValueOnce({
      data: {
        id: "u1",
        email: "child@example.com",
        full_name: "Arjun",
        role: "child",
        is_active: true,
        is_verified: true,
        age_group: "7_10",
        display_alias: "Arjun",
        created_at: new Date().toISOString(),
      },
    });
    mockedApi.post.mockResolvedValueOnce({
      data: {
        analysis_id: "a1",
        predicted_category: "threatening_language",
        category_label: "Potential bullying and threatening language",
        risk_level: "urgent_human_review",
        confidence_score: 0.91,
        is_uncertain: false,
        requires_human_review: true,
        context_note: null,
        indicators: ["explicit_threat_pattern"],
        explanation:
          "These words sound threatening and scary. You did nothing wrong. Please tell a parent, teacher, or trusted adult right away.",
        suggested_actions: [
          "Do not reply with mean or threatening words.",
          "Tell a parent, guardian, or teacher right away.",
        ],
        disclaimer: "Automated safety check—never a replacement for a trusted adult.",
        alert_created: true,
      },
    });

    renderWithRoute("/analyze/text");
    await waitFor(() => {
      expect(screen.getByText(/Message Safety Analyzer/i)).toBeInTheDocument();
    });

    await user.type(
      screen.getByLabelText(/Message to check/i),
      "Nobody likes you. Don't come to school tomorrow."
    );
    await user.click(screen.getByRole("button", { name: /Check Message Safety/i }));

    await waitFor(() => {
      expect(
        screen.getByText(/Potential bullying and threatening language/i)
      ).toBeInTheDocument();
      expect(screen.getByText(/Needs Trusted Adult Review/i)).toBeInTheDocument();
    });
  });

  it("runs URL checker and displays unknown/high-risk indicators without opening URL", async () => {
    const user = userEvent.setup();
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get.mockResolvedValueOnce({
      data: {
        id: "u1",
        email: "child@example.com",
        full_name: "Arjun",
        role: "child",
        is_active: true,
        is_verified: true,
        age_group: "11_13",
        display_alias: "Arjun",
        created_at: new Date().toISOString(),
      },
    });
    mockedApi.post.mockResolvedValueOnce({
      data: {
        analysis_id: "u-res-1",
        normalized_host: "r0blox-login.xyz",
        scheme: "https",
        risk_classification: "high_risk",
        indicators: ["homoglyph_lookalike:roblox.com", "high_abuse_risk_tld"],
        tls_checked: false,
        explanation: "This link shows strong warning signs of impersonation or phishing.",
        recommended_actions: ["Do not open this link."],
        disclaimer: "KidShield inspects links safely without opening them.",
        alert_created: true,
      },
    });

    renderWithRoute("/analyze/url");
    await waitFor(() => {
      expect(screen.getByText(/Suspicious Link Checker/i)).toBeInTheDocument();
    });

    await user.type(
      screen.getByLabelText(/Website link to check/i),
      "https://r0blox-login.xyz/claim"
    );
    await user.click(screen.getByRole("button", { name: /Inspect Link/i }));

    await waitFor(() => {
      expect(screen.getByText(/https:\/\/r0blox-login\.xyz/i)).toBeInTheDocument();
      expect(screen.getByText(/High Risk Indicators/i)).toBeInTheDocument();
    });
  });

  it("submits a safety report and renders reference number confirmation", async () => {
    const user = userEvent.setup();
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get
      .mockResolvedValueOnce({
        data: {
          id: "u1",
          email: "child@example.com",
          full_name: "Arjun",
          role: "child",
          is_active: true,
          is_verified: true,
          age_group: "11_13",
          display_alias: "Arjun",
          created_at: new Date().toISOString(),
        },
      })
      .mockResolvedValueOnce({ data: [] })
      .mockResolvedValueOnce({ data: [] });

    mockedApi.post.mockResolvedValueOnce({
      data: {
        id: "rep-1",
        reference_number: "KS-20261202-ABC123",
        reporter_id: "u1",
        category: "cyberbullying",
        severity_level: "medium",
        status: "submitted",
        attachment_count: 0,
        attachments: [],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      },
    });

    renderWithRoute("/report");
    await waitFor(() => {
      expect(
        screen.getByText(/Report an Uncomfortable Interaction/i)
      ).toBeInTheDocument();
    });

    await user.click(screen.getByRole("button", { name: /Submit Safety Report/i }));

    await waitFor(() => {
      expect(screen.getByText(/KS-20261202-ABC123/i)).toBeInTheDocument();
    });
  });

  it("renders parent dashboard with linked child summary and privacy note", async () => {
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get
      .mockResolvedValueOnce({
        data: {
          id: "p1",
          email: "parent@example.com",
          full_name: "Neha Sen",
          role: "parent",
          is_active: true,
          is_verified: true,
          created_at: new Date().toISOString(),
        },
      })
      .mockResolvedValueOnce({
        data: {
          children: [
            {
              relationship_id: "rel1",
              child_id: "c1",
              display_alias: "Kabir",
              age_group: "11_13",
              status: "verified",
              total_analyses_7d: 5,
              total_alerts_unread: 1,
              repeated_concern_flag: false,
              risk_distribution: [{ category: "harassment", count: 1 }],
              weekly_trend: [],
            },
          ],
          recent_reports: [],
          privacy_note: "Only safety summaries and consent-approved reports are shown.",
        },
      });

    renderWithRoute("/parent");
    await waitFor(() => {
      expect(screen.getByText(/Parent & Guardian Dashboard/i)).toBeInTheDocument();
      expect(screen.getByText("Kabir")).toBeInTheDocument();
    });
  });

  it("renders teacher dashboard with assigned student groups", async () => {
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get
      .mockResolvedValueOnce({
        data: {
          id: "t1",
          email: "teacher@example.com",
          full_name: "Mr. Verma",
          role: "teacher",
          is_active: true,
          is_verified: true,
          created_at: new Date().toISOString(),
        },
      })
      .mockResolvedValueOnce({
        data: {
          assigned_groups: ["Grade 6B"],
          assigned_student_count: 1,
          students: [
            { student_id: "c1", display_alias: "Kabir", group_name: "Grade 6B", report_count: 2 },
          ],
          total_reports: 2,
          open_reports: 1,
          status_breakdown: [],
          category_breakdown: [],
          weekly_trend: [],
          educational_resources: [],
        },
      });

    renderWithRoute("/teacher");
    await waitFor(() => {
      expect(screen.getByText(/Teacher Safeguarding Dashboard/i)).toBeInTheDocument();
      expect(screen.getByText("Kabir")).toBeInTheDocument();
    });
  });

  it("renders admin dashboard with ML evaluation metrics and trends", async () => {
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get
      .mockResolvedValueOnce({
        data: {
          id: "a1",
          email: "admin@kidshield.local",
          full_name: "Platform Admin",
          role: "admin",
          is_active: true,
          is_verified: true,
          created_at: new Date().toISOString(),
        },
      })
      .mockResolvedValueOnce({
        data: {
          system_health: "healthy",
          user_counts: { child: 1, parent: 1 },
          total_text_analyses: 4,
          total_url_analyses: 2,
          total_reports: 1,
          report_status_breakdown: [],
          detection_category_breakdown: [],
          weekly_trend: [],
          monthly_trend: [],
          active_model: {
            version_tag: "tfidf_logreg_v1",
            model_type: "tfidf_logreg",
            metrics: { f1_macro: 0.7673 },
          },
          privacy_note: "Aggregated metadata only.",
        },
      })
      .mockResolvedValueOnce({ data: [] })
      .mockResolvedValueOnce({ data: [] })
      .mockResolvedValueOnce({ data: [] });

    renderWithRoute("/admin");
    await waitFor(() => {
      expect(screen.getByText(/Administrator Governance/i)).toBeInTheDocument();
      expect(screen.getByText(/tfidf_logreg_v1/i)).toBeInTheDocument();
    });
  });

  it("renders universal senior dashboard and toggles readable accessibility mode", async () => {
    const user = userEvent.setup();
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get
      .mockResolvedValueOnce({
        data: {
          id: "s1",
          email: "senior@example.com",
          full_name: "Ramesh Kulkarni",
          role: "senior",
          age_group: "60_plus",
          user_segment: "senior",
          accessibility_mode: true,
          is_active: true,
          is_verified: true,
          created_at: new Date().toISOString(),
        },
      })
      .mockResolvedValueOnce({
        data: {
          user_segment: "senior",
          age_group: "60_plus",
          accessibility_mode: true,
          headline: "Senior Scam Shield & Calm Support",
          subtitle: "Clear, simple checks for phone calls and UPI links.",
          safety_tips: ["Police or RBI NEVER conduct digital arrests."],
          stats: {
            text_checks_total: 2,
            text_checks_7d: 2,
            url_checks_total: 1,
            assistant_queries_total: 1,
            reports_total: 0,
            completed_lessons: 1,
            total_lessons: 14,
          },
          category_distribution: [],
        },
      });

    renderWithRoute("/dashboard");
    await waitFor(() => {
      expect(screen.getByText(/Senior Scam Shield & Calm Support/i)).toBeInTheDocument();
      expect(screen.getByText(/Large Text On/i)).toBeInTheDocument();
    });

    mockedApi.patch.mockResolvedValueOnce({
      data: {
        id: "s1",
        email: "senior@example.com",
        full_name: "Ramesh Kulkarni",
        role: "senior",
        accessibility_mode: false,
        is_active: true,
        is_verified: true,
        created_at: new Date().toISOString(),
      },
    });
    await user.click(screen.getByRole("button", { name: /Large Text On/i }));
    await waitFor(() => {
      expect(screen.getByText(/Readable Mode/i)).toBeInTheDocument();
    });
  });

  it("runs AI Digital Safety Assistant Q&A and displays embedded URL finding", async () => {
    const user = userEvent.setup();
    setStoredTokens("fake-access", "fake-refresh");
    mockedApi.get.mockResolvedValueOnce({
      data: {
        id: "ya1",
        email: "ya@example.com",
        full_name: "Ananya Roy",
        role: "young_adult",
        age_group: "18_25",
        accessibility_mode: false,
        is_active: true,
        is_verified: true,
        created_at: new Date().toISOString(),
      },
    });
    mockedApi.post.mockResolvedValueOnce({
      data: {
        log_id: "log1",
        topic_category: "upi_payment_fraud",
        topic_label: "Suspected UPI / QR / payment fraud",
        risk_level: "urgent_human_review",
        confidence_score: 0.9,
        is_uncertain: false,
        answer: "Never enter your UPI PIN to receive money or a refund.",
        checklist: ["Decline unexpected collect requests immediately."],
        extracted_urls: ["https://paytm-refund.xyz/claim"],
        url_findings: [
          {
            normalized_host: "paytm-refund.xyz",
            risk_classification: "high_risk",
            indicators: ["brand_impersonation_domain:paytm.com"],
          },
        ],
        sensitive_redacted: false,
        disclaimer: "Automated safety guidance.",
      },
    });

    renderWithRoute("/assistant");
    await waitFor(() => {
      expect(screen.getByText(/AI Digital Safety Assistant/i)).toBeInTheDocument();
    });

    await user.type(
      screen.getByLabelText(/Your question or pasted message/i),
      "Should I enter UPI PIN on https://paytm-refund.xyz/claim?"
    );
    await user.click(screen.getByRole("button", { name: /Ask AI Safety Assistant/i }));

    await waitFor(() => {
      expect(screen.getByText(/Suspected UPI \/ QR \/ payment fraud/i)).toBeInTheDocument();
      expect(screen.getByText("paytm-refund.xyz")).toBeInTheDocument();
    });
  });
});
