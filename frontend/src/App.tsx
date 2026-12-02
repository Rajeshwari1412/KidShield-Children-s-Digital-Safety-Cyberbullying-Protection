import React from "react";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { AppLayout } from "./layouts/AppLayout";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { LandingPage } from "./pages/LandingPage";
import { AboutPage } from "./pages/AboutPage";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { ForgotResetPasswordPage } from "./pages/ForgotResetPasswordPage";
import { ChildDashboard } from "./pages/ChildDashboard";
import { TextAnalyzerPage } from "./pages/TextAnalyzerPage";
import { UrlCheckerPage } from "./pages/UrlCheckerPage";
import { SafetyReportPage } from "./pages/SafetyReportPage";
import { LearningPage } from "./pages/LearningPage";
import { ParentDashboard } from "./pages/ParentDashboard";
import { ParentAlertHistoryPage } from "./pages/ParentAlertHistoryPage";
import { TeacherDashboard } from "./pages/TeacherDashboard";
import { IncidentManagementPage } from "./pages/IncidentManagementPage";
import { AdminDashboard } from "./pages/AdminDashboard";
import { ProfilePage } from "./pages/ProfilePage";
import { PrivacySettingsPage } from "./pages/PrivacySettingsPage";
import { HelpPage } from "./pages/HelpPage";
import { NotFoundPage, UnauthorizedPage } from "./pages/ErrorPages";

export const AppRoutes: React.FC = () => (
  <AppLayout>
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/about" element={<AboutPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/reset-password" element={<ForgotResetPasswordPage />} />
      <Route path="/help" element={<HelpPage />} />
      <Route path="/unauthorized" element={<UnauthorizedPage />} />

      <Route
        path="/child"
        element={
          <ProtectedRoute allowedRoles={["child"]}>
            <ChildDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/analyze/text"
        element={
          <ProtectedRoute allowedRoles={["child", "parent", "teacher"]}>
            <TextAnalyzerPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/analyze/url"
        element={
          <ProtectedRoute allowedRoles={["child", "parent", "teacher"]}>
            <UrlCheckerPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/report"
        element={
          <ProtectedRoute allowedRoles={["child", "parent", "teacher"]}>
            <SafetyReportPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/learn"
        element={
          <ProtectedRoute allowedRoles={["child", "teacher"]}>
            <LearningPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/parent"
        element={
          <ProtectedRoute allowedRoles={["parent"]}>
            <ParentDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/parent/alerts"
        element={
          <ProtectedRoute allowedRoles={["parent"]}>
            <ParentAlertHistoryPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/teacher"
        element={
          <ProtectedRoute allowedRoles={["teacher"]}>
            <TeacherDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/incidents"
        element={
          <ProtectedRoute allowedRoles={["teacher", "admin"]}>
            <IncidentManagementPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/admin"
        element={
          <ProtectedRoute allowedRoles={["admin"]}>
            <AdminDashboard />
          </ProtectedRoute>
        }
      />
      <Route
        path="/profile"
        element={
          <ProtectedRoute>
            <ProfilePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/privacy"
        element={
          <ProtectedRoute>
            <PrivacySettingsPage />
          </ProtectedRoute>
        }
      />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  </AppLayout>
);

export const App: React.FC = () => (
  <BrowserRouter>
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  </BrowserRouter>
);

export default App;
