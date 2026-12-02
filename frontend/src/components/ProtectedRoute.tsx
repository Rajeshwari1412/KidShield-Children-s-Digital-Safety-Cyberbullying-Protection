import React from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import type { UserRole } from "../types";

interface ProtectedRouteProps {
  children: React.ReactNode;
  allowedRoles?: UserRole[];
}

export const ProtectedRoute: React.FC<ProtectedRouteProps> = ({ children, allowedRoles }) => {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center" role="status">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-shield-500 border-t-transparent" />
        <span className="ml-3 text-sm font-medium text-slate-600">Checking session...</span>
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/unauthorized" replace />;
  }

  return <>{children}</>;
};

export function getDashboardHome(role: UserRole): string {
  switch (role) {
    case "child":
      return "/child";
    case "parent":
      return "/parent";
    case "teacher":
      return "/teacher";
    case "admin":
      return "/admin";
    case "teen":
    case "young_adult":
    case "adult":
    case "senior":
    case "professional":
      return "/dashboard";
    default:
      return "/";
  }
}
